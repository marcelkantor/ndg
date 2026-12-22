# IONIQ 5 EU, S5W_L 260820 — community port notes

Status: **EV-model receiver support added; first on-car validation pending**.
Static analysis of the owner's dumped 260820 receiver found the same EV-shim
layout and guard bytes as 260128, so `ev-model/arm.sh` now accepts its hash.
Nothing in this directory is a claim that the full 260820 port is complete or
that Maps has already received the model on this car.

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
   - Remaining work: verify on the car, wired Android Auto first, with the
     sensor-23 / energy-model log markers and a Maps screen check.
2. **Car profile for IONIQ 5** — NDG's `ev-model/cars.json` currently has
   Inster and EV6 data, with the fallback using Inster physics. The IONIQ 5
   profile needs battery variants and sourced/measured parameters; these must
   not be guessed. The `AA_EV_CAP_WH` setting is the initial override.
3. Only after the above is understood: check the separate AA native/vbtd port
   announced by the upstream maintainer and avoid duplicating it.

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
