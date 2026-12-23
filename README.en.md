# IONIQ 5 EU 260820 — NDG step by step

**From a factory car, through ERIS, to fully working NDG.**

🇵🇱 [Polski](README.md) · **English**

This fork is a **tested on a real car** version of [NDG](https://github.com/cohaolain/ndg) for the **Hyundai IONIQ 5, European RWD Long Range 77.4 kWh**, with head unit **`NEAE.S5BLC.AEU`** and software **`NE_E.EUR.S5W_L.001.001.260820`**. If you have another software version, model year or car — **stop here**. Do not install this package “just to try”.

> ⚠️ **This is not an official Hyundai/Kia/LG or NDG release.** Modifying the head unit can affect your warranty or damage the system. Do it consciously, parked, with stable power and a spare USB stick. The authors are not liable for damage. This guide describes exactly what was installed and validated on one IONIQ 5 260820.

## What you get

After completing every step, these features work on your IONIQ 5:

- **wireless Android Auto** — no USB cable, no hub, no dashboard disassembly;
- **IONIQ 5 profile in Google Maps** — range, battery at arrival and charging-stop planning with a DC curve;
- **Google Maps turn-by-turn arrows on the HUD** (head-up display);
- **automatic battery preconditioning from Google Maps** — when guiding to a real charging station, switching off automatically when the route is cancelled;
- **manual preconditioning** from the NDG screen;
- **N Sound** — synthetic engine audio, **off by default**, started manually from the menu.

**Daily build: [`NDG-260820-daily-v15.zip`](https://github.com/marcelkantor/ndg/releases/latest/download/NDG-260820-daily-v15.zip)**  
SHA-256: `58f1c18c5398cfaa705257eadf021c877bcf5653a17f92af5cf4b3cb41967adf`

The daily build has developer tools and diagnostic recording disabled. N Sound does not start by itself. The EV, wireless AA, HUD and preconditioning features are ready to use.

**Hub badges (v15):** features verified on this exact car — Android Auto, EV model, HUD, Preconditioning and N Sound — no longer carry `untested`/`theory` badges; the hub shows them as tested. The badges remain only on features that have **not** been validated here: the Battery/Power, Speed/Chassis, ADAS and Climate dashboards, exploratory Profile, CarPlay and manual CAN TX. They are not hidden working features — they simply have not been tested on a 260820 IONIQ 5 yet.

---

## Before you do anything

1. **Check your car's software version.** In the car: **Settings → General → Version Info** (wording can vary slightly). It must show `NE_E.EUR.S5W_L.001.001.260820` (S5W_L), and the head unit `NEAE.S5BLC.AEU`. A different number = **do not continue**.
2. You can also use the official [Gen5W Quick Check](https://gen5w-check.jailbreak.guide/). Your car uses the **original / legacy updater** → the correct jailbreak is **ERIS**. SINON is for other (UNECE) head units.
3. **Do not update the official software** during or after installation until you have read the ERIS warnings. An official OTA can remove root, and reinstalling may become impossible.
4. You need: a parking spot, a running car with stable power, a computer with a ZIP extractor, and **two clean USB drives** (FAT32 or exFAT). One for ERIS and one for NDG. You can reuse the first drive after ERIS is installed, but separate drives are safer for a beginner.
5. Use the car's **data-capable USB port**, not a charge-only port.

---

## Step 1 — install ERIS

ERIS is a small, official jailbreak: it can run a `payload.sh` script from USB as root. **On its own it adds no car features.** NDG is a separate add-on.

### Download

- Release page: [ERIS v1.0.0](https://gitlab.com/lu.cy/eris/-/releases/v1.0.0)
- You need **only the `VarUpgrade` file** from the release. The pre-built file is already encrypted — **you do not need the TE2 key** and you do not need to build anything yourself.
- Official checksum: `VarUpgrade` SHA-256 = `f57b61d5955966dda9908176147e0ede93b9df67bb819aa2015b2f118376cf1a`.

### Prepare the first USB drive

1. Take an empty USB drive and format it as FAT32 or exFAT.
2. Copy **only the `VarUpgrade` file** to the root of the USB drive. Keep its name exactly as it is; do not zip it and do not put it in a subfolder.

### Install it in the car

1. Park somewhere safe and start the car.
2. Insert the drive into the data port. After a moment the **`Install ERIS?`** prompt should appear.
3. Select **Yes** and leave the drive connected until the system reboots.
4. After the reboot, open **Settings → General → Version Info**. An **ERIS** row should appear at the bottom — that means success.

If no prompt appeared: check that `VarUpgrade` is in the root of the right drive and that it is in the data port; wait 5–10 seconds; you can remove and reinsert the drive. Full official instructions: [ERIS Installation](https://gitlab.com/lu.cy/eris/-/wikis/Installation); troubleshooting: [Troubleshooting](https://gitlab.com/lu.cy/eris/-/wikis/Troubleshooting). **Do not continue unless you can see the ERIS row.**

ERIS stays installed in the system. For NDG you do not need to install `VarUpgrade` again or run the uninstaller.

---

## Step 2 — download and extract NDG to the second USB drive

1. Take a second clean FAT32/exFAT drive (or wipe the first one only after ERIS is installed and confirmed).
2. Download **[NDG-260820-daily-v15.zip](https://github.com/marcelkantor/ndg/releases/latest/download/NDG-260820-daily-v15.zip)** from this fork's **Releases** section.
3. Verify the ZIP SHA-256 (Windows PowerShell: `Get-FileHash .\NDG-260820-daily-v15.zip`):
   `58f1c18c5398cfaa705257eadf021c877bcf5653a17f92af5cf4b3cb41967adf`
4. **Extract the entire ZIP directly into the root of the USB drive.** At the end, the USB root must contain, among others, `payload.sh`, `ndg_runner.sh`, the `bin/` and `modules/` folders and `ZACZNIJ-TUTAJ-NDG-IONIQ5.txt`. **Do not leave everything inside a subfolder** such as `NDG-260820-daily-v15\...`.

Do not use the generic upstream NDG release as a substitute: upstream does not yet have the complete 260820 port. This release in this fork contains the necessary ports and is the one that was tested on the car.

---

## Step 3 — first launch

1. With the car parked, switch it to **READY**. Insert the NDG USB drive into the data port. ERIS will run `payload.sh` itself at boot or when the drive is inserted.
2. Wait a few dozen seconds. When you open **Settings**, a **NDG** tile should appear in the top-right corner. Open it.
3. Phone: leave **Bluetooth and Wi-Fi** enabled; it must already be paired with the car over Bluetooth. Enable wireless Android Auto on the phone. NDG will bring up its hotspot and connect the phone itself — **do not plug in a cable and do not type a Wi-Fi password manually**. The first connection can take a minute or several.
4. In the car's EV settings enable **Battery conditioning mode**. Without it the car will not start heating from navigation. In NDG this feature is already enabled.
5. Start by checking things while parked: wireless AA, the EV screen in Maps, HUD arrows on a short route. Afterwards switch the car off, wait for the screen to turn off completely and only then remove the USB drive.

### Quick test

| Feature | How to check | Expected result |
|---|---|---|
| Wireless AA | Phone with BT + Wi-Fi, no cable | Android Auto connects by itself; `logs/<time>/aa_session.log` contains `wl=connected` |
| EV model in Maps | Open Maps through AA | Car/EV with a battery level; profile `IONIQ 5 Long Range (77.4 kWh)` |
| HUD arrows | Set a route with a turn in Maps | Arrows and distances on the head-up display |
| Preconditioning from Maps | Route to a **real charging station** (not an ordinary destination) | Heater starts after roughly a minute and stops after cancelling the route |
| N Sound (optional) | NDG → N Sound → **Start**, preferably with AA/Bluetooth music playing | Synthesized sound together with the music; FM radio remains audible, but without the synth |

---

## Daily use and how to stop it

- **Starting:** car in READY + NDG drive in the data port. NDG usually needs a few dozen seconds. Wireless AA connects by itself.
- **Stopping:** switch the car off, wait until the screen turns off, then remove the drive. After restarting without the drive the car is stock again — NDG only runs from RAM. **ERIS stays installed** (that is its normal operation).
- **N Sound:** in v15 it is off by default. Go to NDG → N Sound → Start/Stop when you want it. You can change volume 80 and the I5 turbo profile on that page. It works with AA/Bluetooth/USB music. It will not play with FM radio (the tuner uses a separate audio path), but the radio itself works normally.
- **Preconditioning:** enabled automatically for charging-station routes. The battery heater is a real energy consumer — test consciously while parked and supervised. The manual timer is on the Preconditioning page. To disable the automatic trigger: NDG Settings → `AA_PRECOND=0`.
- **Settings:** live on the drive in `ndg-settings.conf`. You can change them from the NDG Settings screen; do not edit the file by hand unless you know what you are doing.

---

## If something does not work

- **No NDG tile:** check that ERIS appears in Version Info, that `payload.sh` and the folders are in the USB root and that the drive is FAT32/exFAT. Inspect `ERIS.log` and `logs/<time>/session.log` on the drive. Reinsert the drive or reboot the car.
- **Wireless AA does not connect:** make sure the phone is paired with the car over BT and has Wi-Fi and wireless Android Auto enabled. On the phone, forget the saved hotspot network and do not type the password manually. The first boot with `AA_FAST_START=0` can be slow. In NDG Settings check `AA_WIRELESS_AUTO=1`.
- **No HUD arrows:** check `AA_CLUSTER_TBT=1` and `TRY_3D_CAN=1` in NDG and that navigation is active in Maps. Leave `AA_NAVI_MUTE=0` — it is not yet ported for this AppNavi build.
- **No preconditioning from Maps:** check that the destination is a real charger and **Battery conditioning mode = ON** in the car. NDG must have `AA_PRECOND=1`. The manual timer helps distinguish a car problem from a route problem.
- **No N Sound audio:** NDG → N Sound → Start or Test tone. To hear it together with music, start AA Music or Bluetooth playback. FM radio is not a media source through which the head unit renders our synth.
- **Do not remove the drive while it is being written.** If the drive reports FAT32 errors after an unexpected removal, back up its logs to the computer and repair the filesystem (for example `chkdsk D: /f` on Windows). Do not format it before copying the logs.

**Do not publish complete logs without reviewing them.** They may contain phone names, addresses, navigation destinations/road names or ephemeral hotspot credentials. `LOG_RAW=0` limits sensitive data but does not replace a review.

---

## Scope, limits and technical version

Validated on the car on 22–23 December 2026:

- EV model and 77.4 kWh profile — a 2466-byte frame, live CAN SoC and charging curve; **range/charging-time accuracy has not yet been calibrated** on real trips;
- wireless AA — logged SPP → hotspot → TCP `:5288` and a `wireless/connected` session;
- HUD — hundreds of accepted frames translated to the 3D-High format;
- N Sound — works with AA/Bluetooth music, not with FM radio; v13 selected `NSOUND_MIX=0` (media mixer);
- preconditioning — confirmed by **raw CAN feedback**: mode 2 and heater power 4.0–4.8 kW. After the manual DC timer start, the heater came on about 66 s later; the automatic Maps route to a 350 kW charger produced 4.1–4.7 kW and switched off about 0.4 s after the route was cancelled;
- `AA_NAVI_MUTE` — not supported for this AppNavi (`build-id 0c093096…`), stays 0;
- CarPlay requires an iPhone and was not tested; the power widget does not support the ECO 3.0 GUI.

**Source code and full technical documentation:** branch [`feat/ioniq5-eu-260820-ev`](https://github.com/marcelkantor/ndg/tree/feat/ioniq5-eu-260820-ev). Start with the [technical README](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/README.md), [feature matrix](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/FEATURE-MATRIX.md) and [v13 validation report](https://github.com/marcelkantor/ndg/blob/feat/ioniq5-eu-260820-ev/research/ioniq5-eu-260820/VALIDATION-V13-20261223.md). Historical test packages (v5–v13) are not needed for daily use.

**Credits:** [cohaolain/ndg](https://github.com/cohaolain/ndg), [h7io](https://github.com/h7io/ndg) (PR #13 — native AA/vbtd), [ERIS](https://gitlab.com/lu.cy/eris), [Open-HMG/projection-ev-routing](https://github.com/Open-HMG/projection-ev-routing) (IONIQ 5 profile data). The complete original NDG documentation is preserved in [README-UPSTREAM.md](README-UPSTREAM.md).
