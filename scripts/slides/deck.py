"""The FYP-1 Final deck, slide by slide. Numbers come from the files named in ``docs/slides/README.md``; change them there first."""

from __future__ import annotations

from .scene import HEAD, MONO, Slide

AGENTS = [("Intake", "LLM", "inbox"), ("Order Lookup", "tool", "package-search"), ("Policy", "code", "scale"),
          ("Refund Calculator", "LLM", "calculator"), ("Writer", "LLM", "pen-line")]

# Which poster is shown. Regions are fractions of the poster (left, top, right, bottom).
POSTERS = {
    "draft": {"src": "poster-draft.jpg", "ratio": 6750 / 10350, "arch": (.030, .280, .970, .500), "plan": (.030, .789, .970, .915)},
    "v1": {"src": "poster-v1.jpg", "ratio": 1620 / 2484, "arch": (.025, .361, .975, .549), "plan": (.022, .879, .975, .968)},
}


def badge(s: Slide, name: str, cx: float, cy: float, ok: bool, r: float = 15, dark: bool = False) -> str:
    good, bad = ("mint", "coral") if dark else ("teal", "red")
    with s.group(name) as g:
        s.oval(cx, cy, r, fill=good if ok else bad)
        s.icon("check" if ok else "x", cx, cy, r * 1.25, "ever" if dark else "white", sw=r / 5.5)
    return g


def pill(s: Slide, name: str, x: float, y: float, text: str, *, fill: str, color: str, size: float = 18, w: float = 0, stroke=None) -> str:
    from .scene import Text, line_widths

    w = w or line_widths(Text(lines=[text], size=size, font=HEAD))[0] + size * 1.5
    h = size * 1.75
    with s.group(name) as g:
        s.box(x, y, w, h, fill=fill, r=h / 2, stroke=stroke)
        s.text(x + w / 2, y + h / 2, text, size=size, font=HEAD, color=color, align="c", valign="m")
    return g


# 1 ----------------------------------------------------------------------------------------------------------------------

def cover() -> Slide:
    s = Slide("cover", "Granite", dark=True, seconds=15, speaker="Shahoud",
              covers="Project identity, team, supervisor", title_at=(60, 196, 128),
              notes="We are group F26-060, and this is Granite. When a team of AI agents gives a wrong answer without any error, Granite finds where it "
                    "began, proves it, and leaves the decision to a person.",
              if_asked="Title wording: \"repair and recovery\" means Granite derives or tests a correction, shows by replay that it fixes the outcome, and a person "
                       "decides whether to apply it. Nothing repairs itself.")
    with s.group("brand") as brand:
        s.oval(110, 106, 46, fill="paper")
        s.image(71, 67, 78, 78, "granite-emblem.png", alt="Granite emblem from the project poster")
        s.text(176, 106, "F26-060 · FYP-1 Final", size=22, color="fog", valign="m")
    name = s.title_id
    tag = s.text(64, 356, ["Find the failure. Prove the cause.", "A person decides."], size=34, color="mint", name="Tagline")
    with s.group("people") as people:
        s.text(64, 512, ["A Self-Healing Multi-Agent System for Semantic Error Diagnosis,", "Verified Repair and Recovery"], size=20, color="fog")
        s.text(64, 592, [[("Shahoud Shahid", {}), ("   23i-2515", {"color": "fog"})], [("Muhammad Noor Ul Haq", {}), ("   23i-2520", {"color": "fog"})],
                         [("Saif Shahzad", {}), ("   23i-2634", {"color": "fog"})]], size=20, color="white")
        s.text(470, 592, [[("Supervisor", {"color": "fog"})], "Dr. Adil Majeed"], size=20, color="white")
        s.image(1136, 600, 80, 80, "fast-logo.png", alt="FAST-NUCES logo")
        s.text(1118, 640, ["FAST-NUCES", "Islamabad"], size=18, color="fog", align="r", valign="m")

    # The thesis as a picture: the error shows at the last step, the trace leads back to the second.
    pts = [(760, 150), (860, 240), (960, 330), (1060, 420), (1160, 510)]
    nodes, links = [], []
    for i, (x, y) in enumerate(pts[:-1]):
        links.append(s.path([("M", x + 34, y), ("L", x + 100, y), ("L", x + 100, y + 56)], stroke="everline", sw=3, name=f"link {i + 1}"))
    for i, (x, y) in enumerate(pts):
        with s.group(f"node{i + 1}") as g:
            s.box(x - 34, y - 34, 68, 68, fill="ever2", stroke="everline", sw=2, r=16)
            s.icon(AGENTS[i][2], x, y, 32, "mint")
        nodes.append(g)
    with s.group("symptom") as symptom:
        s.box(1126, 476, 68, 68, fill="ever", stroke="coral", sw=4, r=16)
        s.icon("x", 1160, 510, 32, "coral", sw=4)
        s.text(1106, 510, "it showed here", size=22, color="coral", align="r", valign="m")
    back = s.path([("M", 1194, 476), ("C", 1240, 330, 1110, 190, 910, 232)], stroke="gold", sw=3.5, dash=True, arrow=True, name="trace back")
    with s.group("origin") as origin:
        s.box(826, 206, 68, 68, fill="gold", r=16)
        s.icon(AGENTS[1][2], 860, 240, 34, "ever", sw=3)
        s.text(806, 240, "it began here", size=22, color="gold", align="r", valign="m")
    s.auto()
    s.fx(brand, "fade", 0, 500)
    s.fx(name, "rise", 150, 700)
    s.fx(tag, "rise", 350, 700)
    for i, g in enumerate(nodes):
        s.fx(g, "pop", 500 + i * 130, 380)
        if i:
            s.fx(links[i - 1], "draw", 500 + i * 130, 300, direction="t")
    s.fx(symptom, "fade", 1500, 350)
    s.fx(back, "draw", 1850, 900, direction="r")
    s.fx(origin, "pop", 2650, 450)
    s.fx(people, "fade", 900, 700)
    return s


# 2 ----------------------------------------------------------------------------------------------------------------------

def problem() -> Slide:
    s = Slide("problem", "No error anywhere. Still the wrong refund.", seconds=35, speaker="Shahoud", covers="Problem statement (poster panel 1, report Chapter 1)",
              notes="This is a real run of our test system, Refund Desk. Five agents handle one return. Every step completes, and monitoring shows a healthy "
                    "run. But the customer is told 662 dollars, and the shop's own catalogue says 662.23. The mistake began three steps earlier: Order "
                    "Lookup returned an old price. We planted that fault, so we know the true answer.",
              if_asked="Two errors in this run: Order Lookup's stale price ($452.03 instead of $452.28), and the Refund Calculator rounding $661.98 to $662.00. "
                       "Granite flags both as suspects. Correcting Order Lookup alone gives $662.23 in 5 of 5 replays. Run: order #W1023987, llama3.2:3b, seed 1.")
    cards, ticks, arrows = [], [], []
    top = 186
    with s.group("healthy") as healthy:
        s.icon("check", 76, 143, 26, "teal", sw=3.4)
        s.text(100, 143, "Run completed · no error raised · a polite reply sent", size=22, color="teal", font=HEAD, valign="m")
    tok = s.oval(1124, top + 70, 9, fill="teal", name="data token")  # rests behind the last card
    for i, (nm, kind, ic) in enumerate(AGENTS):
        x = 64 + i * 242
        if i:
            arrows.append(s.line(x - 54, top + 70, x - 5, top + 70, stroke="grey", sw=2.5, arrow=True, name=f"arrow {i}"))
        with s.group(f"agent{i + 1}") as g:
            s.box(x, top, 184, 140, fill="white", stroke="line", r=16)
            s.icon(ic, x + 92, top + 42, 38, "teal")
            s.text(x + 92, top + 75, nm, size=20, font=HEAD, align="c")
            s.text(x + 92, top + 102, kind, size=18, color="muted", align="c")
        cards.append(g)
    for i in range(5):
        ticks.append(badge(s, f"tick{i + 1}", 64 + i * 242 + 170, top + 4, True))

    with s.group("told") as told:
        s.text(330, 438, "Told to the customer", size=22, color="muted", align="c")
        s.text(330, 468, "$662.00", size=112, font=HEAD, color="red", align="c", leading=.95)
    with s.group("truth") as truth:
        s.text(950, 438, "The shop's own catalogue", size=22, color="muted", align="c")
        s.text(950, 468, "$662.23", size=112, font=HEAD, color="teal", align="c", leading=.95)
    with s.group("neq") as neq:
        s.oval(640, 546, 38, fill="red")
        s.text(640, 543, "≠", size=44, font=HEAD, color="white", align="c", valign="m")

    with s.group("began") as began:
        s.box(306, top, 184, 140, stroke="red", sw=4, r=16)
        s.oval(476, top + 4, 16, fill="red")
        s.text(476, top + 3, "!", size=22, font=HEAD, color="white", align="c", valign="m")
        s.path([("M", 384, 348), ("L", 398, 332), ("L", 412, 348), ("Z",)], fill="red", stroke="red", sw=2)
        s.box(206, 348, 384, 50, fill="red", r=12)
        s.text(398, 373, [[("It began here: ", {"font": HEAD}), ("$452.03, not $452.28", {})]], size=20, color="white", align="c", valign="m")
    with s.group("showed") as showed:
        s.box(1032, top, 184, 140, stroke="red", sw=2.5, r=16, dash=True)
        s.path([("M", 1110, 348), ("L", 1124, 332), ("L", 1138, 348), ("Z",)], fill="redsoft", stroke="redsoft", sw=2)
        s.box(1032, 348, 184, 50, fill="redsoft", r=12)
        s.text(1124, 373, "It showed here", size=20, font=HEAD, color="red", align="c", valign="m")
    s.text(64, 630, "Real recorded run, order #W1023987. The stale price was injected, so the true cause is known.", size=18, color="muted", name="Source")

    s.auto()
    for i, g in enumerate(cards):
        s.fx(g, "rise", i * 90, 420)
        if i:
            s.fx(arrows[i - 1], "draw", 120 + i * 90, 250)
    s.fx(tok, "fade", 900, 150)
    s.fx(tok, "travel", 900, 2000, path=[("M", -968, 0), ("L", 0, 0)])
    for i, g in enumerate(ticks):
        s.fx(g, "pop", 1000 + i * 450, 260)
    s.fx(healthy, "wipe", 2900, 450)
    s.click("\"But the customer is told…\": the two amounts")
    s.fx(told, "rise", 0, 450)
    s.fx(truth, "rise", 350, 450)
    s.fx(neq, "pop", 800, 350)
    s.click("\"The mistake began three steps earlier…\": symptom, then origin")
    s.fx(showed, "fade", 0, 350)
    s.fx(began, "fade", 600, 400)
    return s


# 3 ----------------------------------------------------------------------------------------------------------------------

def solution() -> Slide:
    s = Slide("solution", "Granite adds the cause, and the proof", seconds=30, speaker="Shahoud",
              covers="Gap in existing approaches and what Granite does",
              notes="Tracing tools record what each agent did. A record does not tell you which step caused the error. Granite adds four things. It detects "
                    "the wrong answer, ranks the suspects, proves the cause by replay, and a person decides. Why controls? A single re-run can succeed by "
                    "luck: it blamed an innocent step in nine of thirty tests. Our rule blamed none.",
              if_asked="Closest work: Who&When (benchmark), DoVer and AgenTracer (intervention and replay). Our difference: checks against a source of truth, a fixed verdict rule with "
                       "controls, on a running system, with a person deciding. We say \"close prior work\", not \"first\".")
    cols = [("Record", "what each agent did"), ("Detect", "the answer is wrong"), ("Rank", "where it likely began"), ("Prove", "replay with controls"),
            ("Decide", "a person signs off")]
    gs = []
    with s.group("today") as today:
        s.text(64, 140, "Tracing tools today", size=20, color="muted", font=HEAD)
        s.line(64, 178, 272, 178, stroke="grey", sw=4)
    with s.group("adds") as adds:
        s.text(300, 140, "What Granite adds", size=20, color="teal", font=HEAD)
        s.line(300, 178, 1216, 178, stroke="teal", sw=4)
    for i, (h, cap) in enumerate(cols):
        x = 64 + i * 236
        with s.group(f"stage{i + 1}") as g:
            s.box(x, 202, 208, 250, fill="mist" if i == 0 else "white", stroke=None if i == 0 else "line", r=18)
            s.text(x, 474, h, size=34, font=HEAD, color="muted" if i == 0 else "ink")
            s.text(x, 520, cap, size=20, color="muted")
        gs.append(g)
    # Record: five lines of a trace.
    with s.group("ill1") as i1:
        for k, w in enumerate((128, 96, 140, 84, 116)):
            s.oval(96, 252 + k * 37, 7, fill="grey")
            s.box(114, 246 + k * 37, w, 12, fill="line", r=6)
    # Detect: the two amounts.
    with s.group("ill2") as i2:
        s.text(404, 272, "$662.00", size=32, font=MONO, color="red", align="c", valign="m")
        s.oval(404, 327, 22, fill="red")
        s.text(404, 325, "≠", size=28, font=HEAD, color="white", align="c", valign="m")
        s.text(404, 382, "$662.23", size=32, font=MONO, color="teal", align="c", valign="m")
    # Rank: the five scores of this run.
    bars = []
    for k, (nm, v) in enumerate((("Order Lookup", .81), ("Refund Calculator", .72), ("", .10), ("", .09), ("", .08))):
        y = (246, 300, 354, 384, 414)[k]
        with s.group(f"bar{k + 1}") as g:
            if nm:
                s.text(556, y - 26, nm, size=18, color="ink" if k == 0 else "muted", font=HEAD if k == 0 else "Segoe UI")
            s.box(556, y, 168 * v / .81, 14, fill="amber" if k == 0 else "grey", r=7)
        bars.append(g)
    # Prove: five replays with the fix, two controls.
    dots = []
    for k in range(5):
        dots.append(badge(s, f"fix{k + 1}", 800 + k * 36 + 4, 282, True, 15))
    for k in range(2):
        dots.append(badge(s, f"ctl{k + 1}", 800 + k * 36 + 4, 374, False, 15))
    with s.group("provelab") as pl:
        s.text(788, 232, "with the fix", size=18, color="muted")
        s.text(788, 324, "without", size=18, color="muted")
    with s.group("ill5") as i5:
        s.oval(1112, 327, 62, fill="greensoft")
        s.icon("user-check", 1112, 327, 64, "teal", sw=4)
    with s.group("strap") as strap:
        s.box(64, 584, 1152, 60, fill="ever", r=16)
        s.text(640, 614, [[("Why controls? ", {"font": HEAD, "color": "white"}),
                           ("One plain re-run “confirmed” an innocent step in 9 of 30 tests. Granite's rule: 0 of 30.", {})]], size=22, color="mint", align="c", valign="m")
    s.auto()
    s.fx(today, "fade", 0, 350)
    s.fx(gs[0], "rise", 0, 420)
    s.fx(i1, "wipe", 250, 600)
    s.click("\"Granite adds four things\": the four stages fill in, about 4 seconds")
    s.fx(adds, "wipe", 0, 900)
    for i in range(1, 5):
        s.fx(gs[i], "rise", (i - 1) * 750, 420)
    s.fx(i2, "fade", 300, 400)
    for k, b in enumerate(bars):
        s.fx(b, "wipe", 1050 + k * 100, 420)
    s.fx(pl, "fade", 1750, 250)
    for k, d in enumerate(dots):
        s.fx(d, "pop", 1850 + k * 120, 260)
    s.fx(i5, "pop", 2900, 420)
    s.click("\"Why controls?\" (one sentence, then next slide)")
    s.fx(strap, "rise", 0, 450)
    return s


# 4 ----------------------------------------------------------------------------------------------------------------------

def poster(which: str) -> Slide:
    p = POSTERS[which]
    s = Slide("poster", "Our poster: the project on one page", seconds=25, speaker="Shahoud", covers="Project poster (Form 4, 10 marks; handbook section 7)",
              title_at=(538, 44, 36),
              notes="This is our poster, with the goals, the architecture, the real screens and the plan. Saif explains the architecture next, and Noor "
                    "returns to the plan. Since we submitted it, the rest of the FYP-1 plan has been built: two more benchmarks, the re-run test, a second "
                    "workflow, and fix suggestions that Granite checks by replay.",
              if_asked="\"Propose repairs*\" is marked planned on the poster. It is now built: a language model suggests one corrected field, and Granite trusts it only after "
                       "replay confirms it. Corrections can also come from the failed check, or the step is re-run.")
    ph = 640.0
    pw = ph * p["ratio"]
    sheet = s.image(64, 40, pw, ph, p["src"], alt="Project poster of Granite, F26-060", shadow=True, name="Project poster")
    x0 = 64 + pw + 56
    rw = 1216 - x0
    head = s.title_id
    y = 112.0
    parts = []
    for key, label in (("arch", "Architecture"), ("plan", "Four iterations")):
        left, t, r, b = p[key]
        h = rw * (b - t) * ph / ((r - left) * pw)
        with s.group(f"{key}-frame") as frame:
            s.box(64 + left * pw, 40 + t * ph, (r - left) * pw, (b - t) * ph, stroke="ever", sw=4, r=8)
        link = s.path([("M", 64 + r * pw, 40 + (t + b) / 2 * ph), ("C", x0 - 20, 40 + (t + b) / 2 * ph, x0 - 40, y + h / 2, x0 - 4, y + h / 2)],
                      stroke="ever", sw=3, name=f"{label} link")
        zoom = s.image(x0, y, rw, h, p["src"], crop=p[key], r=12, stroke="line", alt=f"Poster panel: {label}", name=f"{label} panel")
        parts.append((frame, link, zoom))
        y += h + 20
    with s.group("since") as since:
        s.text(x0, y + 4, "Since we submitted it", size=24, font=HEAD)
        for k, t in enumerate(("Benchmarks v1 and v2 run and reported", "Re-run test and model fix suggestions", "Math Crew workflow, LangGraph runtime")):
            yy = y + 60 + k * 38
            s.oval(x0 + 12, yy, 12, fill="teal")
            s.icon("check", x0 + 12, yy, 15, "white", sw=2.6)
            s.text(x0 + 36, yy, t, size=20, valign="m")
    s.auto()
    s.fx(sheet, "fade", 0, 500)
    s.fx(head, "rise", 100, 450)
    f, ln, z = parts[0]
    s.fx(f, "fade", 900, 300)
    s.fx(ln, "draw", 1100, 350)
    s.fx(z, "fade", 1350, 450)
    s.click("\"Noor returns to the plan\"")
    f, ln, z = parts[1]
    s.fx(f, "fade", 0, 300)
    s.fx(ln, "draw", 150, 350)
    s.fx(z, "fade", 400, 450)
    s.click("\"Since we submitted it…\"")
    s.fx(since, "rise", 0, 450)
    return s


# 5 ----------------------------------------------------------------------------------------------------------------------

def architecture() -> Slide:
    s = Slide("architecture", "A trace goes in. A proven cause comes out.", seconds=45, speaker="Saif",
              covers="Architecture, components, technologies; code modularity (Form 4: design evolution, code quality)",
              notes="Follow one run. Refund Desk produces a trace: every input and output of every step, with personal data hidden. Traces can also "
                    "come from Phoenix, Langfuse or a file. Checks compare the trace with the shop catalogue. Ranking follows the data back to the likely "
                    "origin. Replay runs the workflow again, with and without the fix, and a fixed rule gives the verdict. A person decides. We keep "
                    "hashed evidence, and the verdict goes back to the tracing tool. Around it are React, FastAPI and SQLite. The core has no web or "
                    "database code, and CI checks that on every push.",
              if_asked="Limits: imported traces can be checked and ranked; replay needs a workflow Granite can run (Refund Desk, Math Crew, or Refund Desk on LangGraph). Imported runs are never re-executed. "
                       "Decisions: ADR-001 modular monolith, ADR-004 check language, ADR-005 ranking, ADR-012 connectors, ADR-014 redaction vault, ADR-015 versioned checks, ADR-016 LangGraph adapter.")
    # the replay loop is drawn first, so its moving dot rests behind the Refund Desk card
    loop = s.path([("M", 756, 158), ("L", 756, 142), ("C", 756, 134, 752, 130, 744, 130), ("L", 186, 130), ("C", 178, 130, 174, 134, 174, 142), ("L", 174, 175)],
                  stroke="amber", sw=3, arrow=True, name="replay loop")
    tok = s.oval(174, 206, 8, fill="amber", name="replay token")
    # sources
    with s.group("refund") as refund:
        s.box(64, 178, 220, 150, fill="white", stroke="teal", sw=2, r=16)
        s.text(174, 194, "Refund Desk", size=22, font=HEAD, align="c")
        for k in range(5):
            if k:
                s.line(94 + (k - 1) * 40 + 12, 250, 94 + k * 40 - 12, 250, stroke="grey", sw=2)
            s.oval(94 + k * 40, 250, 11, fill="greensoft", stroke="teal", sw=2)
        s.text(174, 278, "also Math Crew, LangGraph", size=18, color="muted", align="c")
    with s.group("imports") as imports:
        s.box(64, 384, 220, 84, fill="white", stroke="line", r=16)
        s.text(174, 396, "Phoenix · Langfuse", size=20, font=HEAD, align="c")
        s.text(174, 428, "or a trace file", size=18, color="muted", align="c")
    # core
    with s.group("core") as core:
        s.box(344, 160, 592, 308, fill="mist", stroke="teal", sw=2.5, r=20)
        s.text(364, 174, "Granite core", size=24, font=HEAD, color="teal")
        s.text(916, 438, "no web, network or database code", size=18, color="teal", align="r", valign="m")
    mods = [("Trace", "file-text"), ("Checks", "list-checks"), ("Ranking", "list-ordered"), ("Replay", "repeat-2"), ("Verdict", "badge-check")]
    mg, lit, marr = [], [], []
    for k, (nm, ic) in enumerate(mods):
        x = 358 + k * 116
        with s.group(f"mod{k + 1}") as g:
            s.box(x, 230, 100, 112, fill="white", stroke="line", r=14)
            s.icon(ic, x + 50, 270, 36, "teal")
            s.text(x + 50, 302, nm, size=18, font=HEAD, align="c")
        mg.append(g)
        with s.group(f"lit{k + 1}") as g:
            s.box(x, 230, 100, 112, fill="teal", r=14)
            s.icon(ic, x + 50, 270, 36, "white")
            s.text(x + 50, 302, nm, size=18, font=HEAD, color="white", align="c")
        lit.append(g)
    for k in range(4):
        marr.append(s.line(358 + k * 116 + 101, 286, 358 + (k + 1) * 116 - 1, 286, stroke="teal", sw=2.5, name=f"core arrow {k + 1}"))
    with s.group("truth") as truth:
        s.line(524, 396, 524, 346, stroke="amber", sw=2.5, arrow=True)
        s.box(364, 396, 226, 52, fill="ambersoft", stroke="amber", r=12)
        s.icon("database", 390, 422, 26, "amber")
        s.text(412, 422, "Shop catalogue", size=20, font=HEAD, color="amber", valign="m")
    # outputs
    with s.group("person") as person:
        s.box(996, 178, 220, 120, fill="white", stroke="teal", sw=2, r=16)
        s.icon("user-check", 1106, 220, 44, "teal")
        s.text(1106, 252, "A person decides", size=20, font=HEAD, align="c")
    with s.group("outputs") as outputs:
        s.line(1106, 300, 1106, 336, stroke="teal", sw=2.5, arrow=True)
        s.box(996, 340, 220, 128, fill="white", stroke="line", r=16)
        s.icon("lock", 1026, 376, 26, "teal")
        s.text(1050, 376, "Hashed evidence", size=20, valign="m")
        s.icon("file-check-2", 1026, 430, 26, "teal")
        s.text(1050, 430, "Regression test", size=20, valign="m")
    # flows
    in1 = s.line(286, 286, 341, 286, stroke="teal", sw=3, arrow=True, name="trace in")
    in2 = s.line(286, 426, 341, 426, stroke="grey", sw=2.5, arrow=True, name="import in")
    out1 = s.line(938, 250, 993, 250, stroke="teal", sw=3, arrow=True, name="verdict out")
    loop2 = s.line(756, 228, 756, 160, stroke="amber", sw=3, name="replay loop start")
    with s.group("looplab") as looplab:
        s.box(360, 114, 290, 32, fill="paper")
        s.text(505, 130, "run again, with and without the fix", size=18, color="amber", font=HEAD, align="c", valign="m")
    back = s.path([("M", 1106, 470), ("L", 1106, 490), ("C", 1106, 498, 1102, 502, 1094, 502), ("L", 186, 502), ("C", 178, 502, 174, 498, 174, 490), ("L", 174, 472)],
                  stroke="teal", sw=2.5, arrow=True, name="verdict written back")
    with s.group("backlab") as backlab:
        s.box(580, 486, 160, 32, fill="paper")
        s.text(660, 502, "verdict sent back", size=18, color="teal", font=HEAD, align="c", valign="m")
    # platform
    with s.group("platform") as platform:
        s.box(64, 548, 1152, 108, fill="ever", r=20)
        for k, (ic, a, b) in enumerate((("monitor", "Web app", "React, TypeScript"), ("server", "API and jobs", "FastAPI, Python"), ("database", "Storage", "SQLite"),
                                        ("cpu", "Workflow's model", "Ollama, llama3.2:3b"), ("cloud", "Delivery", "GitHub Actions, Render"))):
            x = (88, 322, 548, 722, 970)[k]
            s.icon(ic, x + 16, 602, 32, "mint")
            s.text(x + 44, 576, a, size=20, font=HEAD, color="white")
            s.text(x + 44, 604, b, size=18, color="fog")
    s.auto()
    s.fx(refund, "rise", 0, 420)
    s.fx(core, "fade", 200, 420)
    for k, g in enumerate(mg):
        s.fx(g, "fade", 350 + k * 70, 350)
    for k, g in enumerate(marr):
        s.fx(g, "fade", 600 + k * 70, 250)
    s.fx(person, "rise", 700, 420)
    s.click("\"Follow one run\": the trace moves through the five modules, about 7 seconds")
    s.fx(in1, "draw", 0, 400)
    s.fx(imports, "fade", 500, 350)
    s.fx(in2, "draw", 700, 350)
    s.fx(lit[0], "fade", 400, 300)
    s.fx(lit[1], "fade", 1600, 300)
    s.fx(truth, "wipe", 1700, 450, direction="b")
    s.fx(lit[2], "fade", 2900, 300)
    s.fx(lit[3], "fade", 4100, 300)
    s.fx(loop2, "draw", 4250, 200, direction="b")
    s.fx(loop, "draw", 4450, 1000, direction="r")
    s.fx(looplab, "fade", 5100, 350)
    s.fx(lit[4], "fade", 6000, 300)
    s.fx(out1, "draw", 6300, 350)
    s.fx(tok, "fade", 5400, 200)
    s.fx(tok, "travel", 5400, 2800, repeat=True, path=[("M", 582, 24), ("L", 582, -76), ("L", 0, -76), ("L", 0, 0)])
    s.click("\"A person decides…\": evidence, regression test, verdict sent back")
    s.fx(outputs, "fade", 0, 400)
    s.fx(back, "draw", 400, 900, direction="r")
    s.fx(backlab, "fade", 900, 350)
    s.click("\"Around it are React…\": the platform")
    s.fx(platform, "rise", 0, 450)
    return s


# 6 ----------------------------------------------------------------------------------------------------------------------

def proof() -> Slide:
    s = Slide("proof", "The proof: replay it, with controls", dark=True, seconds=40, speaker="Saif",
              covers="Core technical contribution: controlled replay and rule VR-1; how flaws are verified (panel comment A4)",
              notes="This is the heart of Granite. A language model can answer differently every time, so one good re-run proves nothing. Granite runs seven "
                    "replays. Five get the correct price, taken from the failed check. Two controls keep the old price. All five came out right; both "
                    "controls stayed wrong. The rule was fixed before any result: at least 80 percent with the fix, at most 20 without. Order Lookup is "
                    "confirmed. When no check knows the right value, the new re-run test runs the step again.",
              if_asked="Why 5 and 2: cost against certainty on a laptop, fixed in advance; 5/5 gives a 95% interval of 57 to 100%, shown with every verdict. "
                       "Re-run test (VR-1/RX, ADR-013): a low pass rate is inconclusive, never refuted, because a repeating bug survives a re-run. It confirms transient faults only. "
                       "It is merged and runs in the public build. A model's fix suggestion goes through exactly the same rule before Granite marks it verified.")
    xs = [372, 462, 552, 642, 732]
    with s.group("labfix") as labfix:
        s.text(64, 196, "With the fix", size=28, font=HEAD, color="mint")
        s.text(64, 236, ["Order Lookup", "returns $452.28"], size=20, color="fog")
        s.text(64, 296, "5 replays", size=20, color="white", font=HEAD)
    with s.group("labctl") as labctl:
        s.text(64, 470, "Without it", size=28, font=HEAD, color="coral")
        s.text(64, 510, "keeps $452.03", size=20, color="fog")
        s.text(64, 540, "2 controls", size=20, color="white", font=HEAD)
    lanes, nodes, toks, res = [], [], [], []
    ys = [170, 222, 274, 326, 378, 484, 536]
    for k, y in enumerate(ys):
        lanes.append(s.line(xs[0], y, xs[4], y, stroke="everline", sw=2.5, name=f"lane {k + 1}"))
    for k, y in enumerate(ys):
        toks.append(s.oval(xs[4], y, 7, fill="white", name=f"token {k + 1}"))
    for k, y in enumerate(ys):
        with s.group(f"nodes{k + 1}") as g:
            for j, x in enumerate(xs):
                if j == 0:
                    s.box(x - 14, y - 14, 28, 28, fill="ever", stroke="everline", r=8, dash=True, sw=2)
                elif j == 1:
                    s.box(x - 16, y - 16, 32, 32, fill="mint" if k < 5 else "coral", r=9)
                else:
                    s.box(x - 14, y - 14, 28, 28, fill="ever2", stroke="everline", r=8, sw=2)
        nodes.append(g)
    for k, y in enumerate(ys):
        fix = k < 5
        with s.group(f"result{k + 1}") as g:
            s.text(772, y, "$662.23" if fix else "$661.98", size=24, font=MONO, color="mint" if fix else "coral", valign="m")
            badge(s, f"mark{k + 1}", 890, y, fix, 14, dark=True)
        res.append(g)
    with s.group("steps") as steps:
        s.text(372, 584, "reused", size=18, color="fog", align="c")
        s.text(462, 584, "tested", size=18, color="white", font=HEAD, align="c")
        s.line(540, 580, 744, 580, stroke="fog", sw=2)
        s.text(642, 584, "run again", size=18, color="fog", align="c")
    with s.group("rule") as rule:
        s.box(956, 154, 260, 268, fill="ever2", r=20)
        s.text(980, 172, "Rule VR-1", size=24, font=HEAD, color="white")
        s.text(980, 206, "fixed before any result", size=18, color="fog")
        s.text(980, 250, "with the fix, at least 80%", size=18, color="fog")
        s.text(980, 272, "5 of 5", size=36, font=HEAD, color="mint")
        s.text(980, 334, "without, at most 20%", size=18, color="fog")
        s.text(980, 356, "0 of 2", size=36, font=HEAD, color="coral")
    with s.group("stamp") as stamp:
        s.box(956, 450, 260, 108, fill="mint", r=20)
        s.icon("badge-check", 1000, 504, 46, "ever", sw=3.4)
        s.text(1034, 484, "Confirmed", size=30, font=HEAD, color="ever", valign="m")
        s.text(1034, 520, "Order Lookup", size=20, color="ever", valign="m")
    with s.group("rerun") as rerun:
        s.icon("rotate-ccw", 80, 648, 26, "gold", sw=2.6)
        s.text(106, 648, [[("No check knows the right value? ", {"font": HEAD, "color": "gold"}), ("New: run the suspect step again, against the same controls.", {})]],
               size=20, color="white", valign="m")
    s.auto()
    s.fx(labfix, "fade", 0, 400)
    s.fx(labctl, "fade", 250, 400)
    for k, g in enumerate(lanes):
        s.fx(g, "draw", 100 + k * 80, 450)
        s.fx(nodes[k], "fade", 200 + k * 80, 350)
    s.fx(steps, "fade", 900, 400)
    s.click("\"Granite runs seven replays\": tokens run, results land, about 4 seconds")
    for k in range(7):
        s.fx(toks[k], "fade", k * 260, 120)
        s.fx(toks[k], "travel", k * 260, 1300, path=[("M", xs[0] - xs[4], 0), ("L", 0, 0)])
        s.fx(res[k], "pop", k * 260 + 1280, 320)
    s.click("\"The rule was fixed before…\": thresholds, then the verdict")
    s.fx(rule, "rise", 0, 450)
    s.fx(stamp, "pop", 900, 450)
    s.click("\"When no check knows the right value…\"")
    s.fx(rerun, "fade", 0, 400)
    return s


# 7 ----------------------------------------------------------------------------------------------------------------------

# The newest seven features are merged into main, but CI on main failed (mypy settings) so CD did not deploy them. Set this to
# True once CI and CD are green on main and granite-demo.onrender.com serves the new build, then rebuild the deck.
NEWEST_LIVE = False

# A6 counts as done only when all three are true on GitHub: a merged pull request from each member's own account, CI and CD
# green on main, and the tag v0.2.0 pushed. Set this to True after checking them, then rebuild the deck.
A6_DONE = False


def feedback() -> Slide:
    s = Slide("feedback", "Form 10: seven actions, all done" if A6_DONE else "Form 10: seven actions, six done, one partly", seconds=40, speaker="Saif",
              covers="Mid-evaluation feedback and actions; Form 10 Panel Action Register (Form 4, 10 marks)",
              notes="Form 10 carries every comment we received. The panel asked for a better interface: on the left is the change, and three students "
                    "outside the team rated the product 72.5 for usability this week. Clear features, clear inputs, a real verification method and one "
                    "workflow are done. " + ("CI and CD pass on every change, the product is live, every member has merged a pull request, and the "
                    "release is tagged v0.2.0. " if A6_DONE else "The core module is live with CI and CD; still missing are pull requests from every member and the "
                    "v0.2.0 tag. ") + "The Mid evaluation raised no specific comments, and we agreed the rest of FYP-1 with our supervisor.",
              if_asked="Full register with evidence links: report Appendix A. The supervisor's seven comments on the draft Mid report were handled in its revision. "
                       "Usability pilot, 5 December: three BS Data Science students, SUS 75, 62.5 and 80; the only assisted task was finding the agent that caused the error. "
                       + ("Pull requests and the v0.2.0 release are on the GitHub repository." if A6_DONE
                       else "Merged pull requests so far come from Noor's account."))
    with s.group("before") as before:
        s.image(64, 152, 344, 215, "screen-before.png", r=10, stroke="line", alt="The proof-of-concept console shown at the proposal defense", name="Before screenshot")
        s.text(64, 124, "September: proposal console", size=18, color="muted", font=HEAD)
    with s.group("after") as after:
        s.image(134, 290, 430, 268.75, "screen-case.png", r=10, stroke="teal", alt="The case page of the product today", name="After screenshot", shadow=True)
        s.text(564, 568, "December: the case page today", size=18, color="teal", font=HEAD, align="r")
    rows = [("Interface rebuilt; SUS 72.5 with 3 users", "“UI/UX needs improvement”", ""), ("20 features, each with inputs and outputs", "“Features are not sufficiently clear”", ""),
            ("Every input: type, limit, refusal message", "“…unclear what inputs each feature will accept”", ""), ("Replay with controls, one fixed rule", "“…how identified flaws/issues will be verified”", ""),
            ("One workflow, enforced in code", "“…workflow must be redefined”", ""), ("Core module live, CI and CD passing" if A6_DONE else "Core module live with CI and CD", "Faculty: core module with CI/CD", "" if A6_DONE else "PRs"),
            ("Rest of FYP-1 agreed with supervisor", "FYP-1 Mid: no specific comments", "")]
    rg = []
    for k, (act, q, gap) in enumerate(rows):
        y = 124 + k * 76
        with s.group(f"action{k + 1}") as g:
            s.box(620, y, 596, 66, fill="white", stroke="line", r=14)
            s.text(640, y + 33, f"A{k + 1}", size=20, font=HEAD, color="muted", valign="m")
            s.text(686, y + 8, act, size=20, font=HEAD)
            s.text(686, y + 35, q, size=18, color="muted")
            pill(s, f"status{k + 1}", 1196 - (90 if gap else 80), y + 17, "Partly" if gap else "Done", fill="ambersoft" if gap else "greensoft", color="amber" if gap else "teal", size=18, w=90 if gap else 80)
        rg.append(g)
    with s.group("open") as open_:
        if A6_DONE:
            s.text(64, 610, [[("Released: ", {"font": HEAD, "color": "teal"}), ("v0.2.0, with pull requests", {})], [("from all three members (A6)", {})]], size=20, color="ink")
        else:
            s.text(64, 610, [[("Still open: ", {"font": HEAD, "color": "amber"}), ("pull requests from every", {})], [("member, tag v0.2.0 (A6)", {})]], size=20, color="ink")
    s.auto()
    s.fx(before, "fade", 0, 400)
    for k, g in enumerate(rg[:5]):
        s.fx(g, "rise", 200 + k * 110, 380)
    s.click("\"on the left is the change\"")
    s.fx(after, "wipe", 0, 800)
    s.click(("\"CI and CD pass on every change…\"" if A6_DONE else "\"The core module is live…\"") + ": A6, A7 and what is still open")
    s.fx(rg[5], "rise", 0, 380)
    s.fx(rg[6], "rise", 200, 380)
    s.fx(open_, "fade", 700, 400)
    return s


# 8 ----------------------------------------------------------------------------------------------------------------------

def plan() -> Slide:
    s = Slide("plan", "Four iterations: two built, two to go", seconds=30, speaker="Noor",
              covers="Iteration plan; progress against approved scope (Form 4, 25 marks: at least 60%)",
              notes="Our plan has four iterations, and each ends with a working product. Every dot is one feature. Iteration one built eight. Iteration "
                    "two built twelve: every feature the master plan lists for it, and the Phoenix and Langfuse connections on top. Two research tasks are "
                    "behind, the interviews and the labelling of natural failures, and move to FYP-2. FYP-2 is about evidence. The most important item is the retail agent, a system whose failures we did not write.",
              if_asked="Behind plan: the four to six stakeholder interviews and the labelling of 50 natural failures move to the start of FYP-2. The last seven features "
                       "(redaction to the SDK) " + ("are in the public build." if NEWEST_LIVE else "are merged into main and reach the public build with the next deployment.") + " The user study is an evaluation, not a feature.")
    cols = [("1", "Sep–Oct 2026", "Core slice", ["Run a workflow", "Checks and findings", "Rank the origin", "Controlled replay", "Human review", "Evidence and report", "History",
                                                   "Guide and API docs"]),
            ("2", "Oct–Dec 2026", "Breadth + inputs", ["Investigate", "Fault Lab, 3 faults", "Regression tests", "Evaluation, 3 benchmarks", "Phoenix and Langfuse",
                                                         "Redaction", "Trace file import", "Check editor", "PDF report", "Math Crew, LangGraph", "Fix suggestions",
                                                         "Python SDK"]),
            ("3", "Jan–Feb 2027", "Natural failures", ["Retail Agent", "Labelled failures", "Who&When study", "A LangGraph app", "Hosted database"]),
            ("4", "Feb–Apr 2027", "Acceptance", ["Login and API keys", "User study", "Release v1.0.0"])]
    base = s.line(92, 162, 1216, 162, stroke="line", sw=5, name="timeline")
    done = s.line(92, 162, 612, 162, stroke="teal", sw=5, name="progress")
    heads, dots = [], []
    for c, (num, date, name, caps) in enumerate(cols):
        x = 64 + c * 296
        built = c < 2
        with s.group(f"iter{num}") as g:
            s.oval(x + 28, 162, 28, fill="teal" if built else "paper", stroke="teal" if built else "grey", sw=3, dash=not built)
            s.text(x + 28, 161, num, size=26, font=HEAD, color="white" if built else "muted", align="c", valign="m")
            s.text(x, 204, name, size=28, font=HEAD, color="ink" if built else "muted")
            s.text(x, 242, date, size=18, color="muted")
        heads.append(g)
        col = []
        step = 30 if len(caps) > 9 else 32
        for k, cap in enumerate(caps):
            y = 290 + k * step
            with s.group(f"cap{num}-{k + 1}") as g:
                s.oval(x + 9, y, 9, fill="teal" if built else None, stroke="teal" if built else "grey", sw=2)
                s.text(x + 30, y, cap, size=20, color="ink" if built else "muted", valign="m")
            col.append(g)
        dots.append(col)
    with s.group("now") as now:
        s.line(612, 138, 612, 186, stroke="ink", sw=3)
        s.text(612, 110, "today", size=20, font=HEAD, color="ink", align="c")
    with s.group("count") as count:
        s.box(656, 480, 560, 136, fill="ever", r=20)
        s.text(688, 548, "20", size=64, font=HEAD, color="white", valign="m")
        s.text(790, 548, [[("features built and tested", {"font": HEAD, "color": "white"})], "All FYP-1 features of the master plan"], size=22, color="mint", valign="m")
    s.auto()
    s.fx(base, "draw", 0, 600)
    for c in range(4):
        s.fx(heads[c], "fade", 150 + c * 130, 350)
    s.fx(done, "draw", 500, 900)
    for k, g in enumerate(dots[0]):
        s.fx(g, "fade", 700 + k * 60, 260)
    for k, g in enumerate(dots[1]):
        s.fx(g, "fade", 1300 + k * 90, 260)
    s.fx(now, "pop", 1500, 350)
    s.click("\"…and the Phoenix and Langfuse connections on top\"")
    s.fx(count, "rise", 0, 450)
    s.click("\"FYP-2 is about evidence\"")
    for k, g in enumerate(dots[2] + dots[3]):
        s.fx(g, "fade", k * 110, 280)
    return s


# 9 ----------------------------------------------------------------------------------------------------------------------

def completed() -> Slide:
    s = Slide("completed", "This iteration: built, tested, running", seconds=40, speaker="Noor",
              covers="Current iteration and completed work; testing; live system (Form 4: implementation, testing, demo quality)",
              notes="These are real screens from this iteration. Corrections now come from the failed check. Investigate tests the suspects in order, "
                    "in one click. Fault Lab plants three kinds of silent failure. A second workflow and LangGraph run under the same loop. Teams can import "
                    "traces and edit checks, and a model's fix suggestion counts only once replay confirms it. Behind it are 668 tests, all passing. The "
                    "newest seven features are " + ("live as well." if NEWEST_LIVE else "merged, and go live with the next deployment."),
              if_asked="Tests (5 Dec 2026): core 256, connectors 31, workflows 73, SDK 7, API 129, system 24, web 148 = 668, plus a Playwright browser test at desktop and phone width. "
                       "Coverage on the Python packages is 89 to 100%. Edge cases: a clean run raises nothing; a wrong step with a right outcome raises nothing; invalid input is refused per field; "
                       "a decision before a verdict is refused (409); an imported run is never re-executed.")
    shot = s.image(64, 124, 600, 600 * 718 / 1358 * .855, "screen-verdict.png", crop=(0, 0, 1, .855), r=14, stroke="line", alt="Granite's verification result: Order Lookup confirmed, 5 of 5 with the fix, 0 of 2 without",
                   shadow=True, name="Verdict screenshot")
    lab = s.image(64, 416, 600, 600 * 404 / 1554, "screen-fault-lab.png", r=12, stroke="line", alt="Fault Lab: the three planted faults, dropped item, handoff drift and stale price", shadow=True,
                  name="Fault Lab screenshot")
    items = [("Corrections from the failed check", "wrench"), ("Investigate: one click to a verdict", "scan-search"), ("Fault Lab: three planted faults", "flask-conical"),
             ("Math Crew and LangGraph runs", "workflow"), ("File import, check editor", "list-checks"), ("Fix suggestion, verified by replay", "badge-check"),
             ("Redaction, PDF, regression tests", "shield-check"), ("Phoenix and Langfuse, checked live", "plug")]
    marks = []
    for k, (x, y) in enumerate(((58, 178), (58, 236), (58, 494))):
        with s.group(f"mark{k + 1}") as g:
            s.oval(x, y, 17, fill="ever", stroke="white", sw=2.5)
            s.text(x, y - 1, str(k + 1), size=20, font=HEAD, color="white", align="c", valign="m")
        marks.append(g)
    rg = []
    for k, (t, ic) in enumerate(items):
        y = 120 + k * 58
        with s.group(f"item{k + 1}") as g:
            s.box(724, y, 492, 50, fill="white", stroke="line", r=14)
            s.icon(ic, 756, y + 25, 28, "teal")
            s.text(788, y + 25, t, size=20, font=HEAD, valign="m")
            if k < 3:
                s.oval(1186, y + 25, 14, fill="ever")
                s.text(1186, y + 24, str(k + 1), size=18, font=HEAD, color="white", align="c", valign="m")
        rg.append(g)
    with s.group("stats") as stats:
        s.box(64, 592, 1152, 72, fill="ever", r=18)
        s.text(92, 628, [[("668 ", {"font": HEAD, "size": 34, "color": "white"}), ("automated tests pass", {})]], size=20, color="mint", valign="m")
        s.text(424, 628, [[("CI + CD ", {"font": HEAD, "size": 34, "color": "white"}), ("green on main" if NEWEST_LIVE else "on every push", {})]], size=20, color="mint", valign="m")
        s.text(762, 628, [[("Live ", {"font": HEAD, "size": 34, "color": "white"}), ("on Render, all 20 features" if NEWEST_LIVE else "on Render; newest seven: next deploy", {})]], size=20, color="mint", valign="m")
    s.auto()
    s.fx(shot, "fade", 0, 450)
    s.fx(marks[0], "pop", 500, 300)
    s.fx(rg[0], "rise", 500, 380)
    s.fx(marks[1], "pop", 800, 300)
    s.fx(rg[1], "rise", 800, 380)
    s.click("\"Fault Lab plants three kinds…\"")
    s.fx(lab, "wipe", 0, 600)
    s.fx(marks[2], "pop", 400, 300)
    s.fx(rg[2], "rise", 400, 380)
    s.click("\"A second workflow…\": the other five items")
    for k in range(3, 8):
        s.fx(rg[k], "rise", (k - 3) * 300, 380)
    s.click("\"Behind it are 668 tests…\"")
    s.fx(stats, "rise", 0, 450)
    return s


# 10 ---------------------------------------------------------------------------------------------------------------------

def results() -> Slide:
    s = Slide("results", "Remove checks, and Granite still finds the origin", seconds=45, speaker="Noor",
              covers="Evaluation and validation evidence, with limits (Form 4: testing; report Chapter 7)",
              notes="The predictions were written down before the run. With fewer checks, can Granite still name the origin? With every check, a simple "
                    "baseline ties us at 100 percent. With 40 percent of the checks, the baseline falls to 44, our ranking holds 82, and replay proof "
                    "reaches 96. No confirmed verdict was wrong. On LangGraph, all forty runs gave the same answers, after we fixed a bug the first run "
                    "found. The limits: faults we planted, and one small model that failed 11 of 12 Math Crew problems on its own.",
              if_asked="191 confirmed verdicts, 0 wrong, but these are check subsets of 30 faulty runs, not 191 separate failures. Benchmark v1: ten of eleven predictions held; E11 held in part (the 7B judge did "
                       "worse than the 3B judge: 0/30 and 10/30). Benchmark v2: the first run matched on 30 of 40 because our LangGraph adapter mishandled faults at the input step; the "
                       "fixed re-run is reported as post hoc. Math Crew: on the problems the model solved, the top suspect was the planted step in 3 of 3 (the pre-registered test, E14). Over all 34 detected Math Crew faults the top "
                       "suspect was right in 24; all 10 misses were on problems the model had already got wrong, and in 9 of them Granite named the Planner's own earlier "
                       "mistake, a real cause in that run (the protocol scores only solved problems for this reason). Long workflows: since 5 December a failed check "
                       "far upstream always ranks above unchecked steps; on the 50-step test the planted step now comes first, and benchmark v2 re-ran with identical results. "
                       "Files: research/eval/results/, prereg-v3.md, prereg-v4.md.")
    x = {100: 150, 60: 423, 40: 560}  # proportional to the share of checks
    y0, y1 = 590.0, 170.0

    def yy(v: float) -> float:
        return y0 - (y0 - y1) * v / 100

    with s.group("axes") as axes:
        for v in (0, 25, 50, 75, 100):
            s.line(112, yy(v), 600, yy(v), stroke="line", sw=1.2)
            s.text(106, yy(v), f"{v}%", size=18, color="muted", align="r", valign="m")
        for c, px in x.items():
            s.text(px, 600, f"{c}%", size=20, font=HEAD, align="c")
        s.text(355, 628, "share of step checks kept", size=18, color="muted", align="c")
        s.text(64, 124, "Origin named first, share of detected faulty runs", size=18, color="muted")
    series = [("base", [100, 64, 44], (35, 55), "grey", 4, "44%", "Earliest failing check", "the simple baseline"),
              ("rank", [100, 90, 82], (73, 89), "amber", 4, "82%", "Granite ranking", "data flow only"),
              ("rx", [100, 99, 96], (89, 98), "teal", 6, "96%", "Granite with replay proof", "ranking, then replay")]
    sg = []
    for key, v, (lo, hi), col, sw, big, nm, sub in series:
        pts = [(x[c], yy(q)) for c, q in zip(x, v, strict=True)]
        ln = s.path([("M", *pts[0]), ("L", *pts[1]), ("L", *pts[2])], stroke=col, sw=sw, name=f"{nm} line")
        with s.group(f"{key}-end") as end:
            s.line(pts[2][0], yy(lo), pts[2][0], yy(hi), stroke=col, sw=2)
            for p in pts[1:]:
                s.oval(*p, 8, fill=col, stroke="paper", sw=2)
            ly = {"base": yy(44), "rank": yy(82) + 22, "rx": yy(96) - 16}[key]
            s.text(612, ly, big, size=44, font=HEAD, valign="m")
            s.oval(720, ly - 11, 6, fill=col)
            s.text(734, ly, [[(nm, {"font": HEAD})], [(sub, {"color": "muted", "size": 18})]], size=20, valign="m")
        sg.append((ln, end))
    stats = []
    for k, (big, l1, l2, col) in enumerate((("30 of 30", "faulty runs detected", "", "ink"), ("0 wrong", "of 191 confirmed verdicts", "(checks varied on 30 runs)", "teal"),
                                            ("40 of 40", "runs the same", "on LangGraph (v2)", "ink"))):
        y = 140 + k * 146
        with s.group(f"stat{k + 1}") as g:
            s.text(986, y, big, size=46, font=HEAD, color=col, leading=.95)
            s.text(986, y + 62, [l1] + ([l2] if l2 else []), size=20, color="muted")
        stats.append(g)
    with s.group("limits") as limits:
        s.box(660, 590, 556, 66, fill="ambersoft", r=14)
        s.text(680, 623, [[("Limits: ", {"font": HEAD, "color": "amber"}), ("faults we planted; one small model, which", {})], [("failed 11 of 12 Math Crew problems alone. Bars: 95% CIs.", {})]], size=18, valign="m")
    s.auto()
    s.fx(axes, "fade", 0, 400)
    s.fx(sg[0][0], "draw", 500, 900)
    s.fx(sg[0][1], "fade", 1300, 350)
    s.click("\"our ranking holds 82\": both Granite lines draw, about 2 seconds")
    s.fx(sg[1][0], "draw", 0, 800)
    s.fx(sg[1][1], "fade", 700, 350)
    s.fx(sg[2][0], "draw", 1100, 800)
    s.fx(sg[2][1], "fade", 1800, 350)
    s.click("\"No confirmed verdict was wrong…\"")
    for k, g in enumerate(stats):
        s.fx(g, "rise", k * 500, 400)
    s.click("\"The limits…\"")
    s.fx(limits, "fade", 0, 400)
    return s


# 11 ---------------------------------------------------------------------------------------------------------------------

def disclosure() -> Slide:
    s = Slide("disclosure", "AI helped build it. No AI decides the verdict.", seconds=35, speaker="Shahoud",
              covers="Form 13 External Tool / API / GenAI Disclosure Sheet (Form 4, 5 marks)",
              notes="Form 13 is our disclosure sheet. To build Granite we used Claude Code, an AI coding assistant, for most of the code, the tests and the "
                    "first drafts, including these slides. We class it as core-assist, near the upper bound. Every session is logged, and tests and "
                    "benchmarks check the output. When Granite runs, the model is inside the workflow we investigate. Detection, ranking and verdict call no "
                    "model. The one exception is the fix suggestion, and Granite trusts it only after replay confirms it. The problem, the direction and the "
                    "scope are ours. Walkthroughs, review and signatures are still open.",
              if_asked="The assistant also drafted the re-run test's design and the pre-registrations of all three benchmarks; the team's review of these is open, and the form says so. Each member explains and can change the module "
                       "they own. Full sheet: report Appendix B; session log: docs/registers/ai-usage-log.md. If the walkthroughs are done and the form is signed before the evaluation, change the last line of the talk and the \"Still open\" card.")
    with s.group("build") as build:
        s.text(64, 124, "Building Granite", size=26, font=HEAD)
        s.box(64, 168, 540, 250, fill="white", stroke="line", r=20)
        s.oval(130, 232, 38, fill="ambersoft")
        s.icon("bot", 130, 232, 44, "amber")
        s.text(186, 200, "Claude Code", size=26, font=HEAD)
        s.text(186, 236, "code, tests, first drafts", size=20, color="muted")
        pill(s, "cat1", 418, 196, "Core-assist", fill="ambersoft", color="amber", size=19)
        s.text(418, 238, "near the upper bound", size=18, color="amber")
    chk = []
    for k, (big, small) in enumerate((("35", "logged sessions"), ("668", "tests passing"), ("3","benchmarks,\npredictions first"))):
        x = 88 + k * 172
        with s.group(f"check{k + 1}") as g:
            s.text(x, 298, big, size=44, font=HEAD, color="teal", leading=.95)
            s.text(x, 352, small.split("\n"), size=18, color="muted")
        chk.append(g)
    with s.group("run") as run:
        s.text(676, 124, "Running Granite", size=26, font=HEAD)
        s.box(676, 168, 222, 250, fill="white", stroke="line", r=20)
        s.text(787, 184, "Refund Desk", size=22, font=HEAD, align="c")
        s.oval(787, 262, 36, fill="mist")
        s.icon("cpu", 787, 262, 42, "muted")
        s.text(787, 310, "llama3.2:3b", size=20, font=MONO, align="c")
        pill(s, "cat2", 738, 350, "Support", fill="mist", color="muted", size=19)
    arr = s.line(902, 292, 956, 292, stroke="teal", sw=3, arrow=True, name="trace to Granite")
    with s.group("core") as core:
        s.box(962, 168, 254, 250, fill="ever", r=20)
        s.text(1089, 184, "Granite", size=22, font=HEAD, color="white", align="c")
        s.text(1089, 214, "detect · rank · verdict", size=18, color="mint", align="c")
        s.text(1089, 302, "0", size=96, font=HEAD, color="white", align="c", valign="m", leading=.9)
        s.text(1089, 366, "model calls", size=22, color="mint", align="c")
    rows = []
    for k, (ic, t, sub) in enumerate((("users", "Ours", "problem, direction, scope, acceptance"), ("database", "Also disclosed, support", "qwen2.5:7b judge; tau-bench, GSM8K"),
                                      ("clipboard-check", "Still open", "walkthroughs, review, signatures"))):
        x = 64 + k * 392
        with s.group(f"row{k + 1}") as g:
            s.box(x, 458, 368, 128, fill="mist" if k < 2 else "ambersoft", r=18)
            s.icon(ic, x + 38, 498, 32, "teal" if k < 2 else "amber")
            s.text(x + 68, 498, t, size=22, font=HEAD, valign="m")
            s.text(x + 22, 536, sub, size=19, color="ink")
        rows.append(g)
    src = s.text(64, 620, "Form 13 is Appendix B of the report. Form 10 is Appendix A.", size=20, color="muted", name="Where the forms are")
    s.auto()
    s.fx(build, "rise", 0, 420)
    for k, g in enumerate(chk):
        s.fx(g, "fade", 500 + k * 250, 350)
    s.click("\"When Granite runs…\"")
    s.fx(run, "rise", 0, 420)
    s.fx(arr, "draw", 500, 400)
    s.fx(core, "rise", 800, 420)
    s.click("\"The problem, the direction…\"")
    for k, g in enumerate(rows):
        s.fx(g, "rise", k * 150, 380)
    s.fx(src, "fade", 600, 350)
    return s


# 12 ---------------------------------------------------------------------------------------------------------------------

def demo() -> Slide:
    s = Slide("demo", "Now, live", dark=True, seconds=10, speaker="Shahoud",
              covers="Transition to the live product demonstration",
              title_at=(60, 92, 112),
              notes="Now the same case, live. We run it, Granite detects the wrong refund, ranks the suspects and proves the cause, one of us decides, and the verified fix is applied.",
              if_asked="Demo steps and fallbacks: docs/manuals/demo-runbook.md. Switch to the browser tab that is already open on the Inbox. If the laptop server fails, use granite-demo.onrender.com "
                       "(wake it two minutes before); if the browser fails, play the backup video." + ("" if NEWEST_LIVE else " Until the next deployment, only the laptop build has the newest seven "
                       "features (redaction, file import, check editor, PDF, Math Crew and LangGraph, fix suggestions, SDK)."))
    big = s.title_id
    sub = s.text(64, 222, "One case, from run to proof", size=32, color="mint", name="Subline")
    st = [("Run", "order #W1023987", "play"), ("Detect", "$662.00, not $662.23", "triangle-alert"), ("Rank", "Order Lookup first", "list-ordered"),
          ("Prove", "5 of 5, and 0 of 2", "repeat-2"), ("Decide", "a person accepts", "user-check"), ("Recover", "the fix, applied", "wrench")]
    line = s.line(110, 396, 1124, 396, stroke="everline", sw=4, name="path")
    run = s.line(110, 396, 1124, 396, stroke="mint", sw=4, name="path progress")
    gs = []
    for k, (a, b, ic) in enumerate(st):
        x = 110 + k * 202.8
        with s.group(f"stop{k + 1}") as g:
            s.oval(x, 396, 42, fill="mint")
            s.icon(ic, x, 396, 40, "ever", sw=3.2)
            s.text(x - 42, 456, a, size=28, font=HEAD, color="white")
            s.text(x - 42, 496, b, size=18, color="fog")
        gs.append(g)
    with s.group("where") as where:
        s.icon("globe", 78, 630, 28, "mint")
        s.text(104, 630, "granite-demo.onrender.com", size=24, font=HEAD, color="white", valign="m")
        s.text(1216, 630, "Runs offline on recorded answers of a real model", size=20, color="fog", align="r", valign="m")
    s.auto()
    s.fx(big, "rise", 0, 600)
    s.fx(sub, "rise", 200, 600)
    s.fx(line, "fade", 300, 300)
    s.fx(run, "draw", 600, 1900)
    for k, g in enumerate(gs):
        s.fx(g, "pop", 600 + k * 340, 360)
    s.fx(where, "fade", 2500, 500)
    return s


def deck(which_poster: str = "draft") -> list[Slide]:
    return [cover(), problem(), solution(), poster(which_poster), architecture(), proof(), feedback(), plan(), completed(), results(), disclosure(), demo()]
