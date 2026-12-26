# Parts list

Most parts came from FPV24. The originally ordered Diatone Mamba M10 Pro GPS was replaced by the HGLRC M100-5883.

## Drone

| Part | Model | Qty | Function |
|---|---|---|---|
| Frame | AxisFlying Manta 5 SE V2 (X) | 1 | 5" frame |
| Flight controller | T-Motor Velox F7 SE | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, Bluetooth module |
| ESC | T-Motor Velox V70A 8S 4in1 | 1 | DShot600, bidirectional DShot |
| Motors | T-Motor F60 Pro IV 1950 KV | 4 | propulsion (14 poles) |
| Props | Gemfan Hurricane MCK 51466-3 | 4 + spares | 2× CW ("R"), 2× CCW |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT 3.3.1 |
| GPS + compass | HGLRC M100-5883 | 1 | M10 GPS, QMC5883 compass (I2C) |
| Video transmitter | TBS Unify Pro32 DP + heat sink | 1 | analog 5.8 GHz, use max. 25 mW |
| Antenna | TBS Airscrew RHCP, MMCX | 1 | VTX antenna |
| Camera | HGLRC L2 | 1 | analog FPV camera |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input |
| Battery | CNHL Black Series 1300 mAh 6S | 2 | XT60 |
| Battery strap | Ethix | 2 | battery mount |

## Ground station and accessories

| Part | Model | Function |
|---|---|---|
| Radio | RadioMaster Pocket ELRS (LBT) | control, EdgeTX |
| Radio cells | Panasonic NCR18650B | radio power |
| Video receiver | Skydroid 5.8G OTG (UVC) | video on phone, tablet or PC |
| Charger | ISDT 608PD | LiPo charging |
| Smoke stopper | Vifly ShortSafer | short-circuit protection on first power-up |
| Tool | 8 mm wrench | M5 prop lock nuts |

## Weight

**676 g with battery, 446 g without** (measured). Well above 250 g, so it needs LBA registration and may only fly in subcategory A3.

Manufacturer weights of every part, sorted by weight:

| Part | Model | Qty | Each (g) | Total (g) | Share | Source |
|---|---|---|---|---|---|---|
| Battery | CNHL Black 1300 mAh 6S | 1 | 230 | 230.0 | 34 % | [CNHL spec (fpv24)](https://fpv24.com/en/cnhl/cnhl-lipo-akku-1300mah-222v-100c-6s-xt60-plug) |
| Frame | Manta 5 SE V2 X, incl. printed parts | 1 | 155 | 155.0 | 23 % | [GetFPV](https://www.getfpv.com/discontinued/axisflying-manta-5-se-v2-frame-kit-squashed-x.html) |
| Motors | F60 Pro IV 1950 KV, incl. wires | 4 | 33.3 | 133.2 | 20 % | [GetFPV](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) |
| Props | Gemfan Hurricane 51466 | 4 | 4.13 | 16.5 | 2 % | [GetFPV](https://www.getfpv.com/gemfan-hurricane-51466-propeller-set-of-4.html) |
| ESC | Velox V70A 4in1 | 1 | 12.3 | 12.3 | 2 % | [Pyrodrone](https://pyrodrone.com/collections/new-products/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) |
| Antenna | TBS Airscrew RHCP MMCX | 1 | 10 | 10.0 | 1 % | [GetFPV](https://www.getfpv.com/fpv/antennas/tbs-airscrew-5-8ghz-mmcx-antenna-rhcp.html) |
| VTX | TBS Unify Pro32 DP | 1 | 8.7 | 8.7 | 1 % | [TBS](https://team-blacksheep.com/products/prod:pro32_dp) |
| Flight controller | Velox F7 SE | 1 | 8 | 8.0 | 1 % | [Unmanned Tech](https://www.unmannedtechshop.co.uk/products/velox-f7-se-v70a-se-stack?fpv=18754) |
| GPS + compass | HGLRC M100-5883 | 1 | 7.73 | 7.7 | 1 % | [RaceDayQuads](https://www.racedayquads.com/products/hglrc-m100-5883-gps-module-10th-gen?aff=4) |
| Camera | HGLRC L2 | 1 | 6.8 | 6.8 | 1 % | [Rotorama](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) |
| Receiver | RadioMaster RP3, incl. antennas | 1 | 4.6 | 4.6 | 1 % | [RaceDayQuads](https://racedayquads.com/collections/all/products/radiomaster-rp3-2-4ghz-elrs-diversity-receiver) |
| Rest | XT60 lead, capacitor, wires, solder, screws, prop nuts, straps, heat sink, zip ties | – | – | 83.1 | 12 % | difference to the scale |
| **Total** | **measured on a scale** | | | **676** | 100 % | |

What the numbers show:

- **The battery is a third of the quad** (34 %). The battery is the biggest lever on agility and flight time.
- **Frame and motors** together are another 43 %. The electronics (FC, ESC, VTX, receiver, GPS, camera) weigh only about 48 g in total.
- **About 83 g are wiring and small parts.** That is normal for a self-built quad: 12 AWG battery lead with XT60 (≈ 15 g), capacitor, solder, M3 screws, M5 nyloc prop nuts, battery strap and pad. Shorter wires save a few grams.
- The parts list for the DP VTX says "heat sink": TBS says the DP needs none, so leaving it off saves a few grams.

Second quad for comparison: the Manta5 SE V2 DC BNF (analog) is specified at about 450 g without battery, so about 680 g with the same pack, practically the same as the Velox.

---

<sub>[Overview](../README.md#how-this-repo-is-organised) · [Wiring](02-wiring.md) →</sub>
