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
| Native wireless Android Auto | **works on this car** | v5: SPP → Wi-Fi credentials → native TCP :5288, `session=wireless wl=connected`, twice in one run |
| Cluster turn-by-turn (3D-High translation) | **static port done; on-car pending** | v6; every receiver/head-unit symbol, relocation and byte guard checked; upstream drove it on IONIQ 6 and EV6 |
| Lane guidance / turn cards / destination / route state | enabled by the tested 3D-High defaults in CANService | need to verify on this cluster; they share the v6 receiver/follower |
| HUD turn list (`AA_TBT_HUD_LIST`) | experimental, upstream default 0 | not enabled; only meaningful if the car has a windshield HUD; `AA_TBT_CARDS` is on by default and is the card the HUD mirrors |
| Maps → battery preconditioning (`AA_PRECOND=1`) | **not yet enabled in v6** | same `aa_nav.so` landmark port is required; separate CAN logic. Upstream drove it on EV6 (heater started), untested on IONIQ 5. Next stage after v6 |
| Manual preconditioning page | available once CAN TX tier is enabled | needs `TRY_UNTESTED=1` + `TRY_3D_CAN=1`; sends real battery-conditioning frames — staged test |
| Approved CAN TX test page | available but not tested here | developer feature; upstream describes 3D-High translation as owner-tested on IONIQ 6/EV6. Keep off during port validation |
| Mute factory navigation (`AA_NAVI_MUTE`) | not ported / off | helper knows older AppNavi builds (260319/260127); optional anti-flicker; no evidence the owner car's AppNavi is supported. Cluster should first be checked without it |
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
