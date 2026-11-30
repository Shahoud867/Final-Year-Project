/** Planned FYP-1 scope added after the Final: file import (F10), check editor (F3), PDF report (F8), fix suggestion (F15),
 *  recovered run (F16) and the workflow choice (Math Crew, Refund Desk on LangGraph). */
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ApplyFix, SuggestFix } from "../src/components/FixTools";
import { ImportFile } from "../src/components/ImportFile";
import { Checks } from "../src/pages/Checks";
import { finding, mockApi } from "./helpers";

const CHECKS = {
  workflow: "refund_desk",
  checks: [{ check: { id: "CT-LOOKUP", name: "Lookup prices match", scope: "step", step: "s2", expression: "s2.items == truth.catalog_items(s2.items)", version: 2 }, origin: "code", in_code: true }],
  steps: [{ id: "s1", agent: "Intake" }, { id: "s2", agent: "Order Lookup" }],
  truth_functions: ["catalog_items"],
};
const WORKFLOWS = [{ key: "refund_desk", title: "Refund Desk", description: "", faults: [], steps: [], checks: [] }];
const RUNS = [{ id: "run_a", workflow_key: "refund_desk", status: "completed", llm_mode: "recorded", model: "m", seed: 1, fault_type: "stale_price" }];

describe("check editor", () => {
  it("dry-runs an edited check on a stored run, then saves it as a new version", async () => {
    const calls = mockApi({
      "GET /workflows/refund_desk/checks/CT-LOOKUP/versions": () => [{ version: 3, check: CHECKS.checks[0]!.check, author: "analyst", note: "lower", created_at: "2026-12-05T10:00:00Z" }],
      "GET /workflows/refund_desk/checks": () => CHECKS,
      "GET /workflows": () => WORKFLOWS,
      "GET /runs": () => RUNS,
      "POST /workflows/refund_desk/checks/dry-run": () => ({ check_id: "CT-LOOKUP", status: "fail", observed: 1, expected: 2, message: "prices differ" }),
      "POST /workflows/refund_desk/checks": () => ({ check_id: "CT-LOOKUP", version: 3 }),
    });
    render(<Checks />);
    await userEvent.click(await screen.findByRole("button", { name: "Edit CT-LOOKUP" }));
    expect(screen.getByLabelText(/Expression/)).toHaveValue("s2.items == truth.catalog_items(s2.items)");
    await waitFor(() => expect(screen.getByLabelText("Try it on")).toHaveValue("run_a"));
    await userEvent.click(screen.getByRole("button", { name: /Dry run/ }));
    expect(await screen.findByText(/On run_a: fail/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Save as new version/ }));
    expect(await screen.findByText(/Saved CT-LOOKUP as version 3/)).toBeInTheDocument();
    const saved = calls.find((c) => c.init?.method === "POST" && c.url === "/api/workflows/refund_desk/checks");
    expect(JSON.parse(String(saved?.init?.body)).check.id).toBe("CT-LOOKUP");
  });
});

describe("file import", () => {
  it("imports a Who&When log and links to the run and finding it opened", async () => {
    const calls = mockApi({ "POST /imports": () => ({ run_id: "run_ww", workflow: "whowhen", steps: 6, findings: ["fnd_ww"], replayable: false }) });
    render(<ImportFile />);
    await userEvent.click(screen.getByRole("radio", { name: "Who&When log" }));
    const file = new File([JSON.stringify({ history: [{ content: "q", role: "human" }], question: "q", mistake_agent: "a", mistake_step: "0" })], "1.json", { type: "application/json" });
    fireEvent.change(screen.getByLabelText("JSON file"), { target: { files: [file] } });
    await userEvent.click(screen.getByRole("button", { name: "Import" }));
    expect(await screen.findByText(/Imported 6 steps as whowhen/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open the finding" })).toHaveAttribute("href", "#/findings/fnd_ww");
    expect(JSON.parse(String(calls[0]?.init?.body)).format).toBe("whowhen");
  });

  it("refuses a file that is not JSON before sending it", async () => {
    const calls = mockApi({});
    render(<ImportFile />);
    fireEvent.change(screen.getByLabelText("JSON file"), { target: { files: [new File(["not json"], "x.json")] } });
    await userEvent.click(screen.getByRole("button", { name: "Import" }));
    expect(await screen.findByText("The file is not valid JSON.")).toBeInTheDocument();
    expect(calls).toHaveLength(0);
  });
});

describe("fix suggestion and recovered run", () => {
  it("shows the model's suggestion and verifies it with replays", async () => {
    const calls = mockApi({
      "POST /hypotheses/hyp_1/suggestions": () => ({ step_id: "s2", field: "items", value: [1], reason: "use the catalogue", model: "llama", mode: "recorded", hypothesis_id: "hyp_1" }),
      "POST /hypotheses/hyp_1/experiments": () => ({ job_id: "job_1", experiment_id: "exp_1" }),
      "GET /jobs/job_1": () => ({ id: "job_1", status: "succeeded", progress_done: 7, progress_total: 7, message: "done" }),
    });
    const done = vi.fn();
    render(<SuggestFix f={finding()} onDone={done} />);
    await userEvent.click(screen.getByRole("button", { name: /Ask for a suggestion/ }));
    expect(await screen.findByText("Suggested: change items")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Verify this suggestion/ }));
    await waitFor(() => expect(done).toHaveBeenCalled());
    const body = JSON.parse(String(calls.find((c) => c.url.endsWith("/experiments"))?.init?.body));
    expect(body.suggestion).toEqual({ field: "items", value: [1], reason: "use the catalogue" });
  });

  it("offers to apply the fix only after a confirmation, and links to the recovered run", () => {
    const { rerender } = render(<ApplyFix f={finding({ can_recover: false })} onDone={() => undefined} />);
    expect(screen.getByRole("button", { name: /Apply the verified fix/ })).toBeDisabled();
    rerender(<ApplyFix f={finding({ can_recover: true, recovered_run_id: "run_rec" })} onDone={() => undefined} />);
    expect(screen.getByRole("link", { name: /Open the recovered run/ })).toHaveAttribute("href", "#/runs/run_rec");
  });
});

it("lists the suspects a suggestion could be made for", () => {
  mockApi({});
  render(<SuggestFix f={finding()} onDone={() => undefined} />);
  expect(within(screen.getByLabelText("Suspect")).getAllByRole("option").map((o) => o.textContent)).toEqual(["1. Order Lookup (s2)", "2. Policy (s3)"]);
});
