# IONIQ 5 long-range energy profile for NDG EV-model

Status: **community/unverified profile added to `ev-model/cars.json`;
selected and transmitted on the car, prediction accuracy not yet measured**.
On 2026-12-22 the live log confirmed `CARTYPE=NE` selects this variant,
`charging curve SENT`, and a 2,466-byte energy-model frame was sent over
wireless Android Auto. The owner also confirmed that the car is **RWD**,
which matches the drivetrain bias of the published dataset used here. Actual
trip consumption, usable capacity and charge-stop predictions have not yet
been compared with measured trips/charging sessions.

## Attribution and inputs

Parameters were derived from the public, independent work in
[`Open-HMG/projection-ev-routing`](https://github.com/Open-HMG/projection-ev-routing)
at commit `f19967f`:

- `docs/ENERGY-MODEL.md` — IONIQ 5 road-load findings and 77.4 kWh reference
  curve, especially “Field findings (2026-11-21, a 2023 IONIQ 5's logs)”;
- `tools/build_ioniq5_model.py` — `CHARGE_CURVE` breakpoints and comments;
- `gpm-ev/.../ChargeCurve.java` — confirms the curve unit is charger-side
  maximum power and that it is linearly interpolated between energy points.

Only measured/selected numerical parameters were adapted to NDG's simpler
`cars.json` schema; no Open-HMG code is copied into this repository. The
derivation is reproducible from the constants below.

## NDG variant

`cars.json` entry `ioniq5-lr-77400` is selected by CARTYPE `NE` / PVV `0x26`
and the 72–81 kWh capacity band. Values:

| Field | Value | Basis |
|---|---:|---|
| capacity | 77,400 Wh | long-range reference pack; user's car was set to the same value. Owner should confirm usable capacity for their battery; degraded packs differ. |
| mass | 2,200 kg | Open-HMG IONIQ 5 model mass including driver/load. |
| peak motor | 168 kW | long-range RWD default in Open-HMG; owner confirmed this car is RWD. The EU RWD may be rated 160 kW; the small 8 kW difference in this parameter is not separately calibrated. |
| road load | A=190 N, B=0, C=0.40 N/(m/s)² | fit on 81 highway stretches of a 2023 IONIQ 5 RWD; a little conservative. |
| DC peak | 235 kW | peak of the referenced 800 V charge curve (charger-side). |
| OBC | 10.9 kW | Open-HMG AC limit. |
| DC efficiency | 0.95 | NDG shared default. |
| AC efficiency | 0.90 | NDG shared default. |
| regen | NDG shared default | **Not specifically calibrated for IONIQ 5.** |

The model should be treated as a calibrated starting point for a 77.4 kWh
IONIQ 5, biased to the published RWD dataset. An AWD or a degraded battery
needs its own measurements. Ambient/cold effects and driving style remain
model limitations.

## Charging curve adaptation

Open-HMG publishes charger-side power versus battery energy for the 77.4 kWh
reference:

| Energy (Wh) | SOC (%) | Charger-side limit (kW) |
|---:|---:|---:|
| 0 | 0 | 230 |
| 20,000 | 25.84 | 235 |
| 38,700 | 50.00 | 228 |
| 41,022 | 53.00 | 135 |
| 61,920 | 80.00 | 135 |
| 62,694 | 81.00 | 70 |
| 65,790 | 85.00 | 48.5 |
| 69,660 | 90.00 | 33.5 |
| 73,530 | 95.00 | 25.5 |
| 75,852 | 98.00 | 17 |
| 77,400 | 100.00 | 12 |

Open-HMG linearly interpolates this curve on the energy axis. For NDG's
101-point integer `curve_kw` array, the published breakpoints were linearly
interpolated at `energy = percent/100 * 77,400` for each integer percent
0…100 and rounded to the nearest kW. This reproduces 235 kW peak at 24–27%,
the 53% step to 135 kW, the 80% start of the taper, and 12 kW at 100%.

This is an energy-indexed average model of a thermally varying curve: the
published notes say the real step-down from full power depends on session
temperature/history, and cold packs charge slower. Maps' own server-side
route/ambient handling is still part of the prediction.

## Expected on-car log after installing the rebuilt shim

Instead of the previous `car data: no car data (fallback estimates)`, the
live log should report the IONIQ 5 selection and send a curve:

```text
car data: IONIQ 5 (CARTYPE=NE)
variant: Hyundai IONIQ 5 Long Range (77.4 kWh) [community, unverified] (…)
capacity 77400 Wh (EV_AA_CAPACITY_WH)
charging curve SENT: Hyundai IONIQ 5 Long Range (77.4 kWh) (auto: this variant's cars.json curve)
```

Then `ENERGY MODEL SENT` should say `car=ioniq5-lr-77400 curve=ioniq5-lr-77400`
and Maps can show charge-time estimates. The frame will be larger than the
previous 110-byte fallback model because it carries the nine charge-time
tables.

The rebuilt `ev_aa_model.so` is compiled from the same shim source plus the
generated table. Static checks: x86-64 ELF64, only `ev_aa_model_state` exported,
highest required GLIBC symbol version 2.17 (test target 2.19), and the
`ioniq5-lr-77400` profile string is embedded. On-car validation of this newly
rebuilt binary is still required.
