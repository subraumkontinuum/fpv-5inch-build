# Glossary

Short explanations of the FPV terms used in these docs.

| Term | Meaning |
|---|---|
| **5"** | propeller size in inches; a "5-inch" quad uses 5" props on a frame of about 220–240 mm |
| **1S** | one cell (3.7 V nominal, 4.2 V full, 4.35 V for LiHV); tiny whoops like the Meteor75 |
| **6S** | a LiPo pack with 6 cells in series (22.2 V nominal, 25.2 V full) |
| **Acro** | flight mode without self-levelling: the sticks set rotation speed; the quad stays tilted when you let go |
| **Airmode** | keeps the PID controller active at zero throttle; needed for Acro flips, causes hopping on landing for beginners |
| **Angle mode** | self-levelling mode: the sticks set the tilt angle; let go and the quad levels out |
| **AUX channel** | extra radio channel (AUX1 = channel 5 …) used for switches like arm and modes |
| **Arm / disarm** | switch the motors live / off; disarm is the emergency stop |
| **Bidirectional DShot** | the ESC reports motor RPM back to the FC; enables the RPM filter |
| **Binding** | pairing a receiver with a radio |
| **Blackbox** | flight data log on the FC (gyro, sticks, motors, voltage, current) |
| **BNF** | Bind-N-Fly: a ready-built quad without radio, bound to your own radio |
| **BT2.0** | small 1S battery plug from BETAFPV (whoops); the E625 charger also takes PH2.0 |
| **CLI** | Betaflight's command line; `diff all` prints every changed setting as a backup |
| **CRSF** | the serial protocol between ELRS/Crossfire receivers and the FC |
| **DFU** | the STM32 bootloader mode used to flash firmware |
| **DShot** | digital protocol between FC and ESC (DShot300, DShot600) |
| **DVR** | video recorder in the goggles or ground receiver |
| **ELRS (ExpressLRS)** | open-source long-range radio link, here on 2.4 GHz |
| **EdgeTX** | open-source firmware of the RadioMaster radio |
| **ESC** | electronic speed controller; drives the motors ("4in1" = four in one board) |
| **Failsafe** | what the quad does when the radio link is lost (here: GPS Rescue) |
| **FC** | flight controller; the board running Betaflight |
| **GV / flight mode (EdgeTX)** | global variables and radio-side profiles; GV1/GV2 hold the taming dial's throttle scale and stick travel |
| **GPS Rescue** | Betaflight function that flies the quad back to the start point |
| **KV** | motor speed constant: RPM per volt without load; higher KV = more aggressive |
| **LBT / FCC** | regulatory variants of ELRS firmware (EU / US); radio and receiver must match |
| **LiHV** | high-voltage LiPo, charged to 4.35 V per cell instead of 4.20 V; charge only in LiHV mode (Meteor75 packs) |
| **LiPo** | lithium-polymer battery; never discharge below about 3.3 V per cell |
| **OSD** | on-screen display: voltage, satellites and warnings overlaid on the video |
| **PID** | the control loop that keeps the quad where the sticks say |
| **Position Hold / Altitude Hold** | Betaflight modes (2025.12+) that hold position and height with GPS and baro |
| **Props in / props out** | direction the front props turn; the Velox flies props out |
| **Rates** | how fast the quad rotates for a given stick deflection (centre rate, max rate) |
| **SmartAudio** | TBS protocol to set VTX channel and power from the FC |
| **Spotter** | a second person watching the quad; required when flying with goggles |
| **Tiny whoop** | small quad with props inside ducts, 65–75 mm class, flown on 1S; safe indoors (the Meteor75 Pro II) |
| **Turtle mode** | flips a crashed quad back over by spinning two motors backwards |
| **UART** | serial port on the FC (R/T pads), one device per UART |
| **UVC** | USB Video Class; the Skydroid receiver shows up as a normal webcam |
| **VTX** | video transmitter (5.8 GHz analog here, max 25 mW in Germany) |
| **`thr_mid` / `thr_expo`** | throttle curve centre and expo; centred on the hover point |

---

<sub>← [Manuals and datasheets](27-manuals.md) · [Overview](../README.md#how-this-repo-is-organised) · [Hangar: all aircraft and gear](29-hangar.md) →</sub>
