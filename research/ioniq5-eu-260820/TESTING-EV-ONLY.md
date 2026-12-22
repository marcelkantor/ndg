# First car test — EV model only, IONIQ 5 EU 260820 with ERIS

This is an experimental local test, not an NDG release and not a complete
260820 port. It uses NDG v2026.12.18 with the 260820 `libreceiver-lib.so`
fingerprint added to `ev-model/arm.sh`. The EV shim's machine code and the
release binary are unchanged.

## Scope and safety

Test **only the EV energy model** first. On this car build the separate native
wireless-AA helper and the cluster/preconditioning paths are not validated.
Do not enable wireless AA, cluster turn-by-turn, preconditioning, N Sound,
recording or developer tools as part of this test.

The test stick should be separate from other projection/Wi-Fi/CarPlay mods.
Use a parked car in READY with a wired Android Auto phone. The EV shim is a
receive-only consumer of SoC and sends its model only inside Android Auto; it
does not transmit CAN or MICOM messages. NDG is RAM-only: reboot without the
stick restores the factory state.

## Test settings

`TRY_UNTESTED=1` is needed because the EV model is in the existing
“try on other cars” tier. The test config therefore switches off everything
else that could auto-run from the untested/CAN side:

- `AA_EV_MODEL=1`, `AA_EV_CAP_WH=0` (start with auto; tune only after a result)
- `AA_WIRELESS_AUTO=0`
- `AA_CLUSTER_TBT=0`, `AA_NAVI_MUTE=0`, `AA_PRECOND=0`
- `NSOUND_AUTO=0`, `CAN_RECORD=0`, `DEBUG_TOOLS=0`, `SSH_AUTO=0`
- `CP_WIRELESS_AUTO=0`

Do not tap untested pages or CAN test controls in the hub during this run.

## Steps

1. Put the extracted test package in the root of an empty FAT32/exFAT stick.
   `payload.sh` must be at the root. Insert the stick into the car.
2. ERIS runs `payload.sh`; wait for NDG's Settings tile / startup. Do not
   connect the phone until the EV shim is armed (consult `ev_aa_model.log`).
3. Connect the phone by USB. Android Auto reads the sensor set only once per
   connection; if the phone was already projecting when the shim loaded,
   disconnect/reconnect it once.
4. On the parked car, check whether Maps offers/uses the car as an EV and
   whether a route with a charging stop shows arrival SoC. Compare the shown
   battery percentage with the dashboard. Do not rely on this experimental
   build for trip planning; do not drive while manipulating it.
5. Charging-time estimates may be unknown: a calibrated IONIQ 5 charging
   curve is not yet in `cars.json`. If capacity/SoC is wrong, record it and
   adjust `AA_EV_CAP_WH` only after confirming the usable capacity of the
   actual battery variant.

## Evidence to collect

Keep these files from the stick's latest `logs/<time>/`:

- `session.log` — look for `fingerprint OK /app/lib/libreceiver-lib.so`,
  `EV model: launched` and the support line for firmware 260820;
- `ev_aa_model.log` — look for `landmarks VALIDATED`, `HOOKS INSTALLED`,
  `SENSOR 23 ADVERTISED`, `PHONE REQUESTED sensor 23`, `ENERGY MODEL SENT`.

On `REFUSED`, `NOT validated`, `NOT armed` or a crash, stop and preserve the
logs; the guarded shim did not patch anything. NDG logs default to
`LOG_RAW=0` (identifiers scrubbed); still inspect logs before sharing them
publicly.

The static evidence is in [`receiver-260820-findings.md`](receiver-260820-findings.md).
This file describes the test procedure. The first successful dynamic run is
recorded in [`VALIDATION-2026-12-22.md`](VALIDATION-2026-12-22.md).

## IONIQ 5 with only one USB data port

You do not need a USB hub to test wired Android Auto. NDG runs from RAM, so
the launcher stick can be removed after the EV shim is armed:

1. Start the car in READY with the NDG stick inserted (best before connecting
   the phone). Wait until NDG is up and the EV-model background arm has had
   enough time to run (allow at least 30 seconds on a warm head unit; a cold
   boot may need longer), or confirm from `logs/<time>/ev_aa_model.log` on a
   PC that `HOOKS INSTALLED` / `ARMED` was written.
2. Remove the NDG stick while the head unit remains on. This only stops stick
   logging and CAN transmit; NDG and the already-injected EV shim continue
   from RAM. Do not power-cycle the car.
3. Connect the phone by USB cable to the now-free port. Android Auto should
   use normal wired projection; the shim advertises sensor 23 once for this
   connection.
4. After the Maps check, while the same boot is still running, reinsert the
   NDG stick. A re-plug starts a new log folder; `ev-model/arm.sh` detects
   that the shim is already mapped and re-arms through its FIFO, copying the
   in-RAM `/tmp/ev_aa_model.log` to the new folder. If the car is powered off
   before this recovery step, that RAM log is lost.

The first attempted test stick on 2026-12-22 had CRLF line endings in the
modified `arm.sh` because it was copied from a Windows worktree with
`core.autocrlf=true`. BusyBox did not execute it, so no EV-model folder or
shim log existed. The corrected package is materialised from the LF Git blob;
`.gitattributes` now forces LF for `*.sh` and `*.py`. The existing wireless-AA
button is a separate path and still refuses 260820 in that package.
