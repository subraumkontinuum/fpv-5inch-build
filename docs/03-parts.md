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

## Second quad: Axisflying Manta5 SE V2 DC

Ready-built (BNF) 5" with GPS, bought as the second quad. It shares the radio, the switch layout and the taming stages with the Velox ([radio profiles](13-radio-profiles.md)). Data from the Rotorama manual ([English PDF](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf), the German edition has the same table) and [product page](https://www.rotorama.de/product/axisflying-manta5-se-elrs-s-gps) (≈ 264 €, December 2026).

| | Manta5 SE V2 DC | Velox 5in (this build) |
|---|---|---|
| Frame | deadcat (DC), 226 mm, 6 mm carbon arms | Manta 5 SE V2 X |
| Motors | Axisflying AE2505, **1750 KV** | T-Motor F60 Pro IV 2207.5, 1950 KV |
| ESC | Argus ECO 60 A, 32-bit | Velox V70A |
| Flight controller | Argus ECO F722 | Velox F7 SE |
| Gyro / baro | ICM-42688-P / DPS310 | ICM-42688-P / DPS310 |
| Blackbox | 16 MB | 128 MB |
| VTX | Axisflying Smurfs V2, 25–1600 mW | TBS Unify Pro32 DP |
| VTX antenna | Prism V2 (an RHCP antenna is included) | TBS Airscrew RHCP |
| Camera | analog, 1200 TVL | HGLRC L2 |
| Receiver | ExpressLRS 2.4 GHz | RadioMaster RP3 |
| GPS | yes, under the GoPro mount | HGLRC M100-5883 with compass |
| Props | HQProp R29 (5.1 × 2.9 × 3) | Gemfan Hurricane 51466 |
| Weight without battery | **448 g** (a review unit weighed 471 g) | ≈ 446 g |
| Battery | 6S, 1050–1550 mAh recommended (XT60) | 6S 1300 mAh |
| Flight time (manufacturer) | 5–10 min | ≈ 9 min hover / 4 min freestyle (calculated) |

Full setup step by step: [Second quad (Manta5 DC)](17-second-quad-manta.md).

**Before the first flight with the Manta:**

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket, check modes and failsafe, set the throttle limit OFF and its own `thr_mid` from the first blackbox log ([radio setup, step 8](06-radio.md#step-8-manta-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its stages start at 55 % throttle.

## Weight

| | Weight |
|---|---|
| **Measured, with battery** | **676 g** |
| Measured minus battery (230 g) | ≈ 446 g |
| Expected from the parts | ≈ 650 g |

Above 250 g, so it needs LBA registration and may only fly in subcategory A3.

### 1. Parts (manufacturer weights)

| Part | Model | Qty | Weight | Share | Source |
|---|---|---|---|---|---|
| Battery | CNHL Black 1300 mAh 6S | 1 | 230 g | 34 % | [CNHL / FPV24](https://fpv24.com/en/cnhl/cnhl-lipo-akku-1300mah-222v-100c-6s-xt60-plug) |
| Frame | Manta 5 SE V2 X, incl. printed parts | 1 | 155 g | 23 % | [GetFPV](https://www.getfpv.com/discontinued/axisflying-manta-5-se-v2-frame-kit-squashed-x.html) |
| Motors | T-Motor F60 Pro IV 1950 KV, incl. wires | 4 × 33.3 g | 133 g | 20 % | [GetFPV](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) |
| Props | Gemfan Hurricane 51466 | 4 × 4.1 g | 17 g | 2 % | [GetFPV](https://www.getfpv.com/gemfan-hurricane-51466-propeller-set-of-4.html) |
| ESC | T-Motor Velox V70A 4in1 | 1 | 12 g | 2 % | [Pyrodrone](https://pyrodrone.com/collections/new-products/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) |
| VTX antenna | TBS Airscrew RHCP MMCX | 1 | 10 g | 1 % | [GetFPV](https://www.getfpv.com/fpv/antennas/tbs-airscrew-5-8ghz-mmcx-antenna-rhcp.html) |
| VTX | TBS Unify Pro32 DP | 1 | 9 g | 1 % | [TBS](https://team-blacksheep.com/products/prod:pro32_dp) |
| Flight controller | T-Motor Velox F7 SE | 1 | 8 g | 1 % | [Unmanned Tech](https://www.unmannedtechshop.co.uk/products/velox-f7-se-v70a-se-stack?fpv=18754) |
| GPS + compass | HGLRC M100-5883 | 1 | 8 g | 1 % | [RaceDayQuads](https://www.racedayquads.com/products/hglrc-m100-5883-gps-module-10th-gen?aff=4) |
| Camera | HGLRC L2 | 1 | 7 g | 1 % | [Rotorama](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) |
| Receiver | RadioMaster RP3, incl. antennas | 1 | 5 g | 1 % | [RaceDayQuads](https://racedayquads.com/collections/all/products/radiomaster-rp3-2-4ghz-elrs-diversity-receiver) |
| **Sum** | | | **≈ 593 g** | | |

### 2. Small parts (estimated)

| Item | Weight |
|---|---|
| XT60 with 12 AWG battery lead | ≈ 15 g |
| Motor and signal wires, solder | ≈ 12 g |
| Screws, M5 prop nuts | ≈ 10 g |
| Battery strap and anti-slip pad | ≈ 8 g |
| Zip ties, heat shrink, tape | ≈ 5 g |
| Low-ESR capacitor | ≈ 4 g |
| VTX heat sink | ≈ 4 g |
| **Sum** | **≈ 58 g** |

### 3. Balance

| | Weight |
|---|---|
| Parts | ≈ 593 g |
| + small parts | ≈ 58 g |
| = expected | ≈ 650 g |
| **Measured** | **676 g** |
| Difference (manufacturer tolerances, e.g. batteries often 5–10 g heavier) | ≈ 25 g |

### What the numbers show

- **The battery is a third of the quad.** It is the biggest lever on agility and flight time.
- **Frame and motors** are another 43 %. All electronics together (FC, ESC, VTX, receiver, GPS, camera) weigh only ≈ 48 g.
- **Easy savings:** shorter wires, no heat sink on the DP VTX (TBS says it needs none). A few grams each.
- **Second quad:** the Manta5 SE V2 DC weighs 448 g without battery (manufacturer), ≈ 678 g with the same pack: practically the same as the Velox ([comparison](#second-quad-axisflying-manta5-se-v2-dc)).

---

<sub>← [Regulations (Germany/EU)](02-regulations.md) · [Overview](../README.md#how-this-repo-is-organised) · [Wiring](04-wiring.md) →</sub>
