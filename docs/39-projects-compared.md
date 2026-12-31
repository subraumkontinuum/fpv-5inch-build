# AI drones compared

Who else lets an AI fly an FPV drone, and how far is their technology? Ten projects, nine questions, points for each answer. The points are **our own judgement** from what the projects write about themselves, not a measurement and not a race.

![Ranking of ten projects by technology: for each a row of filled, half and empty circles and a bar with its points](images/projects-ranking.png)

**What it shows:** the two university teams are a class of their own: camera, computer and network fly on the drone, and both have beaten human champions. Among the small projects those are ahead that have already **flown for real**. This project has the parts (networks, gate memory, a simulator measured on the real quads), but its AI has not flown a real quad yet. That step alone is worth four points and would lift it to about third place. After that come a position without the simulator's help and computing on board.

## The questions

"Flies for real" counts double, because everything else only shows its worth there. Yes = 2 points, partly = 1, no = 0. Where a project does not say, it gets 0 and a question mark, and the pale part of the bar shows what it could be.

| Question | Meaning |
|---|---|
| flies for real (×2) | the AI has flown a real drone by itself |
| camera only | nothing but the picture and what the drone measures itself; markers on the wall or a position from outside cost a point |
| learned to fly | a network gives the stick or motor commands and learned that in a simulator |
| learned to see | a network finds the gates or the place; half for colour, optical flow or comparing pictures |
| knows where it is | keeps an estimate of its own movement and place, also with nothing in the picture |
| races gates | full: real gates at racing speed; half: gates in a simulator; empty: hovering |
| measured simulator | full: fitted to measurements of the real drone; half: a simulator with assumed values |
| on board | everything is computed on the drone; half: part of it |
| open | full: the code is public; half: the paper is public, or the code has no licence |

## The points

● yes, ◐ partly, ○ no, ? not said

<!-- table: site-tools/diagrams/projects.py -->
| | Project | flies for real | camera only | learned to fly | learned to see | knows where it is | races gates | measured simulator | on board | open | points | |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|---|
| 1 | [Swift](https://pmc.ncbi.nlm.nih.gov/articles/PMC10468397/) | ● | ● | ● | ● | ● | ● | ● | ● | ◐ | 19 | beat three human champions in 2022 |
| 2 | [MonoRace](https://arxiv.org/abs/2601.15222) | ● | ● | ● | ● | ● | ● | ◐ | ● | ◐ | 18 | won A2RL 2025, up to 100 km/h, one camera |
| 3 | [AilotFPV](https://www.ailotfpv.com/) | ● | ● | ● | ◐ | ? | ● | ● | ◐ | ○ | 14 to 16 | a computer beside the course flies the drone |
| 4 | [groundbrain](https://github.com/starman-tech/groundbrain) | ● | ● | ○ | ◐ | ● | ○ | ● | ○ | ● | 13 | 67 recorded flights: take-off, hold, landing |
| 5 | [autonomous-fpv-drone-racing](https://github.com/raghav-rathi/autonomous-fpv-drone-racing) | ○ | ● | ● | ● | ● | ◐ | ◐ | ○ | ● | 12 | 1.4 % failed races in 14,336 flights |
| 6 | [tAInyPilot](https://www.youtube.com/@saqoosha) | ● | ● | ● | ? | ? | ● | ◐ | ? | ○ | 11 to 17 | an AI whoop that races its owner; known from his videos |
| 7 | [air75_raptor](https://github.com/Bhakti-A/air75_raptor) | ● | ◐ | ● | ○ | ◐ | ○ | ◐ | ◐ | ◐ | 11 | network inside Betaflight, markers on the wall |
| 8 | **this project** | ○ | ◐ | ● | ● | ◐ | ◐ | ● | ○ | ● | 11 | flies in simulators; speed and position still come from their telemetry |
| 9 | [vision-autopilot](https://github.com/premshyam/vision-autopilot) | ◐ | ● | ○ | ◐ | ◐ | ○ | ◐ | ○ | ● | 9 | holds of 30 s, throttle and yaw by hand |
| 10 | [Subtick Labs](https://subticklabs.tech/) | ● | ? | ? | ◐ | ? | ◐ | ? | ● | ○ | 8 to 16 | a company, little about the technology |
<!-- end of table -->

Read on 2026-12-31 from the linked pages (some of them as stored copies a few weeks old). Not in the ranking, because their pages could not be read again that day: [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot) and [haltere](https://github.com/skulitom/haltere); both fly in Liftoff. tAInyPilot has no page about its technology, so its row rests on the videos and has the most question marks. Know better? [Tell us](https://github.com/subraumkontinuum/fpv-5inch-build/issues), the numbers stand in [`data/projects.yml`](../data/projects.yml), one line per project.

## What each one does best

| Project | Worth copying |
|---|---|
| **Swift** | a little flight data from the real drone makes the simulator real enough for a network to beat champions |
| **MonoRace** | one camera is enough when the network that finds the gates and a model of the drone work together; the small flying network runs on the flight controller itself |
| **AilotFPV** | measures its drones first (thrust at speed, motors, battery sag), then trains |
| **groundbrain** | a stock whoop, nothing added, a normal PC: remembers the picture of the floor and plays back the commands that are still on their way |
| **autonomous-fpv-drone-racing** | most crashes came from flying at the wrong gate; a filter that knows which one is next took them from 10.7 % to 1.4 % |
| **tAInyPilot** | a very small input (64 × 48 gate mask) is enough to race a whoop through a cube |
| **air75_raptor** | the network runs inside Betaflight on a whoop's own flight controller |
| **vision-autopilot** | the same quad as here; the pilot keeps throttle and yaw while the software learns to hold |

What this project took over from them stands in [similar projects](34-ai-pilot.md#similar-projects); no code was copied.

## The next points for this project

| Step | Points | Where it stands |
|---|---|---|
| Hold position on the real Meteor75, then a gate | up to 4 | works in the simulator with the real picture delay, [test plan](34-ai-pilot.md) and safety rules are ready, first test without props |
| Position without the simulator's telemetry | 1 to 2 | the picture alone holds the place already; the [gate memory](34-ai-pilot.md#gate-memory) still gets its speed from the game |
| Computing on board | 1 to 2 | not planned for the whoop (35 g); possible on the Argus |

---

<sub>← [Test results: what is measured, with pictures](37-test-results.md) · [Overview](../README.md#how-this-repo-is-organised) · [Tools and materials](01-tools-and-materials.md) →</sub>
