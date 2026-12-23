# Battery preconditioning on IONIQ 5 260820 — sender accepted, activation not observed

> **Update 2026-12-23 — v12/v13 supersede the earlier negative conclusion.**
> Raw CAN from v12 `logs/20261223-114415` shows heater power 4.0–4.8 kW for
> about 161 s after the manual DC timer, mode 2 and indicator `0x2AD` 0→1→0.
> v13 additionally confirms the **automatic Maps-to-charger route**: relay GO
> at 14:55:51, first heater feedback 4.5 kW at ~14:56:59.8, 4.1–4.7 kW,
> 0 W ~0.44 s after route cancel/hold; 28 accepted relay frames. See
> [`VALIDATION-V12-20261223.md`](VALIDATION-V12-20261223.md) and
> [`VALIDATION-V13-20261223.md`](VALIDATION-V13-20261223.md).

Date: 2026-12-22. Evidence: local v8 run `logs/20261222-164633`
(`test-results/v8-develop-20261222-164633` in the working tree; raw logs
outside git).

## What was actually tested

`AA_PRECOND=0` in v8: the automatic Maps relay was disabled. The owner
started two **manual** preconditioning timers from the NDG page:

| Run | Timer | Main timer parameters | Actual result |
|---|---|---|---|
| 1 | 16:52:23 → 16:53:32 (69 s) | connector 3 "ultra", 15 km / 15 min | 0x4ED countdown + vendor invalid/cancel at stop |
| 2 | 16:53:52 → 16:54:17 (25 s) | connector 3 "ultra", 15 km / 15 min | 0x4ED countdown + vendor invalid/cancel at stop |

`PRECOND_20261222-165222.log` records 24 accepted D-Bus sends:

- `0x558` source → **`0x4ED`** actual, 20 sends. Example countdown:
  `[FF 00 00 00 00 0F 78 00]`; at cancel `[FF 00 00 00 00 FF FF 1F]`.
- `0x227` source → **`0x0C7`** actual, 4 sends. Start was
  `[FF 00 00 40 03 00 00 00]`; cancel `[FF 00 00 00 00 00 00 00]`.

`CANTX_*.log` confirms the follower paused while the manual timer was active.
The timer logs show the vendor cancel was transmitted at each stop.

**Owner observation: no preconditioning appeared to run; no visible heater
power rise was seen.** Thus this test confirms the NDG CAN sender and cancel
logic, but **does not confirm BMS/heater activation on this car**.

## Plausible reasons to test next (not yet proven conclusions)

Upstream research in `features/power-charts/PRECONDITIONING.md` says the
vehicle-side "Battery conditioning mode" must be ON and the BMS/VCU applies its
own SoC/temperature rules. The logged CAN SoC was 56% and EV config showed
15 °C; the car's Battery conditioning mode value was **not captured** in v8
(`CAN_RECORD=0`), so it is unknown whether it was ON.

Other differences between v8's timer and upstream's successful hand trials:

- the timers used connector **3 (ultra)**. Upstream hand trials documented
  for the 3D-High path used **2 (DC)**; connector 3 was not tested by hand
  there;
- the timers lasted only **69 s** and **25 s**. Upstream's Inster results put
  heater-on about 60 s after arming; its timing on this Ioniq 5 is not known.
  A 25 s run is too short to draw a conclusion, and the 69 s run was cancelled
  close to that delay;
- BMS enable conditions and whether this RWD trim has an active battery
  heater are vehicle-side unknowns. No diagnostic trouble code / heater-power
  feedback was decoded in v8.

These are hypotheses, not a claim that the car lacks a heater. The earlier v8
result must not be reported as “preconditioning worked”.

## Diagnostic package v10

Local `NDG-260820-precond-diag-v10.zip` (deployed to the stick after the v8
logs were backed up):

- sets `AA_PRECOND=0` (automatic Maps trigger paused for isolation),
- `PRECOND_CONN=2`, `AA_PRECOND_CONN=2` (DC, matching the hand-tested path),
- `PRECOND_MIN=15`, `PRECOND_KM=0` (full countdown),
- `CAN_RECORD=1` so raw can0/can1/can2 traffic is preserved for checking the
  vehicle feedback: mode in `0x25D` d5>>6, heater power `0x25D` d2 ×100 W,
  indicator `0x2AD` d1 b4–5 (per upstream Ioniq 5 reverse engineering).

Before/while testing verify the car's EV settings **Battery conditioning mode
is ON**. Run the manual timer for the full 15 minutes while observing the NDG
Preconditioning page/cluster; do not stop after one minute. At the end cancel,
then collect both `logs/<time>/` and `recordings/can/<time>/can_all.log*`.
Until that shows activation or decoded heater power, automatic preconditioning
from Maps and claims of a working heater remain unverified.

## v10 on-car result — full DC timer still produced no visible activation

Run: `logs/20261222-174350`, backed up locally outside git as
`test-results/v10-precond-diag-20261222-174350/logs`.

The owner's v10 run was much more conclusive than v8:

- `precond.start.log` / `PRECOND_20261222-174802.log`: the first manual timer
  started **17:48:02**, connector **2 (DC)**, **10 km / 10 min**. It ran to its
  natural end at **17:58:03**, then handed back to the Maps relay without a
  cancel (the running config had `AA_PRECOND=1`, set through the UI).
- A second timer was started at 17:58:56: 15 km / 15 min, then re-targeted
  ultra→DC while running; it was stopped at 17:59:09 and handed back to Maps.
- Timer log: **121 accepted sends** = 3 × `0x227` and 118 × `0x558`, i.e.
  0x0C7 status/connector and 0x4ED countdown (including the re-targets).
- The **automatic Maps relay also worked as a transmitter**: it identified a
  destination with the phone's charging-station field (350 kW), started with
  status 2, sent a 5 km countdown in km/min, handled pause/resume and clear;
  `CANTX` has 18 `precond-relay` sends (5 × `0x227` + 13 × `0x558`).
  All returned `D-Bus method_return`.
- The owner reports battery conditioning still did not start / no visible
  preconditioning effect. Therefore a short timer or ultra connector alone
  cannot explain the earlier negative result: even a full 10-minute DC run
  produced no observed heating.

No raw CAN was written in v10: `session.log` says
`recording off (developer tools off; CAN_RECORD=1 waits for them)`.
`hu_can_tx.log` is only the head unit's outgoing D-Bus traffic, not BMS
feedback. Thus v10 still cannot distinguish:

1. vehicle setting Battery conditioning mode not active / unavailable;
2. BMS decision not to heat at the present SoC/temperature/conditions;
3. the vehicle ignoring or not acting on these HU frames on this firmware;
4. a genuine difference from the upstream-tested 3D-High cars.

## v11 diagnostic — record the vehicle feedback

`NDG-260820-precond-diag-v11.zip` is on the stick (replaces v10; v10 logs are
backed up). It sets both **`DEBUG_TOOLS=1` and `CAN_RECORD=1`**, which is
required for actual raw capture. It keeps `AA_PRECOND=1`,
`AA_PRECOND_CONN=2`, `PRECOND_CONN=2`, `PRECOND_MIN=15`, `PRECOND_KM=0`.
The expected files are `recordings/can/<time>/can_all.log*`.

Owner report before the v11 run: the vehicle's EV settings **do contain the
Battery conditioning mode option and it is switched ON**. This was reported
verbally, not read from the raw CAN feedback. It removes "option missing or
explicitly OFF" as the likely explanation and raises the importance of
checking whether the car reports mode=2 in `0x25D` and whether the BMS acts on
our frames (temperature/SoC conditions remain unknown). v11 has not yet been
run at the time of this note.

After a supervised READY test with the manual DC timer (full 15 min) and/or
Maps to a charger, these raw frames can be checked against the upstream
layout: `0x25D d5>>6` = battery condition mode, `0x25D d2×100 W` = heater
power, `0x2AD d1 b4–5` = conditioning indicator. That is needed before
deciding whether the problem is a vehicle setting, BMS decision, or the CAN
request itself.
