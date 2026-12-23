# IONIQ 5 EU, S5W_L 260820 — community port notes

Status (2026-12-23, v13): **EV-model, native wireless AA, HUD turn-by-turn,
N Sound with AA/Bluetooth music and BOTH manual DC and automatic Maps-to-charger
battery preconditioning validated on the owner's car.** Raw CAN proved the
conditioning mode and heater power for both preconditioning paths. N Sound's
v12 overlay muting was our wrong `NSOUND_MIX=1`; v13 media mix works with
streaming, while FM radio (separate tuner path) does not carry the synth.
Static analysis of the owner's dumped 260820 receiver found the same EV-shim
layout and guard bytes as 260128, so `ev-model/arm.sh` accepts its hash. The
on-car log then confirmed all five hooks, discovery of sensor 23, the phone's
request and repeated energy-model sends (101 models in one drive). See
[`VALIDATION-2026-12-22.md`](VALIDATION-2026-12-22.md).

The native wireless path was tested in a separate local assembly from the
unmerged PR #13 helpers plus the 260820 fingerprint allowlists; see
[`VALIDATION-WIRELESS-AA-2026-12-22.md`](VALIDATION-WIRELESS-AA-2026-12-22.md).
It is not yet part of upstream `develop`. CarPlay was not tested. Manual DC
preconditioning is confirmed below. A community-calibrated 77.4 kWh IONIQ 5
energy/charge profile is included; see [`IONIQ5-PROFILE.md`](IONIQ5-PROFILE.md)
for its sources and limits.

The `aa-cluster-tbt` allowlist was extended for the two 260820 libraries after
static verification of every shim landmark and byte guard — see
[`cluster-tbt-260820-findings.md`](cluster-tbt-260820-findings.md). v6 passed
on the car: the owner saw arrows on the head-up display, and the log shows
283 accepted translated sends — see
[`VALIDATION-CLUSTER-HUD-2026-12-22.md`](VALIDATION-CLUSTER-HUD-2026-12-22.md).
This is the first confirmed CAN-TX feature on this car. Manual DC
preconditioning was later confirmed in v12 by the raw heater-power feedback.

The latest upstream `develop` CI artifact (`9d463f2`, build
`v2026.12.18-43-g9d463f2`) is the base for the next offline candidate, v8.
It is a newer tree than the release used by v5/v6 and includes the latest
N Sound/CANService changes. Our EV binary, PR #13 native AA/vbtd binaries and
260820 allowlists are overlaid on it. The v8 on-car run confirmed wireless AA,
the EV model and the translated turn-by-turn sender on the new base. It also
recorded two **manual** preconditioning timer runs and their `0x0C7`/`0x4ED`
frames. The owner reports no visible preconditioning activation, so those
logs prove only the sender/cancel, not yet a BMS/heater response. See
[`VALIDATION-DEVELOP-V8-2026-12-22.md`](VALIDATION-DEVELOP-V8-2026-12-22.md)
and [`PRECONDITIONING-260820-FINDINGS.md`](PRECONDITIONING-260820-FINDINGS.md).
The v10 run then exercised a **full 10-minute DC timer** and the automatic
Maps relay (18 accepted frames from the relay). Still no visible preconditioning
activation was reported. That rules out a short timer as the sole explanation.
The **v11 diagnostic** package is now on the test stick with both
`DEBUG_TOOLS=1` and `CAN_RECORD=1` so it actually writes raw CAN for checking
`0x25D`/`0x2AD` feedback. v10 had `CAN_RECORD=1` but developer tools off, so
no raw file was produced. See
[`PRECONDITIONING-260820-FINDINGS.md`](PRECONDITIONING-260820-FINDINGS.md)
for the measured sends and open hypotheses.

The combined **v12** candidate bundles that diagnostic with two non-heating
tests: `NSOUND_AUTO=1` (new develop N Sound, profile I5 turbo, moderate volume,
`NSOUND_MIX=1` over any source) and `AA_NAVI_MUTE=1` (optional suppression of
factory AppNavi frames that repeatedly overwrote ours; fail-closed if the
navigation build is unknown). It is built offline as
`test-build/NDG-260820-bundle-v12.zip`, SHA-256
`15993df0a47cc82a97ab13001ffde02e4d8aef0969ea691b951a56ab578f7eeb`, and
is now deployed on the test stick (replacing v11; no v11 logs existed).

### v12 results and v13 audio fix

The combined v12 run on 2026-12-23 validated all three domains:

- **Manual DC preconditioning works:** raw can0 `0x25D` showed mode 2,
  heater power rising from 0 to **4.6 kW about 66 s** after the DC timer
  started, **4.0–4.8 kW** for about **161 s**, then 0 at the cancel;
  `0x2AD` indicator went 0 → 1 → 0. The timer sent 47 accepted frames.
  This supersedes the earlier negative observations. Automatic Maps-to-charger
  activation still needs a run whose destination really is a charger.
- **N Sound works:** the develop binary produced profile 3 audio, but v12's
  `NSOUND_MIX=1` opened the navigation overlay (`SetAudioMixingCHChange
  [01 01]`, output `navi_mixer`), which muted radio/streaming. Upstream's own
  code says both overlay channels behave like voice prompts and makes
  `NSOUND_MIX=0` (main media mixer) the default. v13 sets 0, auto=1,
  volume=80; other audio must be retested with streaming/music, not FM alone.
- **Arrows/HUD still worked.** `AA_NAVI_MUTE=1` itself was inert: the helper
  refused this AppNavi build-id `0c093096…` (`LANDMARK FAIL … NOTHING hooked`)
  and later refused because AppNavi was restarting. v13 sets it back to 0.

Full raw evidence is in
[`VALIDATION-V12-20261223.md`](VALIDATION-V12-20261223.md).
The current v13 test package is `NDG-260820-audiofix-v13.zip`, SHA-256
`3b5212da204dc6f984d209cfda73fbaa615e3c0a06d59d6f0aab740d874c92d7`,
deployed on the stick. It also leaves the automatic Maps preconditioning relay
enabled with DC connector 2 and raw CAN recording.

### v13 final result (2026-12-23)

The v13 on-car run closed both open questions:

- **N Sound:** works together with AA Music/streaming; logs show
  `dev=main_mixer`, profile3 volume80, no overlay channel. It does not play
  under FM radio (hardware tuner path) — the owner accepts that, and radio
  itself is no longer muted.
- **Automatic Maps preconditioning:** a Maps route to a 350 kW charger made the
  relay send 28 accepted frames (3×`0x227`→`0x0C7`, 25×`0x558`→`0x4ED`).
  Raw CAN then showed mode2, heater **4.1–4.7 kW for ~58 s**, first 4.5 kW
  ~68 s after GO, returning to 0 W **~0.44 s after route cancel/hold**;
  `0x2AD` indicator 0x10→0x00. The relay chose connector3 (ultra) from the
  phone's 350 kW charger field. Both start and off are confirmed.

See [`VALIDATION-V13-20261223.md`](VALIDATION-V13-20261223.md). HUD arrows and
wireless AA/EV remained active; `AA_NAVI_MUTE` was not responsible (helper
does not know this AppNavi build). Those are the applicable daily-use functions.

### Daily package v14

The test stick was replaced with the clean everyday package
`NDG-260820-daily-v14.zip`, SHA-256
`6bbe514923d933b0e1077ca72dbc28958774b8a1cfc6305544738d20361e8409`:
`DEBUG_TOOLS=0`, `CAN_RECORD=0`, `NSOUND_AUTO=0` (manual start only),
`NSOUND_MIX=0`, `NSOUND_VOL=80`, `AA_NAVI_MUTE=0`, with EV/AA/HUD/preconditioning
settings retained. The v13 logs were backed up first. The default branch of
the fork (`main`) now starts with a plain-language Polish installation guide
from stock through ERIS to NDG; technical material stays on this branch.
The daily ZIP is published in the fork release
<https://github.com/marcelkantor/ndg/releases/tag/ioniq5-260820-daily-v14>.
Progress was reported upstream as issue #20
(<https://github.com/cohaolain/ndg/issues/20>); PR #13 is closed, so the
report was moved to an open issue. Earlier details remain at
<https://github.com/cohaolain/ndg/pull/13#issuecomment-8005091135>.

### v15 — verified status labels in the hub

The stick now carries `NDG-260820-daily-v15.zip`, SHA-256
`58f1c18c5398cfaa705257eadf021c877bcf5653a17f92af5cf4b3cb41967adf`.
Runtime settings are identical to v14 (`NSOUND_AUTO=0`, `DEBUG_TOOLS=0`,
`CAN_RECORD=0`; EV/AA/HUD/preconditioning on). The only source change is in
`modules/core/_support.sh`: **only for `CARTYPE=NE` with firmware containing
260820**, the verified modules `android-auto`, `ev-model`, `aa-cluster-tbt`,
`precond` and `n-sound` are reported as `ok` with fork-specific notes, and the
firmware tier is shown as validated. Other tiers (dash, profile, carplay,
can-tx, power-widget) stay unchanged; other vehicle/firmware combinations are
unaffected. See [`STATUS-LABELS-v15.md`](STATUS-LABELS-v15.md).

## Target vehicle

| Field | Value |
|---|---|
| Vehicle | Hyundai IONIQ 5, Europe |
| Head-unit model | `NEAE.S5BLC.AEU` |
| Software | `NE_E.EUR.S5W_L.001.001.260820` |
| Head-unit OS | Linux, x86-64; kernel `4.1.27-abl` (built 2026-08-20) |
| Updater | original / legacy → **ERIS** |
| Root | ERIS 1.0.0, payload ran as uid 0, exit code 0 |

The owner's car is the same software family as the Sportage MY21 260820 image
discussed in [cohaolain/ndg#13](https://github.com/cohaolain/ndg/pull/13).
These four stock files are byte-identical to that image (full SHA-256):

| File | SHA-256 |
|---|---|
| `/app/bin/AppProjection` | `282841b2221205a4aa5cf89857848e48af20bd9c963b9280df2754a1a2bc0a55` |
| `/app/lib/liblinux-head-unit.so` | `8ede4130ca78f39002bb9ef2819f2bda34e6e6778ddf77213b1c408785a93348` |
| `/app/lib/libreceiver-lib.so` | `70e12aed5a5b5c450ad8498dd5fcf75b2946f5f82f0d52df0a1a9f1e2d6c5561` |
| `/app/bin/vbtd-51` | `36276845dce4d3ff0e7236d30b6e011762f57a3333e22708b37ada248b630b16` |

The stock vendor files themselves are proprietary and are deliberately **not**
committed. Only source, public hashes and independently derived offsets belong
in this repository.

## Scope of this branch

1. **EV energy model on 260820** — highest priority, because the end goal is
   Google Maps range / charge-stop planning on the owner's car.
   - `ev-model/arm.sh` now accepts the 260820 `libreceiver-lib.so` hash
     `70e12aed…` in addition to 260128, 260319 and 240710.
   - The dumped 260820 receiver has identical exported-symbol RVAs, GOT and
     vtable slots and prologue guard bytes. Details are in
     [`receiver-260820-findings.md`](receiver-260820-findings.md); no rebuilt
     shim was required for the static finding.
   - Validated on the car: all five hooks installed; sensor 23 advertised and
     requested; 101 energy models sent in one session. Wired Android Auto was
     tested without a hub by unplugging the RAM-loaded NDG stick and reinserting
     it afterwards to recover the log.
2. **Car profile for IONIQ 5** — added `ioniq5-lr-77400` to
   `ev-model/cars.json` using published Open-HMG community measurements for
   the 77.4 kWh long-range pack: road load, a 235 kW DC curve with taper, and
   NDG-compatible energy-model fields. It is explicitly unverified in NDG and
   is biased to the published RWD dataset; see [`IONIQ5-PROFILE.md`](IONIQ5-PROFILE.md).
   A rebuilt EV shim embedding this table awaits an on-car test.
3. **Native wireless Android Auto** — validated on the owner's car with the
   community PR #13 native/vbtd binaries compiled for the identical 260820
   image and the 260820 hashes added to both vbtd allowlists (`EXP_VBT` and
   `PROJ_VBT_HASHES`). This is an experimental local artifact, not merged
   upstream. Track upstream's own runtime-table port before rebasing.

## Milestone 1 (complete, static)

Read the stock `libreceiver-lib.so` (`70e12aed…`) statically and determine
whether the five EV-shim hook sites resolve to the same layouts. This is an
offline analysis on the owner's own unit; it does not modify the vehicle.

The lookup must remain fail-closed: unknown hashes or changed guard bytes keep
the shim inert. No CAN transmit is involved in the EV-model path.

Result: every EV-shim RVA, GOT/vtable slot and guard byte is identical in the
260820 receiver, so the change is deliberately the single extra hash rather
than a new speculative offset table.

Offline helper (owner's own copy only; do not commit the input binary):

```sh
python -m pip install pyelftools capstone
python research/ioniq5-eu-260820/analyze_receiver.py /path/to/libreceiver-lib.so --disasm
```

It reports the dynamic symbol RVAs, PLT/GOT relocation offsets, SensorSource
vtable entries and whether each known 260128 byte guard still matches. The
input is never modified and no vendor code is copied into the repository.

## Safety

This is an independent community branch, not a Hyundai/LG product and not an
upstream release. RAM-only NDG payloads are launched by ERIS; test parked,
with wired Android Auto first, and do not enable CAN-transmit features as part
of EV-model validation.
