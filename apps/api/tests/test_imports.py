"""Trace import from a file (F10): Granite Trace v1 and Who&When logs."""

from __future__ import annotations

import json
from pathlib import Path

from tests.conftest import start_run

WHOWHEN = Path(__file__).resolve().parents[3] / "packages" / "granite_connectors" / "tests" / "data" / "whowhen_algorithm_1.json"


class TestGraniteTraceImport:
    def test_a_refund_desk_trace_is_checked_ranked_and_patch_verifiable(self, client, example):
        original = start_run(client, example, "stale_price")["run"]
        r = client.post("/api/imports", json={"format": "granite", "document": original["trace"]})
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["workflow"] == "refund_desk" and body["replayable"] is True and len(body["findings"]) == 1
        run = client.get(f"/api/runs/{body['run_id']}").json()
        assert run["llm_mode"] == "imported"
        finding = client.get(f"/api/findings/{body['findings'][0]}").json()
        assert finding["hypotheses"][0]["step_id"] == "s2"

    def test_an_unknown_workflow_is_stored_with_the_checks_sent_along(self, client):
        trace = {"run": {"workflow": "my_agents", "task_input": {"x": 2}},
                 "steps": [{"step_id": "a", "agent": "Adder", "kind": "llm", "outputs": {"y": 5}, "reads": ["task.x"]},
                           {"step_id": "b", "agent": "Writer", "kind": "llm", "outputs": {"text": "5"},
                            "reads": ["a.y"]}]}
        checks = [{"id": "OUT", "name": "y is x + 2", "scope": "outcome", "step": "b", "expression": "a.y == task.x + 2"},
                  {"id": "ADD", "name": "adder adds two", "scope": "step", "step": "a",
                   "expression": "a.y == task.x + 2"}]
        r = client.post("/api/imports", json={"document": trace, "checks": checks})
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["workflow"] == "imported" and body["replayable"] is False and len(body["findings"]) == 1
        finding = client.get(f"/api/findings/{body['findings'][0]}").json()
        assert finding["hypotheses"][0]["step_id"] == "a"
        hyp = finding["hypotheses"][0]["id"]
        assert client.post(f"/api/hypotheses/{hyp}/experiments", json={}).status_code == 422  # nothing can be replayed

    def test_an_invalid_trace_is_refused_field_by_field(self, client):
        r = client.post("/api/imports", json={"document": {"run": {"workflow": "x"}, "steps": [
            {"step_id": "a", "agent": "A", "kind": "llm", "reads": ["z.q"]}]}})
        assert r.status_code == 422 and "not a valid Granite Trace" in r.json()["detail"]

    def test_a_refund_desk_trace_missing_steps_is_refused(self, client, example):
        original = start_run(client, example)["run"]
        doc = original["trace"]
        doc["steps"] = doc["steps"][:2]
        r = client.post("/api/imports", json={"document": doc})
        assert r.status_code == 422 and "lacks step" in r.json()["detail"]

    def test_imported_only_workflows_cannot_be_run_or_listed(self, client):
        assert all(w["key"] not in ("imported", "whowhen") for w in client.get("/api/workflows").json())
        r = client.post("/api/runs", json={"workflow": "whowhen", "task_input": {"question": "q"}})
        assert r.status_code == 422


class TestWhoWhenImport:
    def test_a_log_opens_a_finding_and_keeps_the_label_as_ground_truth(self, client):
        record = json.loads(WHOWHEN.read_text(encoding="utf-8"))
        r = client.post("/api/imports", json={"format": "whowhen", "document": record, "source": "Algorithm-Generated"})
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["workflow"] == "whowhen" and len(body["findings"]) == 1 and body["steps"] == len(record["history"])
        run = client.get(f"/api/runs/{body['run_id']}").json()
        assert run["injected_fault"]["target_step"] == f"m{int(record['mistake_step'])}"
        finding = client.get(f"/api/findings/{body['findings'][0]}").json()
        assert record["mistake_reason"] not in json.dumps(finding)  # the analysis never saw the label

    def test_a_file_that_is_not_a_log_is_refused(self, client):
        r = client.post("/api/imports", json={"format": "whowhen", "document": {"history": []}})
        assert r.status_code == 422


class TestLangGraphWorkflow:
    def test_refund_desk_on_langgraph_runs_and_its_fault_is_confirmed(self, client, example):
        r = client.post("/api/runs", json={"workflow": "refund_desk_langgraph", "task_input": example,
                                          "fault": "stale_price"})
        assert r.status_code == 202, r.text
        run = client.get(f"/api/runs/{r.json()['run_id']}").json()
        assert run["status"] == "completed" and len(run["findings"]) == 1
        inv = client.post(f"/api/findings/{run['findings'][0]['id']}/investigations", json={}).json()
        assert client.get(f"/api/investigations/{inv['investigation_id']}").json()["confirmed_step"] == "s2"


class TestMathCrewWorkflow:
    def test_listed_with_examples_and_its_faults(self, client):
        wf = {w["key"]: w for w in client.get("/api/workflows").json()}
        assert wf["math_crew"]["faults"] == ["calculator_drift", "handoff_drift", "wrong_operator"]
        ex = client.get("/api/workflows/math_crew/examples").json()
        assert ex[0]["problem_id"] == "gsm8k-test-0000"

    def test_refuses_a_problem_outside_the_snapshot(self, client):
        r = client.post("/api/runs", json={"workflow": "math_crew", "task_input": {"problem_id": "gsm8k-test-9999"}})
        assert r.status_code == 422


def test_math_crew_fault_lab_batch_picks_tasks_by_problem_id(client):
    r = client.post("/api/batches", json={"workflow": "math_crew", "faults": ["calculator_drift"],
                                         "task_ids": ["gsm8k-test-0000"], "mode": "recorded"})
    assert r.status_code == 202, r.text
    batch = client.get(f"/api/batches/{r.json()['batch_id']}").json()
    assert batch["task_count"] == 1 and len(batch["runs"]) == 1


def test_a_finding_whose_top_suspect_has_no_patch_can_still_be_investigated_by_re_running(client):
    # Math Crew's plan check names no corrected value, so the Planner can only be tested by re-running it (ADR-013).
    # Before 2026-12-05 such a finding was closed to verification as soon as it opened.
    r = client.post("/api/runs", json={"workflow": "math_crew", "task_input": {"problem_id": "gsm8k-test-0003"},
                                      "fault": "wrong_operator", "mode": "recorded"})
    run = client.get(f"/api/runs/{r.json()['run_id']}").json()
    finding = client.get(f"/api/findings/{run['findings'][0]['id']}").json()
    assert finding["hypotheses"][0]["step_id"] == "s2" and finding["hypotheses"][0]["verify_method"] == "reexecute"
    assert "verify" in finding["allowed_actions"]
