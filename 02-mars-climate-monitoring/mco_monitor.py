"""
Mars Climate Observer (MCO) Re-entry Monitoring System

This program analyses the flight condition of the Mars Climate Orbiter
using aerodynamic equations and Boolean logic.

Features:
1. Calculate drag coefficient (Cd) from measured data.
2. Calculate drag and lift forces.
3. Convert results into Boolean input signals.
4. Evaluate system outputs (safe/unsafe, corrections, stall).
5. Store each run in a simple black box log.
6. Provide a text-based menu.
"""

# =========================================================
# CONSTANTS
# =========================================================

MEASURED_DRAG_N = 20000.0          # Measured drag force from assignment data
MEASURED_RHO = 1e-6                # Air density used for Cd calculation
MEASURED_V_MPH = 100.0             # Velocity used for Cd calculation (mph)
REFERENCE_AREA_M2 = 1.0            # Reference area used for Cd calculation (m^2)

MCO_WEIGHT_LB = 52500.0            # MCO weight in pounds
GRAVITY = 9.81                     # Gravity (m/s^2)
LB_TO_KG = 0.45359237              # Pounds to kilograms
MPH_TO_MPS = 0.44704               # Miles/hour to metres/second

# Valid pitch angles required by the assignment
VALID_PITCH_ANGLES = [0, 5, 10, 15, 18]

# Lift coefficient values based on the graph used in the assignment
LIFT_COEFFICIENTS = {
    0: 0.2,
    5: 0.6,
    10: 1.0,
    15: 1.4,
    18: 1.6
}

# Black box log to store all flight analyses
black_box_log = []


# =========================================================
# UNIT CONVERSIONS
# =========================================================

def mph_to_mps(speed_mph: float) -> float:
    """Convert speed from mph to m/s."""
    return speed_mph * MPH_TO_MPS


def pounds_to_newtons(weight_lb: float) -> float:
    """Convert weight from pounds to Newtons."""
    mass_kg = weight_lb * LB_TO_KG
    return mass_kg * GRAVITY


# =========================================================
# INPUT HELPERS
# =========================================================

def get_float_input(prompt: str) -> float:
    """Read a float from the user with basic validation."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def get_int_input(prompt: str, valid_values=None) -> int:
    """Read an integer from the user, optionally restricted to valid values."""
    while True:
        try:
            value = int(input(prompt))
            if valid_values is not None and value not in valid_values:
                print(f"Please enter one of these values: {valid_values}")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter an integer.")


def press_enter():
    """Pause until the user presses Enter."""
    input("\nPress Enter to continue...")


# =========================================================
# AERODYNAMIC CALCULATIONS
# =========================================================

def calculate_drag_coefficient() -> float:
    """
    Calculate drag coefficient (Cd) from measured data.

    Formula:
        D = Cd * rho * V^2 * A / 2
        Cd = (2 * D) / (rho * V^2 * A)
    """
    velocity_mps = mph_to_mps(MEASURED_V_MPH)
    cd = (2 * MEASURED_DRAG_N) / (MEASURED_RHO * (velocity_mps ** 2) * REFERENCE_AREA_M2)
    return cd


def calculate_drag(cd: float, rho: float, velocity_mph: float, area: float) -> float:
    """Calculate drag force using D = Cd * rho * V^2 * A / 2."""
    velocity_mps = mph_to_mps(velocity_mph)
    return cd * rho * (velocity_mps ** 2) * area / 2.0


def get_lift_coefficient(pitch_angle: int) -> float:
    """Return Cl for a given pitch angle."""
    return LIFT_COEFFICIENTS[pitch_angle]


def calculate_lift(cl_value: float, rho: float, velocity_mph: float, area: float) -> float:
    """Calculate lift force using L = Cl * rho * V^2 * A / 2."""
    velocity_mps = mph_to_mps(velocity_mph)
    return cl_value * rho * (velocity_mps ** 2) * area / 2.0


# =========================================================
# PITCH STATE
# =========================================================

def get_pitch_state(pitch_angle: int):
    """
    Classify pitch into:
    - PL: pitch too low
    - PN: pitch normal
    - PH: pitch too high

    Rules:
    - 0   -> PL
    - 5,10,15 -> PN
    - 18  -> PH
    """
    if pitch_angle == 0:
        return 1, 0, 0, "Pitch Too Low"
    elif pitch_angle in [5, 10, 15]:
        return 0, 1, 0, "Pitch Normal"
    else:  # 18
        return 0, 0, 1, "Pitch Too High"


# =========================================================
# BOOLEAN INPUTS
# =========================================================

def determine_boolean_inputs(thrust: float,
                             drag: float,
                             lift: float,
                             weight_n: float,
                             max_drag: float,
                             pitch_angle: int) -> dict:
    """
    Convert aerodynamic results into Boolean input signals.

    Definitions:
    - T = 1 if thrust > drag
    - L = 1 if lift >= weight
    - Dmax = 1 if drag <= max_drag
    - Dhigh = 1 if drag > max_drag
    - PL, PN, PH from pitch angle
    """
    t_value = 1 if thrust > drag else 0
    l_value = 1 if lift >= weight_n else 0
    dmax_value = 1 if drag <= max_drag else 0
    dhigh_value = 1 if drag > max_drag else 0

    pl_value, pn_value, ph_value, pitch_label = get_pitch_state(pitch_angle)

    return {
        "T": t_value,
        "L": l_value,
        "Dmax": dmax_value,
        "Dhigh": dhigh_value,
        "PL": pl_value,
        "PN": pn_value,
        "PH": ph_value,
        "PitchLabel": pitch_label
    }


# =========================================================
# OUTPUT LOGIC
# =========================================================

def evaluate_outputs(boolean_inputs: dict) -> dict:
    """
    Evaluate system outputs based on Boolean logic.

    Final logic (aligned with report):

    - S     = T · L · Dmax
    - U     = ¬S
    - R     = ¬T + ¬Dmax
    - P     = PL + PH
    - STALL = ¬L + PL
    """
    t_value = boolean_inputs["T"]
    l_value = boolean_inputs["L"]
    dmax_value = boolean_inputs["Dmax"]
    pl_value = boolean_inputs["PL"]
    ph_value = boolean_inputs["PH"]

    # Safe condition
    s_value = 1 if (t_value == 1 and l_value == 1 and dmax_value == 1) else 0

    # Unsafe is the complement of safe
    u_value = 1 if s_value == 0 else 0

    # Thrust/drag correction: R = ¬T + ¬Dmax
    r_value = 1 if (t_value == 0 or dmax_value == 0) else 0

    # Pitch correction: P = PL + PH
    p_value = 1 if (pl_value == 1 or ph_value == 1) else 0

    # Stall warning: STALL = ¬L + PL
    stall_value = 1 if (l_value == 0 or pl_value == 1) else 0

    return {
        "S": s_value,
        "U": u_value,
        "R": r_value,
        "P": p_value,
        "STALL": stall_value
    }


# =========================================================
# DISPLAY FUNCTIONS
# =========================================================

def display_lift_table(rho: float, velocity_mph: float, area: float):
    """Print lift values for the five required pitch angles."""
    print("\n=== Lift Table for the 5 Pitch Angles ===")
    print(f"{'Pitch':<10}{'Cl':<10}{'Lift (N)':<15}")

    for pitch_angle in VALID_PITCH_ANGLES:
        cl_value = get_lift_coefficient(pitch_angle)
        lift = calculate_lift(cl_value, rho, velocity_mph, area)
        print(f"{pitch_angle:<10}{cl_value:<10.2f}{lift:<15.2f}")


def display_inputs(flight_data: dict, cl_value: float):
    """Print the input values used in the analysis."""
    print("\n=== Input Values ===")
    print(f"Air density (rho):        {flight_data['rho']}")
    print(f"Velocity (mph):           {flight_data['velocity_mph']}")
    print(f"Reference area (m^2):     {flight_data['area']}")
    print(f"Thrust (N):               {flight_data['thrust']}")
    print(f"Maximum drag allowed (N): {flight_data['max_drag']}")
    print(f"Pitch angle (deg):        {flight_data['pitch_angle']}")
    print(f"Lift coefficient (Cl):    {cl_value}")


def display_results(cd: float,
                    drag: float,
                    lift: float,
                    weight_n: float,
                    boolean_inputs: dict,
                    outputs: dict):
    """Print aerodynamic results, Boolean inputs, and system outputs."""
    print("\n=== Aerodynamic Results ===")
    print(f"Drag Coefficient (Cd): {cd:.4f}")
    print(f"Drag Force (N):       {drag:.2f}")
    print(f"Lift Force (N):       {lift:.2f}")
    print(f"Weight (N):           {weight_n:.2f}")

    print("\n=== Pitch State ===")
    print(boolean_inputs["PitchLabel"])

    print("\n=== Boolean Inputs ===")
    print(f"T:     {boolean_inputs['T']}")
    print(f"L:     {boolean_inputs['L']}")
    print(f"Dmax:  {boolean_inputs['Dmax']}")
    print(f"Dhigh: {boolean_inputs['Dhigh']}")
    print(f"PL:    {boolean_inputs['PL']}")
    print(f"PN:    {boolean_inputs['PN']}")
    print(f"PH:    {boolean_inputs['PH']}")

    print("\n=== System Outputs ===")
    print(f"S:     {outputs['S']}")
    print(f"U:     {outputs['U']}")
    print(f"R:     {outputs['R']}")
    print(f"P:     {outputs['P']}")
    print(f"STALL: {outputs['STALL']}")


# =========================================================
# BLACK BOX LOG
# =========================================================

def store_log_entry(flight_data: dict,
                    cd: float,
                    drag: float,
                    lift: float,
                    boolean_inputs: dict,
                    outputs: dict):
    """Store one full analysis in the black box log."""
    black_box_log.append({
        "flight_data": flight_data,
        "Cd": cd,
        "drag": drag,
        "lift": lift,
        "boolean_inputs": boolean_inputs,
        "outputs": outputs
    })


def show_black_box_log():
    """Print all stored log entries."""
    print("\n=== Black Box Log ===")

    if not black_box_log:
        print("No log entries stored yet.")
        return

    for index, entry in enumerate(black_box_log, start=1):
        print(f"\n--- Entry {index} ---")

        print("Flight Data:")
        print(f"  rho:          {entry['flight_data']['rho']}")
        print(f"  velocity_mph: {entry['flight_data']['velocity_mph']}")
        print(f"  area:         {entry['flight_data']['area']}")
        print(f"  thrust:       {entry['flight_data']['thrust']}")
        print(f"  max_drag:     {entry['flight_data']['max_drag']}")
        print(f"  pitch_angle:  {entry['flight_data']['pitch_angle']}")

        print("\nCalculated Results:")
        print(f"  Cd:   {entry['Cd']:.4f}")
        print(f"  Drag: {entry['drag']:.2f} N")
        print(f"  Lift: {entry['lift']:.2f} N")

        print("\nBoolean Inputs:")
        print(f"  T:          {entry['boolean_inputs']['T']}")
        print(f"  L:          {entry['boolean_inputs']['L']}")
        print(f"  Dmax:       {entry['boolean_inputs']['Dmax']}")
        print(f"  Dhigh:      {entry['boolean_inputs']['Dhigh']}")
        print(f"  PL:         {entry['boolean_inputs']['PL']}")
        print(f"  PN:         {entry['boolean_inputs']['PN']}")
        print(f"  PH:         {entry['boolean_inputs']['PH']}")
        print(f"  Pitch State:{entry['boolean_inputs']['PitchLabel']}")

        print("\nOutputs:")
        print(f"  S:     {entry['outputs']['S']}")
        print(f"  U:     {entry['outputs']['U']}")
        print(f"  R:     {entry['outputs']['R']}")
        print(f"  P:     {entry['outputs']['P']}")
        print(f"  STALL: {entry['outputs']['STALL']}")


# =========================================================
# MENU + MAIN FLOW
# =========================================================

def print_menu():
    """Print the main menu."""
    print("\n==============================")
    print("MCO Re-entry Monitoring System")
    print("==============================")
    print("1. Run new flight analysis")
    print("2. Show black box log")
    print("3. Show lift table")
    print("4. Exit")


def get_flight_input() -> dict:
    """Read all flight inputs from the user."""
    print("\nEnter flight data:")
    rho = get_float_input("Air density rho (kg/m^3): ")
    velocity_mph = get_float_input("Velocity (mph): ")
    area = get_float_input("Reference area A (m^2): ")
    thrust = get_float_input("Thrust (N): ")
    max_drag = get_float_input("Maximum allowable drag (N): ")
    pitch_angle = get_int_input(
        "Pitch angle (choose 0, 5, 10, 15, or 18): ",
        VALID_PITCH_ANGLES
    )

    return {
        "rho": rho,
        "velocity_mph": velocity_mph,
        "area": area,
        "thrust": thrust,
        "max_drag": max_drag,
        "pitch_angle": pitch_angle
    }


def run_analysis():
    """Run one full flight analysis."""
    cd = calculate_drag_coefficient()
    weight_n = pounds_to_newtons(MCO_WEIGHT_LB)

    flight_data = get_flight_input()

    cl_value = get_lift_coefficient(flight_data["pitch_angle"])
    drag = calculate_drag(cd,
                          flight_data["rho"],
                          flight_data["velocity_mph"],
                          flight_data["area"])
    lift = calculate_lift(cl_value,
                          flight_data["rho"],
                          flight_data["velocity_mph"],
                          flight_data["area"])

    boolean_inputs = determine_boolean_inputs(
        thrust=flight_data["thrust"],
        drag=drag,
        lift=lift,
        weight_n=weight_n,
        max_drag=flight_data["max_drag"],
        pitch_angle=flight_data["pitch_angle"]
    )

    outputs = evaluate_outputs(boolean_inputs)

    display_inputs(flight_data, cl_value)
    display_results(cd, drag, lift, weight_n, boolean_inputs, outputs)

    store_log_entry(flight_data, cd, drag, lift, boolean_inputs, outputs)


def show_lift_table_menu():
    """Ask for values and show lift table for all five pitch angles."""
    print("\nEnter values for lift table:")
    rho = get_float_input("Air density rho (kg/m^3): ")
    velocity_mph = get_float_input("Velocity (mph): ")
    area = get_float_input("Reference area A (m^2): ")
    display_lift_table(rho, velocity_mph, area)


def main():
    """Main program loop."""
    while True:
        print_menu()
        choice = get_int_input("Choose an option (1-4): ", [1, 2, 3, 4])

        if choice == 1:
            run_analysis()
            press_enter()
        elif choice == 2:
            show_black_box_log()
            press_enter()
        elif choice == 3:
            show_lift_table_menu()
            press_enter()
        else:
            print("Exiting program. Goodbye.")
            break


# Start the program
if __name__ == "__main__":
    main()
