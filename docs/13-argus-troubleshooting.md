# Argus 5in: troubleshooting and findings

Problems to expect with these parts, with the fix, plus what the review found. Real findings from the build go here as they happen, like on the [Velox](07-velox-troubleshooting.md).

## Problems and fixes

| Problem | Likely cause | Fix |
|---|---|---|
| Receiver does not bind to the Pocket | receiver on FCC firmware, Pocket on LBT | flash LBT on the RP3, same major version as the Pocket ([Betaflight, step 3](11-argus-betaflight.md#3-receiver-same-radio-as-the-velox)) |
| No receiver data in the Receiver tab | RP3 on the wrong UART or TX/RX not crossed | Serial Rx on UART2, RP3 TX → R2, RP3 RX → T2 ([wiring](10-argus-wiring.md)) |
| VTX tab: "Device ready: no" | Tramp wire on an RX pad, wrong UART or no VTX table | R wire to a UART **TX** pad, Ports tab: VTX (IRC Tramp), load the Smurfs V2 VTX table |
| No picture | camera or VTX not powered, video wires swapped | camera on 5V, VTX DC on 12V, camera → CAM pad, VTX V → VTX pad |
| No GPS fix | indoors, cold start | outside, wait up to a few minutes (the review needed about 2.5 min) |
| Magnetometer missing in `status` | GPS has no compass, or SDA/SCL swapped | SDA → SDA, SCL → SCL (not crossed); without compass, GPS Rescue still works |
| Motor spins the wrong way | ESC default direction | Motors tab with props off; props-out: set "motor direction is reversed" ([frame top view](10-argus-wiring.md#power)) |
| mAh in the OSD far too low | current scale not calibrated (target default 200) | calibrate like the Velox ([flight math](24-flight-math.md#7-current-sensor-calibration)) |

## Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine with the dial fully left; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.

---

<sub>← [Argus 5in: first flight and taming dial](12-argus-first-flight.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: lessons learned](14-argus-lessons-learned.md) →</sub>
