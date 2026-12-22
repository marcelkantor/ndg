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
| Maps → battery preconditioning (`AA_PRECOND=1`) | **sender works; vehicle activation NOT observed** | v10 proved the relay detects a Maps charging destination (350 kW), sends status/connector and periodic km/min, pauses/resumes and clears: 18 accepted frames. Owner reports no battery conditioning effect |
| Manual preconditioning page | **sender works; vehicle activation NOT observed** | v8 connector 3 for 69 s/25 s; v10 connector **2 DC for full 10 minutes** (17:48:02–17:58:03) plus re-targets: 121 accepted timer sends. Still no visible preconditioning. Current v11 turns on raw CAN capture (DEBUG_TOOLS=1 + CAN_RECORD=1) to read `0x25D`/`0x2AD` and determine whether BMS ignored or this car needs a different request |
| Approved CAN TX test page | available but not tested here | developer feature; upstream describes 3D-High translation as owner-tested on IONIQ 6/EV6. Keep off during port validation |
| Mute factory navigation (`AA_NAVI_MUTE`) | not ported / off | v6 proved arrows work without it, although logs show factory frames repeatedly overwrote ours and CANService re-sent. Helper knows older AppNavi builds (260319/260127); optional anti-flicker, not yet matched to this car's navigation build |
| N Sound | module starts; sound demo/tone generic | CAN-driven engine model is Inster-calibrated upstream. Need a separate IONIQ 5 mapping/calibration to be accurate; N Sound auto remains 0 |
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
