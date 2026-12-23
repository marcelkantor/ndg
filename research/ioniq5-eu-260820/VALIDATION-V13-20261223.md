# v13 on-car validation — N Sound media mix and automatic Maps preconditioning

Date: 2026-12-23. Vehicle: owner's IONIQ 5 EU RWD 260820.
Package: `NDG-260820-audiofix-v13.zip`, SHA-256
`3b5212da204dc6f984d209cfda73fbaa615e3c0a06d59d6f0aab740d874c92d7`.
Three runs: 14:53:38, 15:12:45, 15:33:52. Raw logs are backed up locally
outside git at `test-results/v13-success-20261223`.

## Automatic Maps → preconditioning — WORKING END-TO-END

Owner observation: **after setting a route to a charger the heater started;
after cancelling the route it switched off.**

Run `logs/20261223-145338` confirms the whole path:

- `aa_nav` receives the phone's charging-station field (destination reported
  as a **350 kW charger**).
- `CANTX_20261223-145439.log`:
  - `precond-relay: hold` at 14:54:40 (no route/charger yet);
  - **`precond-relay: GO` at 14:55:51.380**;
  - **28 accepted precond-relay sends**: 3 × `0x227` (status/connector) and
    25 × `0x558` (distance/time countdown), translated to `0x0C7` / `0x4ED`.
  - First status frame `[FF 00 00 40 03 00 00 00]` = status 2, **connector 3
    (ultra)**. The relay selected 3 from the phone's 350 kW charger data even
    though `AA_PRECOND_CONN=2` was present; this run therefore also proves the
    ultra connector path in automatic mode.
  - countdown represented the phone's distance/time, e.g. 2 km / 8 min then
    later 10 km / 14 min; clear invalid `0x4ED` and `0x227` cancel were logged.
  - `precond-relay: hold` at **14:57:57.729** after the route ended.

Raw `recordings/can/20261223-145338/can_all.log` (t0 epoch `1798037641`):

| Quantity | Raw vehicle feedback |
|---|---|
| Mode `0x25D d5>>6` | **2 = ON** throughout |
| Heater before route | 0 W |
| First heater feedback | raw t=178,801 ms → 14:56:59.801 → **4.5 kW**, ~68 s after relay GO |
| Heated feedback while route active | 34 `0x25D` samples, **4.1–4.7 kW** |
| Last nonzero | t=235,012 ms → 14:57:55.012 → 4.4 kW |
| Return to 0 W | t=237,166 ms → 14:57:58.166, **~0.44 s after relay hold** |
| Heater active span to zero | **58.365 s** |
| Indicator `0x2AD d1 b4–5`, can0 | `0x10` (active) → `0x00` |

The later 15:12 and 15:33 runs had heater power 0 W and mode 2; no precond GO
occurred there. Thus the positive result is specifically the route-to-charger
run above, both for start and for off-after-cancel.

This complements the earlier manual DC proof in `VALIDATION-V12-20261223.md`:
manual DC(2) and automatic Maps-to-charger (relay chose connector3) both
reach the BMS and switch the real heater on this IONIQ 5.

## N Sound + streaming — fixed; FM radio does not carry the synthesizer

Owner observation: **N Sound works together with streaming / AA Music;
it does not sound with the radio, which is acceptable/even preferable.**

v13 changed only the audio path choice (`NSOUND_MIX=0`, media mix) and kept
auto-start, I5 turbo profile, volume80. Logs confirm no overlay is created:

```text
nsound_145402.log:
== N Sound start: mode=run ... dev=main_mixer ... profile=3 vol=80
silent Sounds of Nature: off
```

(after the owner's restart at 14:55:24 the new `nsound_145519.log` also used
`dev=main_mixer`; there is no `overlay channel` line or audio-channel holder
in the v13 nsound logs). The previous v12 `SetAudioMixingCHChange [01 01]`
channel that muted other sources is gone.

This is the documented hardware behaviour in NDG's `_nsound.sh`: the FM tuner
is a separate amp path and cannot open the head unit's own media output;
Bluetooth / Android Auto music / USB media does open it, with N Sound mixed
over the music. So `NSOUND_MIX=0` is the correct setting for daily use.
`NSOUND_SILENCE=0` remains; if no music is playing and engine-only is wanted,
media > Sounds of Nature or `NSOUND_SILENCE=1` is the separate option.

## Remaining optional items

- `AA_NAVI_MUTE` remains off: v12 showed the helper does not know this car's
  AppNavi build-id `0c093096…`, so it was inert. HUD arrows work with the
  existing CANService re-assert logic.
- Power widget is not supported by ECO 3.0 GUI; CarPlay was not tested.
- For everyday driving after this validation, `CAN_RECORD`, `DEBUG_TOOLS` and
  `NSOUND_AUTO` can be switched off in NDG Settings if their diagnostics /
  auto-start sound are not wanted. Those are preferences, not prerequisites.
