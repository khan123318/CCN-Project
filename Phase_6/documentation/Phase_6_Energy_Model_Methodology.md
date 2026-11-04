# Phase 6 — Energy Model Methodology

## 1. Purpose

Phase 6 introduces an active-idle energy estimation model for the logical OpenFlow switches in the Energy-Aware Network Digital Twin. It converts the selected network path and experiment duration into estimated energy consumption.

The model is a simulation estimate. It does not measure electrical power consumed by the physical computer, VM, or network equipment.

## 2. Model Scope

The model includes four logical switches: S1, S2, S3 and S4. Network links L1-L7 remain documented in the resource inventory but do not contribute separate energy values. This avoids assigning unsupported electrical power values to virtual links.

All four switches use the same generic logical-switch power profile. A switch on the selected path is classified as active. An inventoried switch outside the selected path is classified as idle. Idle switches remain powered in the model; no physical power-down is assumed.

## 3. Active-Idle Classification

The selected path is defined in resource_inventory.json. The model extracts the switch identifiers belonging to that path.

For example, P3 is H1-S1-S3-S4-H2. Its active switches are S1, S3 and S4. S2 is classified as idle.

This classification is a simplified logical model. It does not establish that traffic physically powers individual switches on or off.

## 4. Energy Equation

The energy consumed by a resource in a constant power state is:

E = P x t

where E is energy in joules, P is power in watts and t is duration in seconds. Since one watt equals one joule per second, the result is in joules.

For the complete logical-switch inventory:

E_total = sum(P_active x t_active) + sum(P_idle x t_idle)

For a single experiment in which all switches share the same duration:

E_total = (N_active x P_active x t) + (N_idle x P_idle x t)

## 5. Power Assumptions

The project uses three illustrative scenarios. These values are simulation assumptions and are not vendor specifications or physical measurements.

| Scenario | Idle power | Active power |
|---|---:|---:|
| Low | 4 W | 5 W |
| Nominal | 5 W | 7 W |
| High | 6 W | 9 W |

The low, nominal and high scenarios support sensitivity analysis. They are not statistical confidence intervals.

## 6. Example Calculation for P3

P3 contains three active switches and one idle switch. For a 60-second experiment under the nominal scenario:

Active energy = 3 x 7 x 60 = 1260 J

Idle energy = 1 x 5 x 60 = 300 J

Total estimated energy = 1260 + 300 = 1560 J

The result is an estimate produced by the configured assumptions.

## 7. Sensitivity Analysis

The model calculates the same path and duration under low, nominal and high power assumptions. Comparing these results shows how the estimated energy changes when the assumed power profile changes.

The scenario comparison must not be presented as measured energy variation or measured energy savings.

## 8. Relationship with Phase 5

Phase 5 collected traffic and monitoring data for low, medium and high traffic workloads. The monitored links were L5 and L6, and the actual selected path was P3. Phase 5 utilization represents network traffic activity; it is not a measurement of electrical power.

Phase 6 uses its selected path and duration as inputs to the energy model. It does not convert Phase 5 utilization percentages directly into watts.

## 9. Limitations

- No physical power meter measurements are available.
- The switches are virtual OVS instances on the same VM.
- Summing logical-switch power assumptions does not calculate total VM or host electricity consumption.
- Links are excluded from the energy calculation.
- The model does not claim that idle switches are physically powered off.
- Results depend on the illustrative power assumptions.

## 10. Interpretation

The model provides a reproducible baseline for comparing logical active-idle energy estimates. Later optimization phases must compare energy estimates alongside throughput, delay, jitter and packet loss. Any claimed improvement must be supported by controlled experimental results and clearly identified model assumptions.
