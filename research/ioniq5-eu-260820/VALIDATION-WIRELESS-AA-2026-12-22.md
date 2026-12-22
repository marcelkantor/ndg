# On-car validation — wireless Android Auto + IONIQ 5 profile (2026-12-22)

Vehicle: Hyundai IONIQ 5 EU, RWD, `NE_E.EUR.S5W_L.001.001.260820`, ERIS 1.0.0.
This validates the **local experimental v5 test package**. It is not an
upstream NDG release and its native-AA binaries came from the unmerged
community PR #13.

## Build used for this test

- base runtime: official NDG v2026.12.18 (`main` release archive);
- EV-model: `arm.sh` accepts `70e12aed…`; `ev_aa_model.so` rebuilt from this
  branch's source with `cars.json` / `cars_gen.h` containing
  `ioniq5-lr-77400`;
- native AA: `ndg_aa_native.so` and `ndg_vbtd_bridge.so` built with
  `-DNDG_TARGET_KIA` from [h7io/ndg PR #13 commit `822381d`](https://github.com/cohaolain/ndg/pull/13),
  targeting the 260820 binary layout;
- fingerprint acceptance: the four 260820 hashes were added to `EXP_APP`,
  `EXP_LHU`, `EXP_VBT`, `EXP_RCV` in `wireless.sh`, **and** the vbtd hash was
  added to `PROJ_VBT_HASHES` in `projection-config.sh`.

The second allowlist is essential. v4 had only `EXP_VBT`; the bridge refused
the exact 260820 vbtd hash with `bridge: refused vbtd firmware fingerprint
36276845…`, tore the AP down, and the phone had no Bluetooth channel through
which to receive the Wi-Fi credentials. v5 added `PROJ_VBT_HASHES` as well.

## Evidence: wireless Android Auto

From `logs/20261222-141320` (the car-log clock; saved locally outside git):

```text
vbtd.log:
[14:14:45.707] === ndg_vbtd_bridge [Kia vbtd-51 260820 …] loaded into pid 2698 …
landmarks VALIDATED (not armed yet)
arm: HOOKED 0x2916 …
[14:20:34.924] SPP_CONNECTED: Android Auto slot 0 uipc_ch=11 -> linking protocol worker
bridge: LINKED Android Auto slot 0 -> /run/ndg_aa/spp.sock

native.log:
[14:20:34.925] bridge: SPP #1 connected -> starting native exchange
[14:20:35.026] wpp HU->phone [1 WifiStartRequest]
[14:20:35.074] wpp HU->phone [3 WifiInfoResponse]  (SSID + credentials sent over Bluetooth)
[14:20:39.661] PHONE_TCP_CONNECTED on :5288 (AA session over Wi-Fi)
[14:20:39.674] DeviceManager deviceType=1 (0 usb,1 wireless,2 none) NATIVE_CONNECTED_DEVICE=1

aa_session.log:
[14:20:43] session=wireless wl=connected (socket01=1 devw=1 …
            status=VERDICT: PHONE CONNECTED over Wi-Fi to the native AA server)
```

The user confirms Android Auto connected wirelessly. After a settings apply
restarted projection, the path connected a second time:

```text
14:23:26 session=none wl=starting
14:23:44 session=wireless wl=connected
native: [14:23:39.165] bridge: SPP #1 connected
native: [14:23:42.407] PHONE_TCP_CONNECTED on :5288 (AA session over Wi-Fi)
```

The phone was previously paired by Bluetooth; after the bridge was armed the
phone initiated SPP itself. No Wi-Fi password was entered by hand. The raw
SPP payload and credentials are deliberately not reproduced here.

## Evidence: IONIQ 5 profile and EV model over wireless AA

From `ev-model.arm-142316/ev_aa_model.log` (after a fresh injection into the
second AppProjection PID; the same profile was already selected in the first
connection):

```text
[14:23:42.203] discovery: SensorSource … sensors {1,2,3,10,13,21} -> {1,2,3,10,13,21,23} (23 inserted); fuel {10}; connectors {2,5}
[14:23:42.203] SENSOR 23 ADVERTISED in ServiceDiscoveryResponse
[14:23:42.865] car data: Hyundai IONIQ 5 (CARTYPE=NE)
[14:23:42.865] variant: Hyundai IONIQ 5 Long Range (77.4 kWh) [community, unverified] (77400 Wh from EV_AA_CAPACITY_WH is in its 72000..81000 Wh band)
[14:23:42.865] capacity 77400 Wh (EV_AA_CAPACITY_WH)
[14:23:42.865] charging curve SENT: Hyundai IONIQ 5 Long Range (77.4 kWh) (auto: this variant's cars.json curve)
[14:23:42.875] ENERGY MODEL SENT #1: 44118 Wh of 77400 Wh (soc=57% from CAN) car=ioniq5-lr-77400 curve=ioniq5-lr-77400 ch=6 len=2466 phone_requested_23=0
[14:23:45.048] PHONE REQUESTED sensor 23 (VehicleEnergyModel) -> replied SUCCESS
```

The previous fallback frame was 110 bytes with `curve=none`; the new frame is
**2,466 bytes** and names both the selected car variant and its charging
curve. In the first session the log recorded `sent 30 model(s)` when Android
Auto disconnected; the owner reports Maps showed vehicle battery information.
This confirms:

- `CARTYPE=NE` / PVV selects the IONIQ 5 profile rather than fallback;
- the configured 77,400 Wh capacity matches its band and is used;
- Maps is sent the IONIQ 5 charging curve and live CAN SoC;
- the full path also works for **wireless** Android Auto, without a USB cable
  or hub.

## Limits

- The profile is still community/unverified for prediction accuracy; it was
  copied from the Open-HMG RWD dataset (see `IONIQ5-PROFILE.md`). The owner
  confirmed the car is RWD. Usable capacity and real consumption/charge-time
  accuracy were not measured; charge-stop predictions must be compared with
  reality before relying on them.
- Native AA came from unmerged PR #13 and was built locally; official
  `upstream/develop` had not integrated it at test time. Do not treat this as
  an upstream release.
- Cluster turn-by-turn, preconditioning, CarPlay, N Sound and CAN TX were off
  and are not covered.
- Removing the FAT32 stick while logs were still being written corrupted
  files twice (Windows `chkdsk` repaired/truncated them). Quiesce the head unit
  before removal and keep backups. This is a test-media issue, not required
  for AA operation.

## Artifacts

- local experimental package: `NDG-260820-wireless-aa-test-v5.zip`
  (SHA-256 `fcc0c8005fb7b969bd1056558a4935c8bfc2ba6ad9ffd137faae68552818f8af`),
  built outside git from the sources described above;
- proof logs backed up locally under
  `test-results/v5-success-20261222-141320` — raw logs stay out of git
  because they contain transient hotspot credentials or device addresses.
