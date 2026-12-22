# IONIQ 5 EU, S5W_L 260820 — community port notes

Status: **research / work in progress**. Nothing in this directory is a claim
that the EV model already works on this firmware. The validated NDG build at the
time this branch was opened targets 260128 and 260319; this branch is for the
owner's European IONIQ 5 on the newer build.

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
   - `ev-model/arm.sh` currently accepts only three `libreceiver-lib.so`
     fingerprints: 260128, 260319 and 240710.
   - `ev_aa_model_shim.c` resolves exported symbols but also has firmware-specific
     RVAs, GOT/vtable slots and prologue byte guards. Adding a hash to the shell
     script is necessary but not sufficient.
   - Work: identify the 260820 receiver layout, add a fail-closed firmware
     profile, verify on the car with wired Android Auto first.
2. **Car profile for IONIQ 5** — NDG's `ev-model/cars.json` currently has
   Inster and EV6 data, with the fallback using Inster physics. The IONIQ 5
   profile needs battery variants and sourced/measured parameters; these must
   not be guessed. The `AA_EV_CAP_WH` setting is the initial override.
3. Only after the above is understood: check the separate AA native/vbtd port
   announced by the upstream maintainer and avoid duplicating it.

## First milestone

Read the stock `libreceiver-lib.so` (`70e12aed…`) statically and determine
whether the five EV-shim hook sites resolve to the same layouts. This is an
offline analysis on the owner's own unit; it does not modify the vehicle.

The lookup must remain fail-closed: unknown hashes or changed guard bytes keep
the shim inert. No CAN transmit is involved in the EV-model path.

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
