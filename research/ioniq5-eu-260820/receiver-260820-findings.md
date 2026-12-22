# `libreceiver-lib.so` from firmware 260820 — EV-shim static findings

Date: 2026-12-22. Source: the owner's IONIQ 5 EU dump, firmware
`NE_E.EUR.S5W_L.001.001.260820`.

SHA-256 of the analysed file:
`70e12aed5a5b5c450ad8498dd5fcf75b2946f5f82f0d52df0a1a9f1e2d6c5561`
(2,213,856 bytes). The file itself is proprietary and is not part of this
repository.

The inspection was done offline with `analyze_receiver.py` and pyelftools;
disassembly was read with Capstone. It was then **validated on the car** the
same day; see [`VALIDATION-2026-12-22.md`](VALIDATION-2026-12-22.md).

## Result

**The existing EV shim's receiver layout is unchanged in 260820.** Its compiled
code and guard bytes do not need a new profile; the only gate was the firmware
allowlist in `ev-model/arm.sh`.

| Item | 260128 | 260820 | Result |
|---|---:|---:|---|
| `SensorType_IsValid` RVA | `0x1146b0` | `0x1146b0` | same |
| `sendSensorResponse` RVA | `0xde910` | `0xde910` | same |
| `handleSensorRequest` RVA | `0xde9f0` | `0xde9f0` | same |
| `addDiscoveryInfo` RVA | `0xdad10` | `0xdad10` | same |
| `routeMessage` RVA | `0xe00b0` | `0xe00b0` | same |
| `MessageRouter::queueOutgoing` RVA | `0xd33d0` | `0xd33d0` | same |
| `~SensorSource` D1 RVA | `0xe0ad0` | `0xe0ad0` | same |
| `~SensorSource` D0 RVA | `0xe0b60` | `0xe0b60` | same |
| `_ZTV12SensorSource` RVA | `0x40a8d8` | `0x40a8d8` | same |
| GOT `SensorType_IsValid` slot | `0x416bd0` | `0x416bd0` | same |
| GOT `handleSensorRequest` slot | `0x4181e0` | `0x4181e0` | same |

Details verified:

- The two GOT slots are `.rela.plt` `R_X86_64_JUMP_SLOT` entries for the
  expected imports.
- `_ZTV12SensorSource+0x38` points to `routeMessage`; `+0x48` points to
  `addDiscoveryInfo`; `+0x10` / `+0x18` give the D1 / D0 destructors. The route
  identity check matches.
- The first bytes at `hsr`, `addDiscoveryInfo`, `SensorType_IsValid`,
  `sendSensorResponse`, `queueOutgoing`, D1 and D0 all match the guards in
  `ev_aa_model_shim.c` for 260128, byte for byte.
- The project's existing file also exports all seven symbols to `dlsym` at
  exactly the RVAs above.

## Code change

`tooling/modules/ev-model/arm.sh` now accepts the 260820 receiver hash in
`EXP_RCV` and documents the expanded fingerprint. No machine-code changes or
rebuilt shim are required for this static finding; the existing
`ev_aa_model.so` guard logic validates this receiver using the same addresses.

## On-car validation (2026-12-22)

Confirmed in the owner's car log:

- `landmarks VALIDATED` and all five `HOOK INSTALLED` lines (3 GOT/vtable
  classes, five slots), then `ARMED`;
- `SENSOR 23 ADVERTISED in ServiceDiscoveryResponse`, sensor channel opened,
  and `PHONE REQUESTED sensor 23 (VehicleEnergyModel) -> replied SUCCESS`;
- 101 `ENERGY MODEL SENT` records before the session ended, with SoC read from
  the car's CAN (60%, then 59%) and the configured 77,400 Wh capacity.

Limits of this validation:

- The car matched the **fallback** profile (`no cars.json entry for
  CARTYPE=NE PVV=0x26`); an IONIQ 5 consumption/charging profile is still not
  calibrated, and the charging curve was not sent (`curve=none`). Capacity came
  from the user's `AA_EV_CAP_WH` setting, not from BMS measurement.
- Native wireless Android Auto still refuses this build because the separate
  AA helper/vbtd port is not included. Wired Android Auto was used.
- Cluster turn-by-turn and preconditioning were disabled and are not validated
  by this run.

All hook swaps remain guarded and a mismatch leaves the shim inert. The
260820 EV-model path remains opt-in until upstream chooses to mark it tested.
