import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";

/**
 * The backup demonstration video (FYP-1 Final). It drives the real interface against the real API in recorded mode;
 * nothing on screen is mocked. The captions are an overlay added for the viewer and say what is happening.
 */

/**
 * Captions sit in a strip of their own along the bottom of the frame, like subtitles, so they never cover the interface.
 * The app is laid out in the space above the strip: everything sized to the window height (the sidebar, the sticky
 * side panels, the drawer) is shortened by the strip's height, and scrolling keeps content clear of it.
 */
const CAPTION_BAND = 96;

async function reserveCaptionBand(page: Page): Promise<void> {
  await page.addInitScript((band: number) => {
    const install = (): void => {
      // only on the app's own pages: the title cards (setContent) have no #root and stay full screen
      if (!document.getElementById("root") || document.getElementById("demo-caption")) return;
      const b = `${band}px`;
      const style = document.createElement("style");
      style.id = "demo-caption-style";
      style.textContent = `
        html { scroll-padding-bottom: ${b}; }
        body { padding-bottom: ${b} !important; }
        .shell { min-height: calc(100dvh - ${b}) !important; }
        .sidebar { height: calc(100dvh - ${b}) !important; }
        .case-rail { max-height: calc(100dvh - var(--topbar-h) - 72px - ${b}) !important; }
        .home-inspector, .studio-preview { max-height: calc(100dvh - var(--topbar-h) - var(--s-8) - ${b}) !important; }
        .drawer, .drawer-scrim { bottom: ${b} !important; }
        #demo-caption { position: fixed; left: 0; right: 0; bottom: 0; height: ${b}; z-index: 99999; box-sizing: border-box;
          display: flex; align-items: center; justify-content: center; padding: 0 64px; text-align: center; pointer-events: none;
          background: #10243e; color: #f4f7fb; border-top: 1px solid #2a4a72; font: 600 22px/1.35 Inter, Segoe UI, sans-serif; }`;
      document.head.appendChild(style);
      const el = document.createElement("div");
      el.id = "demo-caption";
      el.setAttribute("aria-hidden", "true");
      document.body.appendChild(el);
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install);
    else install();
  }, CAPTION_BAND);
}

async function caption(page: Page, text: string, hold = 2500): Promise<void> {
  hold = Math.round(hold * 1.4); // a viewer needs time to read the caption and the screen
  await page.evaluate((t) => {
    const el = document.getElementById("demo-caption");
    if (!el) throw new Error("caption strip missing: the page is not the app");
    el.textContent = t;
  }, text);
  await page.waitForTimeout(hold);
}

async function card(page: Page, title: string, sub: string, hold = 4000): Promise<void> {
  await page.setContent(`<html><body style="margin:0;height:100vh;display:flex;flex-direction:column;justify-content:center;
    align-items:center;background:#10243e;color:#f4f7fb;font-family:Segoe UI,Arial,sans-serif;text-align:center">
    <div style="font-size:64px;font-weight:700">${title}</div>
    <div style="font-size:28px;margin-top:24px;max-width:1200px;line-height:1.5;color:#bfd3ea">${sub}</div></body></html>`);
  await page.waitForTimeout(hold);
}

test("Granite FYP-1 Final demonstration", async ({ page }) => {
  await reserveCaptionBand(page);
  await card(page, "Granite", "FYP-1 Final demonstration (F26-060). A recording of the real system running in recorded mode:<br>"
    + "saved answers of a real local model, so it runs offline and gives the same result each time.");

  await page.goto("/#/");
  await expect(page.getByRole("heading", { level: 1, name: "Inbox" })).toBeVisible();
  await caption(page, "The Inbox lists findings: completed runs whose answer is wrong.");

  await page.getByRole("link", { name: "New run" }).first().click();
  await page.getByRole("radio", { name: /Silent price discrepancy/ }).check();
  await page.getByRole("radiogroup", { name: "Execution mode" }).getByRole("radio", { name: /Recorded cassette/ }).check();
  await caption(page, "Run the five-agent Refund Desk on a real order, with a stale price injected into Order Lookup.");
  await page.getByRole("button", { name: "Run workflow" }).click();

  await expect(page.getByRole("heading", { level: 1, name: /^Run #W/ })).toBeVisible();
  await caption(page, "The run completes with no error and a polite reply. Monitoring would call it healthy.", 3500);
  await page.getByRole("tab", { name: /Checks/ }).click();
  await caption(page, "Granite's outcome check compares the refund with the shop's catalogue: it fails.", 4000);
  await page.getByRole("tab", { name: /Trace/ }).click();
  await caption(page, "Every step is recorded with what it received and what it produced. Personal data is stored as tokens such as <EMAIL_1>; "
    + "the originals sit in a separate vault that only replays read.", 4500);

  await page.getByRole("link", { name: "Investigate" }).click();
  await expect(page.getByText("Case file")).toBeVisible();
  await caption(page, "The case file ranks the suspects by following the data flow back from the symptom.", 3500);
  await caption(page, "Order Lookup's own check says what its price should be, so it can be patched. The others are tested by running them again.", 4500);

  await page.getByRole("button", { name: "Re-run test of Intake" }).click();
  await caption(page, "New for the Final: the re-run test. No check says what Intake should have produced, so Granite runs it again, fresh.", 3000);
  await expect(page.getByRole("article", { name: /Experiment on Intake:/ })).toBeVisible();
  await page.getByRole("article", { name: /Experiment on Intake:/ }).scrollIntoViewIfNeeded();
  await caption(page, "Re-running Intake fixes the outcome, but so do the controls that keep its recorded output: a later step made the difference, so Intake is not confirmed.", 6500);

  const suggestCard = page.locator(".card", { has: page.getByRole("heading", { name: "Suggest a fix" }) });
  await suggestCard.scrollIntoViewIfNeeded();
  await page.locator("#suggest-for").selectOption({ label: await page.locator("#suggest-for option", { hasText: "Intake" }).innerText() });
  await caption(page, "New for the Final: a language model can suggest a fix for a suspect that no check can correct.", 3000);
  await suggestCard.getByRole("button", { name: "Ask for a suggestion" }).click();
  await expect(suggestCard.getByText(/Suggested: change/)).toBeVisible();
  await caption(page, "The model proposes one changed field. Granite does not trust it: it is tested with the same replays and controls as any fix.", 5000);
  await suggestCard.getByRole("button", { name: "Verify this suggestion" }).click();
  const intake = page.getByRole("article", { name: /Experiment on Intake: (Refuted|Inconclusive|Confirmed)/ });
  await expect(intake).toHaveCount(2);
  const tested = intake.filter({ hasText: "With the fix" }).first();
  await tested.scrollIntoViewIfNeeded();
  const verdict = ((await tested.getAttribute("aria-label")) ?? "").split(": ")[1] ?? "";
  await caption(page, verdict === "Refuted"
    ? "Refuted: the model's suggestion did not fix the outcome in any replay. A wrong suggestion is caught, not applied."
    : `${verdict}: the replays, not the model, decide whether a suggestion counts.`, 5500);

  await page.getByRole("button", { name: "Investigate", exact: true }).click();
  await caption(page, "Investigate: test the suspects in order, 5 replays with the change and 2 controls without, until one is confirmed.", 3000);
  await expect(page.getByRole("article", { name: "Experiment on Order Lookup: Confirmed" })).toBeVisible();
  await page.getByRole("article", { name: "Experiment on Order Lookup: Confirmed" }).scrollIntoViewIfNeeded();
  const rail = page.getByRole("complementary", { name: "Case summary" });
  await expect(rail.getByText("5/5")).toBeVisible();
  await caption(page, "Confirmed: correct in 5 of 5 replays with the fix and 0 of 2 controls without it. The fix, not luck, changed the result.", 5000);

  await rail.getByRole("button", { name: "Record your decision" }).click();
  await page.getByLabel("Your name").fill("demo reviewer");
  await page.getByRole("button", { name: "Accept" }).click();
  await expect(page.getByRole("img", { name: "Evidence level V3 of V3: human-confirmed" }).first()).toBeVisible();
  await caption(page, "A person accepts the finding: level V3. Granite never closes a finding on its own.", 4000);

  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export regression test" }).click();
  await download;
  await caption(page, "Exported as a regression test: it fails while the cause is present and passes once it is fixed.", 4000);
  const pdf = page.waitForEvent("download");
  await page.getByRole("button", { name: "Report (.pdf)" }).click();
  await pdf;
  await caption(page, "The finding report can also be downloaded as a PDF, with the evidence hashes.", 3500);

  await page.getByRole("button", { name: "Apply the verified fix" }).click();
  await expect(page.getByRole("heading", { level: 1, name: /^Run #W/ })).toBeVisible();
  await caption(page, "Apply the verified fix: Granite replays the run with the confirmed correction and keeps the recovered run beside the original.", 5000);

  await page.goto("/#/new");
  await page.locator("#wf").selectOption("math_crew");
  await page.locator("#problem").selectOption({ index: 1 });
  await page.getByRole("radiogroup", { name: "Execution mode" }).getByRole("radio", { name: /Recorded cassette/ }).check();
  await caption(page, "A second workflow: Math Crew, four agents solving GSM8K word problems, with its own faults and checks.", 4000);
  await page.getByRole("button", { name: "Run workflow" }).click();
  await expect(page.getByRole("heading", { level: 1, name: /^Run / })).toBeVisible();
  await caption(page, "The same loop runs on it unchanged: record, check, rank, prove. A LangGraph version of Refund Desk runs the same way.", 5000);

  await page.goto("/#/checks");
  await expect(page.getByRole("heading", { level: 1, name: "Checks" })).toBeVisible();
  await page.getByRole("button", { name: "Edit CT-LOOKUP" }).click();
  await page.getByRole("button", { name: "Dry run" }).click();
  await expect(page.getByRole("status").filter({ hasText: /^On run_/ }).first()).toBeVisible();
  await caption(page, "Check editor: write or change a check, try it on a stored run, and save it as a new version. Old findings keep the version they used.", 5500);

  await page.goto("/#/evaluation");
  await expect(page.getByRole("heading", { level: 1, name: "Evaluation" })).toBeVisible();
  await caption(page, "Evaluation: pre-registered benchmarks against simple baselines, ties and losses included.", 4000);
  await page.mouse.wheel(0, 700);
  await caption(page, "With checks removed, Granite's ranking degrades far less than the simple baseline, and the re-run test recovers origins that have no check.", 6000);
  await page.mouse.wheel(0, 900);
  await caption(page, "Every confirmed answer can be checked against the injected step: wrong confirmations are counted too.", 5000);

  await page.goto("/#/lab");
  await expect(page.getByRole("heading", { level: 1, name: "Fault Lab" })).toBeVisible();
  await caption(page, "Fault Lab generates many runs at once: three fault types and clean runs.", 3500);
  await page.goto("/#/connections");
  await caption(page, "Connections: import runs from Arize Phoenix or Langfuse, and write the verdict back.", 3500);
  await page.getByRole("heading", { name: "Import a file" }).scrollIntoViewIfNeeded();
  await caption(page, "Or import a trace file: Granite's own format, or a log from the Who&When benchmark. Imported runs are checked and ranked at once.", 5000);

  await card(page, "Granite", "Find the failure. Prove the cause. A person decides.<br>Source and results: github.com/Shahoud867/Final-Year-Project", 4000);
});
