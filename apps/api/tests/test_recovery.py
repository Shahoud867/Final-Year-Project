"""Fix suggestion (F15) and recovered run (F16)."""

from __future__ import annotations

import json

from granite_core.llm import Completion

from tests.conftest import hypothesis_for, open_finding


class Suggests:
    def __init__(self, answer: dict) -> None:
        self.answer = answer

    def complete(self, request):  # noqa: ANN001, ANN201
        return Completion(text=json.dumps(self.answer), model="scripted", provider="t", tokens_in=1, tokens_out=1,
                          latency_ms=1, recorded=False)


def _patch_model(monkeypatch, answer):
    from granite_api.services import recovery

    monkeypatch.setattr(recovery, "build_provider", lambda *a, **k: Suggests(answer))


class TestSuggestion:
    def test_a_wrong_suggestion_is_refuted_by_the_replays(self, client, example, monkeypatch):
        finding = open_finding(client, example)
        writer = hypothesis_for(finding, "s5")
        _patch_model(monkeypatch, {"field": "message", "value": "Your refund of $662.23 is on its way.",
                                   "reason": "state the catalogue total"})
        r = client.post(f"/api/hypotheses/{writer['id']}/suggestions", json={})
        assert r.status_code == 200, r.text
        s = r.json()
        assert s["field"] == "message" and s["step_id"] == "s5"
        after = client.get(f"/api/findings/{finding['id']}").json()
        assert any(e["type"] == "llm_opinion" for e in after["evidence"])
        exp = client.post(f"/api/hypotheses/{writer['id']}/experiments", json={"suggestion": s})
        assert exp.status_code == 202, exp.text
        got = client.get(f"/api/experiments/{exp.json()['experiment_id']}").json()
        # The new message contradicts the amount the Calculator computed (CT-WRITER now fails): VR-1 refutes it.
        assert got["intervention"]["source"] == "suggestion" and got["verdict"] == "refuted"

    def test_a_right_suggestion_at_the_origin_is_confirmed(self, client, example, monkeypatch):
        finding = open_finding(client, example)
        lookup = hypothesis_for(finding, "s2")
        correct = next(e for e in lookup["evidence"] if e.get("check_id") == "CT-LOOKUP")["expected"]
        check = next(c["check"] for c in client.get("/api/workflows/refund_desk/checks").json()["checks"]
                     if c["check"]["id"] == "CT-LOOKUP")
        client.post("/api/workflows/refund_desk/checks", json={"check": {**check, "enabled": False}})  # no check now
        _patch_model(monkeypatch, {"field": "items", "value": correct, "reason": "use the catalogue price"})
        s = client.post(f"/api/hypotheses/{lookup['id']}/suggestions", json={}).json()
        exp = client.post(f"/api/hypotheses/{lookup['id']}/experiments", json={"suggestion": s}).json()
        got = client.get(f"/api/experiments/{exp['experiment_id']}").json()
        assert got["intervention"]["source"] == "suggestion" and got["verdict"] == "confirmed"

    def test_refused_when_a_check_already_names_the_value(self, client, example, monkeypatch):
        finding = open_finding(client, example)
        _patch_model(monkeypatch, {"field": "items", "value": []})
        r = client.post(f"/api/hypotheses/{hypothesis_for(finding, 's2')['id']}/suggestions", json={})
        assert r.status_code == 409 and "CT-LOOKUP" in r.json()["detail"]

    def test_an_unusable_answer_is_reported_not_replayed(self, client, example, monkeypatch):
        finding = open_finding(client, example)
        _patch_model(monkeypatch, {"field": "nope", "value": 1})
        r = client.post(f"/api/hypotheses/{hypothesis_for(finding, 's5')['id']}/suggestions", json={})
        assert r.status_code == 422

    def test_a_suggestion_for_a_field_the_step_lacks_is_refused(self, client, example):
        finding = open_finding(client, example)
        r = client.post(f"/api/hypotheses/{hypothesis_for(finding, 's5')['id']}/experiments",
                        json={"suggestion": {"field": "nope", "value": 1}})
        assert r.status_code == 422


class TestRecoveredRun:
    def test_applying_the_confirmed_fix_gives_a_run_that_passes(self, client, example):
        finding = open_finding(client, example)
        assert client.post(f"/api/findings/{finding['id']}/recovery").status_code == 409  # nothing confirmed yet
        client.post(f"/api/findings/{finding['id']}/investigations", json={})
        r = client.post(f"/api/findings/{finding['id']}/recovery")
        assert r.status_code == 201, r.text
        body = r.json()
        assert body["status"] == "completed" and body["outcome_checks_failed"] == 0
        run = client.get(f"/api/runs/{body['run_id']}").json()
        assert run["findings"] == [] and "662.23" in json.dumps(run["trace"]["run"]["final_output"])
        again = client.post(f"/api/findings/{finding['id']}/recovery").json()
        assert again["run_id"] == body["run_id"]
        detail = client.get(f"/api/findings/{finding['id']}").json()
        assert detail["recovered_run_id"] == body["run_id"] and detail["can_recover"] is True
