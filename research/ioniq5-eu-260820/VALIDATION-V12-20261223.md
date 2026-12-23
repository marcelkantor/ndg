# Combined v12 on-car test — preconditioning, N Sound and navi-mute

Date: 2026-12-23. Vehicle: owner's IONIQ 5 EU RWD 260820.
Package: `NDG-260820-bundle-v12.zip`, SHA-256
`15993df0a47cc82a97ab13001ffde02e4d8aef0969ea691b951a56ab578f7eeb`.

Three plug sessions were recorded: 11:44:15, 12:25:24 and 12:33:50. Logs and
raw CAN copies are stored locally outside git under
`test-results/v12-success-20261223` (39 MB total; not committed).
The last two sessions had no heater power; the first is the successful
preconditioning run.

## Manual DC preconditioning — CONFIRMED, real heater feedback

Owner observation: **preconditioning DC works**.

`logs/20261223-114415`:

- timer started **11:47:50.584**, `connector 2 (DC)`, 15 km / 15 min;
- `PRECOND_20261223-114747.log`: **47 accepted sends** (2 × `0x227`, 45 × `0x558`);
- timer stopped/cancelled **11:51:40.465**, with vendor invalid + cancel frames.

Raw `recordings/can/20261223-114415/can_all.log` (header t0 epoch
`1798026282`; bus can0, IDs `0x25D` and `0x2AD`) shows the actual vehicle
response:

| Quantity | Raw observation |
|---|---|
| Battery conditioning mode `0x25D d5>>6` | **2 = ON** throughout the recording |
| Heater power `0x25D d2 ×100 W` before timer | 0 W |
| First nonzero heater feedback | t = 255,260 ms → **4.6 kW**, about 66 s after timer start |
| Active heater feedback | 4.0–4.8 kW, 80 `0x25D` samples recorded; peak `0x30` → **4.8 kW** |
| Last nonzero / return to 0 W | t = 416,045 / 417,478 ms; zero practically at the cancel (within ~1 s) |
| Conditioning indicator `0x2AD d1 b4–5` (can0) | `0x00` → `0x10` (1) → `0x00` |

The raw 0x25D frames themselves carry the measured heater power and mode;
this is not merely acceptance of the D-Bus send. The heating period was
about 161 s in this deliberately short manual test, at roughly 4–4.8 kW.
Earlier v8/v10 negative observations were most likely conditions/timing
dependent; the v12 DC run with the car setting ON definitively proves the
manual path can activate the heater on this car.

### Automatic Maps relay still needs its own charger-route pass

The later 12:33:50 run had `AA_PRECOND=1`, but its Maps destination was
`(not a charger)`, so the relay correctly held with no precond sends; raw
`25D` had heater power 0 W in that run. The automatic Maps→charger route has
not yet been shown to heat on this car. v13 leaves the relay enabled with
connector 2 and raw CAN recording for that test.

## N Sound — audio works, but v12 overlay muted other sources

Owner observation: **N Sound worked but radio and streaming were no longer
audible while it played**. This is explained by our v12 setting, not by a
fault in the car's radio:

- `nsound/nsound_114445.log` (and the restart at 11:48:31):
  `== N Sound start … profile=3 vol=40` then
  `overlay channel 0x01 on … output navi_mixer`;
- `nsound/audioch.log`: `AppTestAgent … SetAudioMixingCHChange ay=[01 01]`,
  re-asserted every 5 s;
- NDG's own `_nsound.sh` in this develop artifact comments that on-car both
  overlay channels behaved like the navigation voice-prompt channel
  (duck/mute what is underneath, and AA media stayed dead after Stop).
  It therefore retires channel 2 and calls **`NSOUND_MIX=0` (media mix) the
  default**, while 1 is an experimental option.

Our v12 had set `NSOUND_MIX=1`; that was the error. It opened the vehicle's
navigation-overlay channel, so the engine was audible but other audio was
ducked/muted. v13 sets `NSOUND_MIX=0`, keeps `NSOUND_AUTO=1`, profile I5 turbo
and the owner's volume 80.

Hardware limitation documented in `_nsound.sh`: FM radio goes through the
tuner/amp path and cannot open the head unit's own media output, so with
media-mix mode the radio plays normally but N Sound may be inaudible under
it. Bluetooth, Android Auto music or USB media opens the output and the
engine is mixed over that music. Sounds of Nature can also serve as the
carrier; `NSOUND_SILENCE=0` leaves its tracks untouched, while
`NSOUND_SILENCE=1` would replace them with a silent track for engine-only.

## navi-mute — arrived in the process but inert on this AppNavi build

Owner observation: **navigation arrows work** (as in v6/v8). `AA_NAVI_MUTE=1`
did not contribute to that result:

- run 11:44:15: `navi_mute.so` loaded into `/navi/Bin/AppNavi` pid 3181, but
  `LANDMARK FAIL: AppNavi build-id 0c093096.. is not 260319's f872477e..,
  260127's 1e0ebcda.. nor 240710's a0b7a1dc..` —
  `landmarks NOT validated -> NOTHING hooked (inert)`;
- run 12:25:24 repeated the same inert injection;
- run 12:33:50 logged `REFUSED: AppNavi keeps restarting` before injection.

The helper failed closed and did not patch the unknown binary. v13 sets
`AA_NAVI_MUTE=0` to stop useless injection attempts. A real mute port needs
this AppNavi build (`0c093096…`) for landmark analysis; it is not a blocker
for visible arrows. CANService's existing re-assert logic already keeps the
arrows appearing when factory frames overwrite them.
