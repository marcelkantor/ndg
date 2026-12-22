# On-car validation — cluster / head-up turn-by-turn on 260820 (v6)

Date: 2026-12-22. Vehicle: owner's Hyundai IONIQ 5 EU RWD, 5W.XXX.S5W_L.001.001.260820.
Package: local experimental **v6**, SHA-256
`a181ff50bcf1d37cb00183382b9363b5ee85def26b080ed97c8b39dedca54bac`.
Raw log directory: `logs/20261222-145643` (backed up locally outside git
as `test-results/v6-cluster-tbt-20261222-145643/logs`).

**Owner observation: after enabling guidance in Google Maps, turn arrows
appeared on the head-up display.** The logs show the complete sender path
below and 283 accepted navigation CAN sends.

## Receiver / navigation service

`aa-cluster-tbt.arm-145709/log.txt`:

```text
fingerprint OK  /app/lib/libreceiver-lib.so      (70e12aed…)
fingerprint OK  /app/lib/liblinux-head-unit.so   (8ede4130…)
dlopen handle=… LOADED
LOADED: aa_nav.so in AppProjection pid 3204
landmarks VALIDATED … hooks=1111111
ARMED: the next Android Auto connection gets the navigation-status service
FOLLOWER RUNNING (idle until the phone guides)
```

`aa-cluster-tbt.arm-145709/aa_nav.log`:

```text
14:58:02.370 initOptionalServices: NAV ENDPOINT CREATED by the factory code
14:58:02.390 AA VERSION: head unit asked for 1.6, the phone answered 1.7 status 0
14:58:02.900 NAV CHANNEL OPENED ch=10 endpoint=… type=2 (2=ENUM) gen=1
14:58:04.477 sent NavigationStatusStart (0x8001) via the factory NavigationStatusEndpoint::start()
14:58:49.858 NAV 0x8006 -> active=1 depart(1) side=0 … dest=1105 m eta=16:00/105 s … disp=0/1
14:58:49.859 NAV 0x8007 -> active=1 … dist=… dest=1105 m eta=16:00/105 s … disp=0/1
```

- Rich 1.6+ messages: **147** `0x8006` active guidance states and **147**
  `0x8007` states (0x8004/0x8005 fallback was not needed).
- Two `0x8003` route-ended messages; final receiver status had `bad=0`.
- Later messages contained manoeuvres and distances, e.g. a U-turn left,
  `dist=240 m`, route end at 15:01:54.

## Follower and actual CAN sends

The native session was up at 14:58:05 (`session=wireless wl=connected`), the
same run also selected the IONIQ 5 EV profile and sent the 2466-byte model.

`CANTX_20261222-145739.log`:

```text
14:58:49.915 nav-follow: GO … guidance ACTIVE; car 3D-High … translated frames
14:58:49.925 SENT id=0x227 [FF 00 00 20 00 00 00 00] nav-follow route state ACTIVE (0x0C7 status 1 …)
14:58:49.961 SENT id=0x115 [02 00 00 00 00 00 00 00] …
14:58:49.927 HU CAN-TX listener running: frames on change only … no keep-alive
```

The source-ID lines are the CANService representation; each had a preceding
`3D-THEORY` translation to the real 3D-High ID:

| Logged sends | Count | Destination on bus |
|---|---:|---|
| `SENT id=0x115` | 111 | `0x4CC` — turn arrow / route state |
| `SENT id=0x1E7` | 109 | `0x4E8` — destination / arrival info |
| `SENT id=0x123` | 28 | `0x640` — lane/bar distance |
| `SENT TP id=0x49B` | 26 | `0x6E7` — text frames (TBT card, street, destination) |
| `SENT id=0x227` | 9 | `0x0C7` — navigation route state |
| **Total** | **283** | all accepted (`D-Bus method_return`) |

The follower also handled contention from the factory navigation:
`another app sent route state 0x0C7 … - re-sending ours` and
`another app's frame replaced ours on the cluster -> re-sent`. This is why
the optional `AA_NAVI_MUTE=0` test still produced working visual arrows in
this run; turning the mute helper on may reduce conflicts but is a separate
test (and the factory AppNavi build is not yet verified here).

When guidance ended at 15:01:55 CANService sent the allowed clear frames
(`0x115` no-route/cancel, `0x1E7` invalid, `0x227` status 0, `0x123` invalid,
text `F2/F0/F4` clears). Then it stopped because the record was no longer
active. No preconditioning was enabled in v6 (`AA_PRECOND=0`): the `0x0C7`
frames above are navigation route state, not a battery-heating request.

## Conclusion

The `aa-cluster-tbt` static port is **validated on this IONIQ 5 260820**:
both hashes satisfy the guards, all 7 receiver hooks arm, the factory
navigation endpoint is created and receives rich guidance, and the 3D-High
translation actually delivers arrow/text frames to the instrument/head-up
path. The owner saw arrows on the HUD. This does not yet establish accuracy of
every distance/word of text nor the optional HUD-list experiment; only the
observed arrow output is claimed.

Next: rebase the same validated ports onto official `develop` (v8), retest the
whole stack, then test mapping/preconditioning separately with `AA_PRECOND=1`.
