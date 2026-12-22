# On-car validation — 2026-12-22

Vehicle: Hyundai IONIQ 5, Europe, `NE_E.EUR.S5W_L.001.001.260820`, ERIS 1.0.0.
Test package: NDG v2026.12.18 plus this branch's single extra
`EXP_RCV` hash `70e12aed…`; existing unmodified `ev_aa_model.so`.
Scope: EV energy model over **wired** Android Auto, parked. Wireless AA,
cluster turn-by-turn and preconditioning were disabled.

Result: **EV-model path validated on the car.** The user observed Google
Maps receiving battery information, and the shim log confirms the full path.
The logs were copied from the owner's USB stick and independently read back.

At the time of this wired run `cars.json` had no IONIQ 5 entry. A later commit
adds the community-calibrated `ioniq5-lr-77400` profile documented in
[`IONIQ5-PROFILE.md`](IONIQ5-PROFILE.md). Its selection, the charging-curve
send and a larger 2,466-byte energy frame were then confirmed on the same car
over wireless Android Auto; see
[`VALIDATION-WIRELESS-AA-2026-12-22.md`](VALIDATION-WIRELESS-AA-2026-12-22.md).
Prediction accuracy remains unmeasured.

## Evidence from `ev_aa_model.log`

Times are the car-log's `HH:MM:SS` (the first load was 2026-12-22 12:23:13):

```text
=== ev_aa_model shim v2 LOADED into pid 3191 (/app/bin/AppProjection) ===
config: capacity=77400 Wh … car=(match) soc_override=-1 … temp=15.0 C
landmarks VALIDATED: libreceiver-lib base=0x7f6d4271f000 …
HOOK INSTALLED GOT SensorType_IsValid       slot … (original kept)
HOOK INSTALLED GOT handleSensorRequest      slot … (original kept)
HOOK INSTALLED vtbl[0] ~SensorSource(D1)    slot … (original kept)
HOOK INSTALLED vtbl[1] ~SensorSource(D0)    slot … (original kept)
HOOK INSTALLED vtbl[7] addDiscoveryInfo     slot … (original kept)
ARMED: sensor 23 will be advertised on the NEXT Android Auto service discovery (phone connect)
…
discovery: FuelType ELECTRIC(10) was missing -> added
discovery: no EV connector types advertised -> added 2 type(s)
discovery: SensorSource … sensors {1,2,3,10,13,21} -> {1,2,3,10,13,21,23} (23 inserted); fuel {10}; connectors {2,5}
SENSOR 23 ADVERTISED in ServiceDiscoveryResponse (phone will see VehicleEnergyModel support)
sensor channel 6 OPEN … -> sending energy model every 5 s
car data: no car data (fallback estimates) (no cars.json entry for CARTYPE=NE PVV=0x26)
variant: no car data (fallback estimates) [estimate, unverified] (no car data)
capacity 77400 Wh (EV_AA_CAPACITY_WH)
charging curve NOT sent (no curve for this variant in cars.json): Maps shows charge time as unknown
ENERGY MODEL SENT #1: 46440 Wh of 77400 Wh (soc=60% from CAN) car=fallback curve=none ch=6 len=110 phone_requested_23=0
PHONE REQUESTED sensor 23 (VehicleEnergyModel) -> replied SUCCESS
…
ENERGY MODEL SENT #88: 45666 Wh of 77400 Wh (soc=59% from CAN) car=fallback curve=none ch=6 len=110 phone_requested_23=1
…
SensorSource … destroyed (session ended); sent 101 model(s); sender idle
```

`46440 = 77400 × 0.60` and `45666 = 77400 × 0.59`: the live SoC changed
from 60% to 59%, the configured capacity scaled the Wh, and the live-value
counter reached 101 before Android Auto disconnected. After reinserting the
NDG stick, `cmd: reload`, `cmd: arm`, `arm: already armed` and a final
`STATUS … armed=1 hooks=11111 … models_sent=101 last_soc=59` confirmed the
shim was still mapped in the same AppProjection PID.

The 5/5 hooks were installed with the unmodified EV-shim binary, which
confirms that the 260820 receiver layout is identical to 260128 as found by
the static analysis.

## Single USB port workaround

The car has one USB data port. NDG was started from its USB stick, then the
stick was unplugged while the head unit stayed on. The EV shim remained
mapped in AppProjection; the phone was connected to the freed port for wired
Android Auto. Reinserting the stick after the drive re-armed the already
loaded shim and copied the full RAM log to the second session folder
(`logs/20261222-122210/ev-model.arm-122238/ev_aa_model.log` contained the
first 11 lines; re-plug folder `logs/20261222-124209/ev-model.arm-124224/`
contained the complete 38-line log). The first failed run with CRLF in the
locally packaged `arm.sh` is not part of this validation.

## What this does and does not prove

Proven:

- on this EU IONIQ 5 260820, the existing 260128 EV-shim code validates and
  arms on the 260820 receiver;
- the head unit advertises Android Auto sensor 23 to the phone, the phone
  requests it, and live battery energy is sent repeatedly;
- the working values came from the car's CAN SoC and the user-set capacity.

Not proven / still limited:

- `cars.json` has no IONIQ 5 entry, so mass/road-load/consumption are the
  fallback estimates and no charging curve is sent. Arrival estimation and
  charge-stop quality are therefore not calibrated; Maps shows charge time
  as unknown.
- `AA_EV_CAP_WH=77400` was set by the owner. Usable energy per displayed 100%
  should be verified for this battery before trusting arrival percentages.
- Native wireless Android Auto still refuses this package with
  `REFUSED: firmware differs from the validated build` on the separate native
  helper fingerprints. That path requires upstream's announced port.
- No CAN transmit was enabled; cluster turn-by-turn and preconditioning were
  not tested.

Next technical work for a useful IONIQ 5 profile is to measure/confirm usable
capacity and consumption, then add a sourced or owner-measured charging curve.
