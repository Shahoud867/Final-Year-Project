# Quality report: FYP-1 Final slides

Checked on 2 December 2026 and again, for the revised slides 4 to 12, on 5 December 2026 (slides 7, 9 and 10 rebuilt and checked once more that evening) on one Windows 11 laptop with PowerPoint 16.0 (build 20625) and Chrome. The checks were run by the AI assistant that built the deck; the team has not reviewed it yet.

## Academic

| Check | Result |
|---|---|
| Every requirement has a slide | Yes: [compliance matrix](compliance-matrix.md) |
| Forms 10 and 13 read in the handbook before being shown | Yes. Slides 7 and 11 use the forms' own status and category words |
| Statuses equal Form 10 | Yes: A1 to A7 all Done (A6 closed on 5 December 2026: PR #20 from Saif's account merged, `v0.2.0` tagged) |
| Length | 6:30 at 133 words a minute (863 words). **Not yet spoken aloud by the team** |

## Technical accuracy

| Check | Result |
|---|---|
| Values of the demo case | Read from a run made on the local build that day, including each of the seven replay outputs |
| Benchmark numbers | Compared with the results files of benchmarks v0, v1 and v2 |
| 670 tests | All suites passed in CI on `main` at `7c0bdd6` (tag `v0.2.0`), 5 December 2026 |
| CI, CD, live site | CI and CD succeeded on `main` at `7c0bdd6` (tag `v0.2.0`), and CI on `32cc6d7` (PR #20), 5 December 2026; the site answered `/api/health` and serves Math Crew and LangGraph |
| Component names and flows | Compared with `docs/diagrams/architecture.md` and the code |
| Screenshots | Taken from the running product. The September console is the team's own record in `evidence/demos/` |

Claims corrected while checking:

- "Real shop data" became "tau-bench data": the retail data is synthetic.
- The slides do not say that every later step was right. In the demo run the Refund Calculator also rounds $661.98 to $662.00, and its own check fails.
- "13 features, also in the app" became "13 features, each with inputs and outputs". The in-app guide lists eight; **report Table 3.1 and Form 10 (A2) still say or suggest that the same list is in the product**.
- "No model" on the core became "no web, network or database code". "0 model calls" is used only for detection, ranking and verdict.

## Visual

| Check | Method | Result |
|---|---|---|
| Text inside its box and the slide, at least 13.5 pt | Automatic, at every build | No problem. The footer is 10.5 pt; text inside screenshots is smaller |
| Contrast of all text | Computed for every text and the shape behind it | Lowest 4.9:1 (large numerals on slide 6) |
| One message per slide, same title position | Read at full size in PowerPoint | Done; slides 1, 4 and 12 place their own headline on purpose |
| Colour meaning | Read slide by slide | Red for wrong, amber for suspect or open, green for verified. The middle chart line on slide 10 is amber as the ranking colour; every line is also labelled in words |

## Animation

| Check | Method | Result |
|---|---|---|
| File opens in PowerPoint without repair | Opened by PowerPoint; schema validation | Passed |
| Click counts | Slide show run in PowerPoint and stepped from slide 1 to 12 (`scripts/export_slides.ps1`) | 12 of 12 slides as planned, 24 clicks in total |
| Playback | PowerPoint exported its own timeline to video; frames inspected | Dots travel, modules light in order, lines draw, the loop on slide 5 keeps moving and does not block the next click |
| Animated SVG and HTML deck | Played through in Chrome with the keyboard | All steps play; no error and no network request |
| SVG inside PowerPoint | Known limit | PowerPoint does not play SVG animation. The deck therefore uses native animations, and the SVGs are the source for the web version |

**Know this before presenting:** if you click while something is still moving, PowerPoint uses that click to finish the movement. Wait for it to stop. The longest is the first click on slide 5, about 7 seconds.

## Not checked

- The projector, laptop and clicker of the evaluation room.
- PowerPoint on a Mac or in a browser: Segoe UI and Consolas may be replaced there. Use the PDF or the video instead.
- A rehearsal with the three speakers.
- Which of the two posters was submitted.
