# Phase 8 — OpenFlow Transition Verification

Date: 13 November 2026

## Objective
Independently verify controller-selected paths against actual
Open vSwitch flow tables.

## Test Environment
- Controller: Ryu 4.34
- Protocol: OpenFlow 1.3
- Switches: S1, S2, S3, S4
- Hosts: H1, H2
- Verification: ovs-ofctl dump-flows

## Transition Results

| Transition | Result |
|---|---|
| P1 -> P2 | PASS |
| P2 -> P3 | PASS |
| P3 -> P1 | PASS |

## Expected Flow Distribution

| Path | S1 | S2 | S3 | S4 |
|---|---:|---:|---:|---:|
| P1 | 4 | 0 | 0 | 4 |
| P2 | 4 | 4 | 0 | 4 |
| P3 | 4 | 0 | 4 | 4 |

Each active switch has four Phase 8 flow entries:
two ARP forwarding rules and two IPv4 forwarding rules.

## Verification Findings
- Controller-selected path matched observed OVS forwarding rules.
- Expected switches contained the corresponding flow entries.
- Obsolete Phase 8 rules were not detected after transitions.
- All three tested transitions passed.

## Limitations
- Barrier Reply acknowledgements are not implemented.
- OpenFlow error messages are not yet tracked.
- Verification was performed after a two-second settling delay.
- Flow-table verification does not independently prove end-to-end
  application performance.

## Conclusion
All three tested routing paths and their transitions were
consistent with the expected OpenFlow forwarding configuration.
