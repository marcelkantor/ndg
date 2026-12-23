# NDG feature matrix — IONIQ 5 EU RWD, 5W.XXX.S5W_L.001.001.260820

Status after the v5 on-car run and the v6 static port (2026-12-22).
“Works” below means observed in the owner's logs; an upstream status on a
different car is not treated as proof for this one.

| Area | Status on this car | Evidence / remaining condition |
|---|---|---|
| Core, ERIS payload, Settings hub | works | every successful run; `ERIS.log`, NDG folders on the stick |
| Startup confirmation | works | no blocking prompt observed in the logged runs |
| CAN receive / dashboards | receive works | `canrx.log`: can0/can1 live, `family3DH`; vehicle SoC decoded from CAN. Not every gauge/label has been checked against the cluster |
| CAN Explorer | receive-only decoder running | `RUN_can_explorer=1`; developer tools can expose more pages (`DEBUG_TOOLS=1`) |
| EV-model profile | works as a sender; accuracy unverified | v5 log: `car=ioniq5-lr-77400 curve=ioniq5-lr-77400 len=2466`, live SoC from CAN; Maps showed battery info |
| Native wireless Android Auto | **works on this car (v5 and develop-based v8)** | v5: SPP → Wi-Fi credentials → native TCP :5288, connected twice. v8: three SPP sessions (two brief initial reconnects, then stable to end of logged run), EV-model simultaneously active |
| Cluster turn-by-turn (3D-High translation) | **works on this car (v6 and develop-based v8)** | v6: owner saw turn arrows on the head-up display; all 7 hooks armed, 147 `0x8006`/147 `0x8007` states, 283 accepted translated CAN sends, cleared at route end. v8 again sent 181 accepted navigation frames. See `VALIDATION-CLUSTER-HUD-2026-12-22.md` and `VALIDATION-DEVELOP-V8-2026-12-22.md` |
| Lane guidance / turn cards / destination / route state | sent successfully; visual fidelity not exhaustively checked | same receiver/follower; logs show lanes, TBT card/street/destination and route-state frames, plus re-asserts when factory navigation overwrote them |
| HUD turn list (`AA_TBT_HUD_LIST`) | experimental, upstream default 0 | not enabled; only meaningful if the car has a windshield HUD; `AA_TBT_CARDS` is on by default and is the card the HUD mirrors |
| Maps → battery preconditioning (`AA_PRECOND=1`) | **relay sender validated; automatic heater activation still pending charger-route pass** | v10: recognized 350 kW charger, sent 18 accepted status/countdown frames and clear. v12 last run had destination “not a charger”, so it correctly held; raw heater power remained 0. Need a Maps charger route under v13 |
| Manual preconditioning page (DC connector 2) | **WORKS — heater confirmed by raw CAN (v12)** | v12 run 11:44:15: timer DC 15 km/15 min started 11:47:50.584, sent 47 accepted frames. Raw `0x25D`: mode 2, heater 0→4.6 kW about 66 s after start→peak4.8 kW→0 at cancel (~161 s active). `0x2AD` can0 d1 0x00→0x10→0x00. Owner confirms. Earlier v8/v10 negative runs not representative; see `VALIDATION-V12-20261223.md` |
| Approved CAN TX test page | available but not tested here | developer feature; upstream describes 3D-High translation as owner-tested on IONIQ 6/EV6. Keep off during port validation |
| Mute factory navigation (`AA_NAVI_MUTE`) | **not ported to this AppNavi build; off in v13** | v12 tried helper: it injected but refused landmarks for AppNavi build-id `0c093096…` (known f872477e/1e0ebcda/a0b7a1dc), remained inert; later refused because AppNavi was restarting. Arrows/HUD worked without it. Port needs analysis of this car's AppNavi binary; optional anti-flicker, not a blocker |
| N Sound | **sound works on this car (v12); mixing fixed in v13 pending retest** | develop binary plays profile3/volume40 and follows inputs. v12 had `NSOUND_MIX=1` → overlay channel0x01 `navi_mixer`; radio/streaming were muted while engine played. Upstream code says both overlay channels behave like voice prompts; default is `NSOUND_MIX=0` media mixer. v13 sets0, auto=1, volume80; test with BT/AA/USB music. FM radio cannot open the head unit's own media output, so engine may be under it |
| Profile settings | generic feature; not exercised here | saved/applied separately; no firmware patch needed by design |
| Screen snapshots | upstream experimental; not exercised | behind `DEBUG_TOOLS=1`; could be enabled for a diagnostic run |
| Heavy recon | not run | `RECON_AUTO=0`; manual developer diagnostic |
| SSH | not tested | Wi-Fi private config absent; wireless AA temporarily owns wlan0. Enabling Wi-Fi AP/SSH competes with projection |
| PCAP | not tested | depends on SSH/private Wi-Fi configuration |
| Raw CAN recording | off | `CAN_RECORD=0`; can be enabled deliberately because it writes large logs |
| Syslog / developer docs / user scripts | present, not individually exercised | not firmware-in-place-hook modules; enable developer tools for visibility |
| Power widget | **not supported on this car's GUI** | upstream tier says “no” for ECO 3.0; it binds the new-GUI compass split-screen panel. Would need a separate UI implementation, not just an allowlist |
| SINON launcher entry | not applicable | SINON not installed; launcher is ERIS |
| Wireless CarPlay | out of scope for Android test; experimental even upstream | requires iPhone; separate worker/iAP2 path, not validated on this 260820 IONIQ 5 |

## Staging rule

Read-only telemetry and EV-model/AA were enabled first because they cannot
transmit vehicle control frames. Cluster TBT (v6) is the first CAN-TX stage and
is tested without preconditioning. Preconditioning/manual CAN TX come after the
receiver/follower is proven stable on this car. HUD list, N Sound and CarPlay
are not blockers for the core daily-use set and are not silently switched on.
