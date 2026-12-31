# AI drones compared

Who else lets an AI fly an FPV drone, and how far is their technology? Seventeen projects, nine questions, points for each answer. The points are **our own judgement** from what the projects write about themselves, not a measurement and not a race.

![Ranking of seventeen projects by technology: for each a row of filled, half and empty circles and a bar with its points](images/projects-ranking.png)

**What it shows (2026-12-31, evening):**

- **The top is no longer only universities.** Sulimo came fifth in the AI Grand Prix, and its whole code is public.
- **Flying for real makes the difference.** The first seven have all done it. This project has the parts (networks, gate memory, a simulator measured on the real quads), but its AI has not flown a real quad yet: 13th place with 11 points.
- **The same quad as here hovers by itself already:** vision-autopilot held a Meteor75 Pro II for more than two minutes on 2026-12-30.
- **One recipe has won through:** a small network finds the *corners* of the gates, a filter works out the place from them and from the sticks already sent, a second small network flies. tAInyPilot, IO-dronez, autonomous-drone and autonomous-fpv-drone-racing all do it like that. Here the first and the last part exist, the filter in the middle still gets its speed from the simulator.

Compared with the list of the morning: seven projects more, and new points for tAInyPilot and vision-autopilot. This project fell from 8th to 13th without having become worse; the others are quick.

## The questions

"Flies for real" counts double, because everything else only shows its worth there. Yes = 2 points, partly = 1, no = 0. Where a project does not say, it gets 0 and a question mark, and the pale part of the bar shows what it could be.

| Question | Meaning |
|---|---|
| flies for real (×2) | the AI has flown a real drone by itself |
| camera only | nothing but the picture and what the drone measures itself; markers on the wall, a position from outside or from the game cost a point. A plan of the gates is allowed |
| learned to fly | a network gives the stick or motor commands and learned that in a simulator |
| learned to see | a network finds the gates or the place; half for colour, optical flow or comparing pictures |
| knows where it is | keeps an estimate of its own movement and place, also with nothing in the picture |
| races gates | full: real gates at racing speed; half: gates in a simulator; empty: hovering |
| measured simulator | full: fitted to measurements of the real drone; half: a simulator with assumed values |
| on board | everything is computed on the drone; half: part of it |
| open | full: the code is public; half: the paper is public, or the code has no licence |

## The points

The last column holds the answers in the order of the questions above: ● yes, ◐ partly, ○ no, ? not said.

<!-- table: site-tools/diagrams/projects.py -->
| | Project | Points | | The nine answers |
|---|---|---|---|---|
| 1 | [Swift](https://pmc.ncbi.nlm.nih.gov/articles/PMC10468397/) | 19 | beat three human champions in 2022 | `●●●●●●●●◐` |
| 2 | [MonoRace](https://arxiv.org/abs/2601.15222) | 18 | won A2RL 2025, up to 100 km/h, one camera | `●●●●●●◐●◐` |
| 3 | [Sulimo](https://github.com/AIofSauron/sulimo) | 18 | 5th in the AI Grand Prix, 23.92 s; the whole code is public (not for commercial use) | `●●○●●●●●●` |
| 4 | [tAInyPilot](https://www.youtube.com/@saqoosha) | 15 | ten laps of four gates, power loops; technology as two followers describe it | `●●●●●●◐○○` |
| 5 | [AilotFPV](https://www.ailotfpv.com/) | 14 to 16 | a computer beside the course flies the drone | `●●●◐?●●◐○` |
| 6 | [groundbrain](https://github.com/starman-tech/groundbrain) | 13 | 69 take-offs, 30 holds of 20 s and more, 17 landings by itself | `●●○◐●○●○●` |
| 7 | [EE>>>SWE](https://www.dronecamps.com/news/ai-grand-prix-ohio-autonomous-racing) | 12 to 18 | won the AI Grand Prix on 2026-12-11: 20 gates in 14.62 s | `●●●??●?●○` |
| 8 | [autonomous-fpv-drone-racing](https://github.com/raghav-rathi/autonomous-fpv-drone-racing) | 12 | 1.4 % failed races in 14,336 flights | `○●●●●◐◐○●` |
| 9 | [autonomous-drone](https://github.com/benjaminrisbey/autonomous-drone) | 12 | RaceGOW tracks by camera, ten clean laps in 97 of 100 simulated tries | `○●●●●◐◐○●` |
| 10 | [IO-dronez](https://github.com/harveymoon/IO-dronez) | 12 | gate corners, filter and network after the example of tAInyPilot | `○●●●●◐◐○●` |
| 11 | [air75_raptor](https://github.com/Bhakti-A/air75_raptor) | 11 | network inside Betaflight, markers on the wall | `●◐●○◐○◐◐◐` |
| 12 | [vision-autopilot](https://github.com/premshyam/vision-autopilot) | 11 | since 2026-12-30 with throttle: holds of 138 and 115 s | `●●○◐◐○◐○●` |
| 13 | **this project** | 11 | flies in simulators; speed and position still come from their telemetry | `○◐●●◐◐●○●` |
| 14 | [haltere](https://github.com/skulitom/haltere) | 10 | a network wired like a fruit fly's brain, finishes one of three races | `○◐●●◐◐◐○●` |
| 15 | [Deep Whoop Racing](https://github.com/AAPPHH/tinywhoop_bc_racing) | 9 to 11 | gate masks like here, 2 billion steps of training | `○●●◐?◐◐○●` |
| 16 | [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot) | 9 | beats every bot in Liftoff on two tracks; knows the track from its file | `○◐●●◐◐◐○◐` |
| 17 | [Subtick Labs](https://subticklabs.tech/) | 8 to 16 | AI Grand Prix finalist by its own words; little about the technology | `●??◐?◐?●○` |
<!-- end of table -->

**How sure is this?** Read on 2026-12-31. Of eight projects the code itself was read (Sulimo, groundbrain, vision-autopilot, air75_raptor, autonomous-drone, autonomous-fpv-drone-racing, haltere, EasyPilot), of the others their pages, of IO-dronez and Deep Whoop Racing copies from 16 December and 22 October. tAInyPilot has no page about its technology: its row follows the two projects that copy its way of working. Subtick Labs says it was in the final of the AI Grand Prix; the [published list](https://www.aiposthub.com/en/ai-grand-prix-autonomous-drone-race-results-are-out-u-s-team-wins-the-championship-taiwanese-competitor-marc-chen-places-8th-en-79c991/) has no team of that name. Know better? [Tell us](https://github.com/subraumkontinuum/fpv-5inch-build/issues), the numbers stand in [`data/projects.yml`](../data/projects.yml), one line per project.

## What each one does best

| Project | Worth copying |
|---|---|
| **Swift** | a little flight data from the real drone makes the simulator real enough for a network to beat champions |
| **MonoRace** | one camera is enough when the network that finds the gates and a model of the drone work together; the small flying network runs on the flight controller itself |
| **Sulimo** | the same program flies in the simulator and on the drone; every start is a dry run without props unless somebody types otherwise |
| **tAInyPilot** | one analog camera and a computer beside the course are enough to race a whoop through real gates |
| **AilotFPV** | measures its drones first (thrust at speed, motors, battery sag), then trains |
| **groundbrain** | a stock whoop, nothing added, a normal PC: remembers the picture of the floor and plays back the commands that are still on their way |
| **autonomous-fpv-drone-racing** | most crashes came from flying at the wrong gate; a filter that knows which one is next took them from 10.7 % to 1.4 % |
| **autonomous-drone** | the filter learns in flight how strong its drone is and how late the sticks arrive; the network looks further ahead than the next gate |
| **air75_raptor** | the network runs inside Betaflight on a whoop's own flight controller |
| **vision-autopilot** | the same quad as here; counts a hold only when the motors turn as fast as in a real hover, otherwise the quad was standing on the floor |
| **EasyPilot** | in the browser an AI learns from five laps of your own within seconds, and you can race your friends' AIs |

What this project took over from them stands in [similar projects](34-ai-pilot.md#similar-projects); no code was copied.

## Not only the AI

The ranking asks for one thing: how good is the AI that flies? Most of this repo is something else, and there it is broader than the others in this list:

| | Here | Who else has something like it |
|---|---|---|
| Building and setting up the quads | [step by step](../README.md#use-this-for-your-own-quad), three quads and the radio | air75_raptor and Sulimo for their own drone |
| Simulator to fly yourself in the browser | [with your own radio, against the AI](30-ground-station.md#built-in-simulator) | EasyPilot, with a public leaderboard |
| Ground station | [in the browser, nothing to install](30-ground-station.md) | groundbrain and autonomous-drone, from their own PC |
| Blackbox | [findings in plain words, all flights in one list](30-ground-station.md#all-flights-in-one-list) | autonomous-drone plays them back; [Setpoint](https://github.com/ayougo-bit/setpoint) and [LazyTune](https://github.com/availmedia/LazyTune) give tuning advice |
| Cars and people | [found, followed, counted](40-object-detection.md), live and in videos | groundbrain finds a person, on recordings so far |
| Orders from an LLM | [over MCP](34-ai-pilot.md#stage-6-an-llm-on-top) | vision-autopilot, for its tools |

We picked these rows ourselves, so of course they suit us. That is why there are no points for them.

## The next points for this project

| Step | Points | Where it stands |
|---|---|---|
| Hold position on the real Meteor75, then a gate | up to 4 | works in the simulator with the real picture delay, [test plan](34-ai-pilot.md#hold-position-on-the-whoop) and safety rules are ready, first test without props. 15 points would be level with tAInyPilot |
| Position without the simulator's telemetry | 1 to 2 | the way is known now: gate corners, their real size, and the sticks already sent ([plan](26-roadmap.md#2-ai-on-the-meteor75)) |
| Computing on board | 1 to 2 | not planned for the whoop (35 g); possible on the Argus |

---

<sub>← [Test results: what is measured, with pictures](37-test-results.md) · [Overview](../README.md#how-this-repo-is-organised) · [Tools and materials](01-tools-and-materials.md) →</sub>
