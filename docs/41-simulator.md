# Built-in simulator: fly yourself, or watch the AI

A small FPV simulator inside the [ground station page](30-ground-station.md), button **Play**. Nothing to install, also on the phone: **[play](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play)** · **[just watch](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)** · [cube](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin) · [RaceGOW track 2](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2)

![Built-in simulator, the trained network flies the race track](images/ground-station-game.png)

| Button | What it does |
|---|---|
| **Hand over to the AI** (key **B**, SB on the radio) | the AI takes off if needed and flies; once more and you fly. **Start** and **Stop** in the AI panel do the same without a radio |
| **Watch the AI** | takes off, flies the course, lands, starts again; **Land** ends it. On a phone **Play** does this at once |
| **Let the AI practise** | the AI gets faster by trying ([below](#the-ai-practises)) |

<img src="images/ground-station-game-mobile.png" alt="Built-in simulator on a phone: the AI flies, buttons below the picture" width="260">

## Flying yourself

| With | How |
|---|---|
| **Pocket** | USB, choose **USB Joystick (HID)**, move a stick so the browser sees it. Throttle all the way down, then up. Roll, pitch, throttle, yaw and SB are known; other radios: **Set up sticks** asks for one stick after the other and remembers it |
| **Gamepad** | the left stick commands climb, button A hands over |
| **Keyboard** | W S height, A D turn, arrows tilt, **R** restart, **F** full screen |

### Acro with the whoop

With the radio SB chooses the mode, as on the [real Meteor75](33-meteor75-pro-ii.md#angle-and-acro): **up = Angle, middle = Acro, down = the AI, in Angle.** In the **room** and outdoors with the craft *Meteor75*. Without a radio the field *flight mode* decides.

The room flies with the real quad's curves and the [Acro rates of its new settings](33-meteor75-pro-ii.md#acro-the-new-settings): what you learn here is what you get. [Ride along](34-ai-pilot.md#ride-along) works there in Acro too.

### Rules

The AI steers at most 30 % (60 % if you allow it below), and a stick you move is yours at once. **After a crash** you start behind the last gate you passed; the lap clock goes on. In Acro a stick is a turn rate and nothing levels by itself; with the keyboard the arrows turn slower there.

## Settings

| Setting | Choices |
|---|---|
| **AI pilot** | *rules, practised* finds the gate and flies at it; *trained network* learned flying from scratch and sees only a 64 × 48 picture of the gate colour ([how](43-ai-technology.md#the-networks)). It needs the internet once |
| **Course** | four in a row, slalom, up and down, oval, race track; **unknown course**: ten gates, thrown differently every time; **room** to fly through one frame while the AI [rides along](34-ai-pilot.md#ride-along), or to [hold the position](34-ai-pilot.md#hold-position), a whoop 2 m in front of a shelf with draught, trim error and a noisy picture 166 ms late; [cube](#the-cube); [RaceGOW tracks](#racegow-tracks) |
| **Craft**, **flight mode** | Velox or Meteor75, Angle or Acro. Thrust, motor lag and battery sag were [measured in their own flights](43-ai-technology.md#the-flight-model) |
| **Gates**, **light** | orange, pink, blue; day, evening, overcast |
| **AI delay** | 66 to 200 ms: the AI's sticks arrive later, as with a game in another window ([why](43-ai-technology.md#late-sticks)) |
| **Trouble** | wind (4 m/s with gusts), a picture that breaks off for 0.3 to 1 s, a noisy **analog picture**, or all of it |
| **AI is told** | *everything* (place, height, speed), or *like the whoop*: only sticks, volts, and its attitude once a second. Then it works out its own place from the gates ([how](43-ai-technology.md#own-place-from-the-picture)). *With FPV lens* its picture is bent as well, like the one of a real FPV camera. The displays keep showing the truth |
| **AI sticks** | *up to 30 %*, as on every real quad, or *up to 60 %*: the rules pilot leans twice as far and flies at up to 30 km/h, **17 s** for an unknown course. With 30 % it takes 34 s, or 25 s at the same speed setting. The oval, both practised: 17.1 instead of 26.3 s. With wind, late sticks and a broken picture it then touches more gates ([numbers](43-ai-technology.md#what-limits-it-now)). Only here: real quads and Liftoff stay at 30 %. The trained networks learned with 30 % and keep to it. Best times and practised values are kept apart |
| **Ghost** | flies the best clean run next to you, yours or the AI's |

**Faster:** *Fine tuning* → *speed* up to 30 km/h. With the gate memory the AI then needs 25 instead of 34 s for an unknown course and loses no more flights.

**Lap times** count per course and craft, for you and for the AI. **Three laps in a row** is the best sum of three clean laps, the way [RaceGOW](https://racegow.kwayzu.com/) scores. The **battery** empties while you fly and sags when you push; **Restart** puts in a fresh one.

The AI gets only the picture and the telemetry, never the gate positions; the [RaceGOW tracks](#racegow-tracks) are the exception. Its sticks stay in the page. There is no propwash, so this is for practice and for testing the AI, not for tuning the quad.

## The AI practises

![Practising: lap time over the tries](images/ground-station-practise.png)

Before each try the AI changes a few of its own values a little: speed, how hard it corrects, how early it turns to the next gate. It keeps them only when the lap was faster **and** clean, **twice in a row**; when a direction works again, the next step is bigger. Touching a gate, missing one or losing the way ends the try.

- **Curve:** best lap over all tries. Grey dots are slower tries, ticks at the bottom failed ones.
- **As fast as possible** runs faster than real time if the machine can. Untick it to watch.
- The values are kept in this browser, for each course, craft and flight mode, and the rules pilot uses them from then on. **Forget all of it** goes back to the start.
- They stay in this simulator: in Liftoff and on a real quad the AI flies with the normal values.

## The cube

![The network flies through the cube](images/ground-station-cube.png)

The tube cube of [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha) in its real size, in a room, for the Meteor75: 61 cm between the pipe centres, lower bars 57 cm above the floor. These two numbers are his; the thickness of pipes (22 mm) and joints (6 cm) is estimated.

| Course | Route |
|---|---|
| **Cube: spin** | in at the front, out at the right side, around the corner and in again, always turning right. AI: 1.61 to 1.67 s a lap |
| **Cube: weave** | in and out through all four sides, with a loop to the left between them. AI: 3.5 s |
| **Cube: clover** | straight through, a loop to the right, crosswise through, eight sides a lap. AI: 7.8 s |

- **Route** shows the line as light blue dots; the AI does not see them. Which sides he flies, and how fast, is not known yet, so the routes are our own.
- **To beat:** type in a lap time, the page shows how far you and the AI are from it. Times count in hundredths here.
- **The AI** has its own network and always flies Angle here. It gets full sticks instead of 30 %, because the turns need it; this exists only in this simulator. Your stick still takes over at once.
- Touching a pipe slowly bounces you off and the lap does not count; fast is a crash and you start again from the floor.

### Building the real cube

| Part | What |
|---|---|
| 12 pipes | light PVC or carbon tube, cut so that the pipe centres end up **61 cm** apart (61 cm minus what the joint adds, measure one joint first) |
| 8 joints | printed; Saqoosha offers his for free on the tAInyPilot Discord |
| Stand | lower bars **57 cm** above the floor: four legs, or hung from the ceiling |
| Colour | one strong colour that is nowhere else in the room, pink works well. The network here was trained on coloured pipes and joints, so tape or paint the pipes too |

Then in this order: fly the simulator level by hand, fly the real cube by hand, compare the lap times, tune the simulator until they match, train again, and only then let the AI steer. The way out of trouble stays the same: SB up or any stick.

## RaceGOW tracks

![The line pilot on track 2: pink pipes in a room, light blue dots show the way](images/ground-station-racegow.png)

[RaceGOW](https://racegow.kwayzu.com/) is whoop racing at home: everybody builds the same track from 3/4 inch pipe in the living room, the best three laps in a row count. Three tracks of season 6 stand in the simulator, in a room, for the Meteor75:

![The three tracks in 3D with the line through them, coloured by speed](images/racegow-tracks.png)

| Course | Layout by | Openings a lap | AI, openings of 76 cm | AI, 61 cm |
|---|---|---|---|---|
| **RaceGOW 6, track 1** | RaceGOW | 12 | 7.6 s | 6.8 s |
| **RaceGOW 6, track 2** | Sabj, sponsored by BetaFPV | 14 | 8.7 s | 7.7 s |
| **RaceGOW 6, track 7** | AyyyKayyy, sponsored by weBLEEDfpv | 22 | 20.0 s | 16.9 s |

Fly them: [track 1](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-1), [track 2](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2), [track 7](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-7) (add `&watch` to only watch).

- **The way:** the next opening has a light blue frame, the dots lead there (**route** switches them off). An opening counts only in order and from the right side. Some "openings" are places in the air, for example around a pole.
- **Opening:** size of one section, from pipe to pipe: 61 cm is the smallest RaceGOW allows, 76 cm is made of 28 inch pipes. Smaller is a shorter lap, but tighter.
- **The AI here is another one:** it does **not** look at the picture. It knows the track and its own place to the centimetre, which only a simulator can tell, and follows a line. The small picture in the AI panel shows this map from where the quad is. The line is worked out in the page: as few and as wide bends as possible, about 23 cm from the middle of the quad to every pipe. It is a ghost to race and the teacher for a network that flies by camera ([planned](26-roadmap.md)).
- **Tested:** nine times three minutes (three tracks, three sizes), 159 laps, no contact with a pipe.

**A track of your own, or the next one of the season:** **Open a track file** below the lap times takes the JSON export of the [RaceGOW track visualizer](https://racegow.geddyv.lt/) and of the editor [TinyLaps](https://tinylaps.kwayzu.com/). The page reads pipes, openings and flight path, works out the line, and the AI flies it. The file stays in this browser. The TinyLaps reader follows a description of the format; if a file does not open, please [send it](https://github.com/subraumkontinuum/fpv-5inch-build/issues).

*Layouts belong to their designers. Track 1 and 2 come from GeddyV's visualizer (found through [DanLeonti's VelociDrone version](https://github.com/DanLeonti/velocidrone-racegow6-track2)), track 7 from the copy in [WebFPVSimulator](https://github.com/Mathew-Harvey/WebFPVSimulator). Only positions were taken, no code.*

*Checked on every push ([`game_test.py`](../site-tools/game_test.py), [`tracks_test.py`](../site-tools/tracks_test.py)): a stand-in for the Pocket takes off, hands over and takes back; the AI and the networks fly every course without touching a gate.*

---

<sub>← [Ground station: live telemetry, video and log tools on the PC](30-ground-station.md) · [Overview](../README.md#how-this-repo-is-organised) · [Liftoff: telemetry, picture and the AI](42-liftoff.md) →</sub>
