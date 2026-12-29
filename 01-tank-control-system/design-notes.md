# Control logic design notes

The design considers a syrup tank with two valves and four binary signals:

| Input | Meaning of 1 |
| --- | --- |
| Lm | Liquid is below the minimum level |
| Lx | Tank has not yet reached maximum level |
| F | Inlet flow is present |
| T | Required temperature is reached |

The desired outputs are the inlet valve (Vi) and outlet valve (Vo), where 1 means open. The design goal is to avoid simultaneous filling and draining, prevent overflow, and avoid dispensing syrup before the required temperature is reached.

The original coursework explored logic gates, a 16-row truth table, and scenarios including starting a refill, continuing a refill, full-tank dispensing, and draining at the required temperature.

## Limitations

The submitted outlet-valve expression and one of its expected test cases use different maximum-level conditions. They should be reconciled before treating the truth table as a validated implementation. The coursework is a conceptual exercise, not a tested industrial controller.
