# On-car run — develop-based v8 with IONIQ 5 ports (2026-12-22)

Vehicle: owner's IONIQ 5 EU RWD `NE_E.EUR.S5W_L.001.001.260820`, ERIS 1.0.0.
Package: local `NDG-260820-develop-full-v8.zip`, SHA-256
`7405bf8a09fe1aa1d30cd8f1faeeab2a02b3f58ecb584bd5e4b71cb81bc23000`.
Base: official upstream `develop` CI artifact at `9d463f2`, build
`v2026.12.18-43-g9d463f2`, plus our EV/profile and native AA ports and
260820 allowlists for both native AA/vbtd and `aa_nav`.

Raw log directory: `logs/20261222-164633`, copied locally outside git to
`test-results/v8-develop-20261222-164633/logs`.

## Wireless AA and EV-model

- `session.log` / `ndg-build.conf`: develop build `v2026.12.18-43-g9d463f2`;
  `RUN_android_auto=1`, `RUN_ev_model=1`, `RUN_aa_cluster_tbt=1`,
  `RUN_precond=1`, `RUN_can_tx=1`.
- `ev_aa_model.log`: the rebuilt EV binary runs under the newer base:
  `car data: Hyundai IONIQ 5`, `charging curve SENT`,
  `ENERGY MODEL SENT #1: 43344 Wh of 77400 Wh (soc=56% from CAN)`,
  `car=ioniq5-lr-77400 curve=ioniq5-lr-77400 len=2466`,
  `PHONE REQUESTED sensor 23 -> replied SUCCESS`.
- `android-auto.wireless-164653/native.log`:
  `landmarks VALIDATED`, `SPP #1 connected`, `PHONE_TCP_CONNECTED on :5288`,
  `NATIVE_CONNECTED_DEVICE=1`.
- `aa_session.log`: first `session=wireless wl=connected` at 16:48:12,
  then two brief drops and a second/third SPP at 16:49:20 / 16:49:41.
  The third TCP session stayed up through the end of the logged run
  (hold ended at 16:54:38 with `phone TCP session up - session stays`).
  Thus wireless AA works on the develop-based package. The short initial
  reconnects are recorded as observed behaviour; they may be phone toggling
  or the early session, not enough data to attribute the cause.

## Cluster / HUD turn-by-turn

- `aa-cluster-tbt.arm-164703`: both fingerprints OK, `aa_nav.so` loaded,
  receiver `ARMED` with 7 slots, `FOLLOWER RUNNING`.
- `aa_nav.log`: 109 active `0x8006` + 109 active `0x8007` rich guidance
  states and three `0x8003` end states; no landmark refusal or error.
- `CANTX_20261222-164738.log`: **181** accepted sends for navigation:

| Logged source | Count | Actual translated ID |
|---|---:|---|
| `0x115` | 80 | `0x4CC` |
| `0x1E7` | 55 | `0x4E8` |
| `0x49B` | 21 | `0x6E7` text |
| `0x227` | 12 | `0x0C7` route state |
| `0x123` | 11 | `0x640` |
| `0x4E1` / `0x4CF` | 1 / 1 | `0x680` / `0x681` lane guidance |

All are logged as accepted by the HUB D-Bus. The path that produced the
visible HUD arrows in v6 is therefore working again on the new base.

## Manual preconditioning was exercised — sender confirmed, heater effect not yet

`AA_PRECOND` stayed `0`; the Maps relay was not enabled. Nevertheless the
owner apparently used the manual preconditioning page in v8 and the log
records two runs:

| Time | Start → stop | Log result |
|---|---|---|
| 16:52:23 → 16:53:32 | connector 3, 15 km / 15 min | timer counted down; explicit invalid/cancel frames sent |
| 16:53:52 → 16:54:17 | connector 3, 15 km / 15 min | stopped early; explicit invalid/cancel frames sent |

`PRECOND_20261222-165222.log` has **24 accepted sends**:

- 20 × source `0x558` → actual **`0x4ED`**: countdown frames (e.g.
  `[FF 00 00 00 00 0F 78 00]`) and invalid/cancel at stop;
- 4 × source `0x227` → actual **`0x0C7`**: start status/connector and cancel.

The interlock log says data fresh and moving allowed; both stops used the
vendor cancel. During the timers the follower logged
`precond-relay: the manual preconditioning timer is running - it overrides Maps`.

This confirms the **manual CAN sender** works on the develop base. It does
**not** by itself prove the BMS closed the heater contactor or raised battery
temperature. Raw logs available here contain only sender-side confirmations,
not a decoded heater-power or battery-temperature response. The owner reports
**no visible preconditioning activation and no observed heater-power rise**
during those timers. Therefore this run did not establish battery heating;
see `PRECONDITIONING-260820-FINDINGS.md` for the follow-up diagnosis.
Automatic Maps→preconditioning remains a separate, not yet validated stage.
