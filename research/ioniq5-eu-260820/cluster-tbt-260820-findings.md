# Cluster / HUD turn-by-turn shim on 260820 — static findings

Date: 2026-12-22. Inputs: the owner's dumped `libreceiver-lib.so`
(`70e12aed…`) and `liblinux-head-unit.so` (`8ede4130…`) from IONIQ 5 EU
`NE_E.EUR.S5W_L.001.001.260820`.

`tooling/modules/aa-cluster-tbt/aa_nav_shim.c` and the release `aa_nav.so` /
`CANService` are built for the 260128/260319 layouts. Before allowing the
existing shim to validate itself on the car, the documented RVAs, byte guards
and GOT/vtable slots were checked offline against the 260820 files.

## libreceiver-lib.so: all identical

| Symbol / guard | Expected (260128) | Found in 260820 |
|---|---:|---:|
| `NavigationStatusEndpoint::routeMessage` | `0xe5510` | `0xe5510` |
| `NavigationStatusEndpoint::addDiscoveryInfo` | `0xe5180` | `0xe5180` |
| `NavigationStatusEndpoint::start` | `0xe5780` | `0xe5780` |
| `ProtocolEndpointBase::onChannelOpened` | `0xd9760` | `0xd9760` |
| `ProtocolEndpointBase::onChannelClosed` | `0xd97e0` | `0xd97e0` |
| `_ZTV24NavigationStatusEndpoint` | `0x40aa70` | `0x40aa70` |
| `Controller::sendVersionRequest` | `0xf2e30` | `0xf2e30` |
| `Controller::handleVersionResponse` | `0xf2fc0` | `0xf2fc0` |

- The `.rela.plt` slot at `0x419958` is the `JUMP_SLOT` for
  `handleVersionResponse`.
- The first bytes at the 260128 addresses for `P_HVR`, `P_SENDVER`, `P_ROUTE`,
  `P_START`, `P_OPENED`, `P_CLOSED`, `P_D1`, `P_D0` and `P_ROUTE_IO` match
  the 260820 binary byte for byte.

## liblinux-head-unit.so: all identical

| Symbol / guard | Expected (260128) | Found in 260820 |
|---|---:|---:|
| `CAndroidAutoMain::initOptionalServices` | `0x4b1b0` | `0x4b1b0` |
| `CAndroidAutoMain::setInstance<INavigationStatusServiceCB>` | `0x46770` | `0x46770` |
| `LinuxNavigationStatusEndpoint::init` | `0x59710` | `0x59710` |
| `_ZTV16CAndroidAutoMain` | `0x29cb70` | `0x29cb70` |

- The `.rela.plt` `initOptionalServices` `JUMP_SLOT` is at `0x29eb38`.
- The five context checks in `LCTX` match byte for byte at `0x4b1f4`,
  `0x4b97c`, `0x4b9fe`, `0x46790`, `0x509f3`.

## Change and status

`tooling/modules/aa-cluster-tbt/arm.sh` now accepts the two 260820 hashes in
`EXP_RCV` / `EXP_LHU`. The existing `aa_nav.so`, `CANService` and the inert
runtime guard logic need no rebuild. If any runtime check differed, the shim
would still refuse to arm.

Status: **static check and on-car v6 validation passed**. The owner saw turn
arrows on the head-up display; the logs show 7/7 hooks armed, the navigation
channel opened, 147 rich active-guidance states received and 283 translated
frames sent. See
[`VALIDATION-CLUSTER-HUD-2026-12-22.md`](VALIDATION-CLUSTER-HUD-2026-12-22.md).
Preconditioning uses the same receiver/follower plus separate CAN logic and
is not enabled in v6.
