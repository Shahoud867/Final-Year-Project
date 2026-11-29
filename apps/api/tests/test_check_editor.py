"""Check editor (F3): versioned checks, validation, dry runs, and that saved versions apply to new runs."""

from __future__ import annotations

from tests.conftest import start_run

LOOKUP = {"id": "CT-LOOKUP", "name": "Lookup prices match the catalogue", "type": "truth", "scope": "step",
          "step": "s2", "severity": "high", "expression": "s2.items == truth.catalog_items(s2.items)"}


class TestCheckEditor:
    def test_lists_code_checks_steps_and_truth_functions(self, client):
        body = client.get("/api/workflows/refund_desk/checks").json()
        ids = [c["check"]["id"] for c in body["checks"]]
        assert "CHK-OUT-1" in ids and all(c["origin"] == "code" for c in body["checks"])
        assert [s["id"] for s in body["steps"]] == ["s1", "s2", "s3", "s4", "s5"]
        assert "catalog_items" in body["truth_functions"]

    def test_saving_makes_a_new_version_after_the_code_one(self, client):
        r = client.post("/api/workflows/refund_desk/checks", json={"check": {**LOOKUP, "severity": "medium"},
                                                                    "author": "noor", "note": "lower severity"})
        assert r.status_code == 201, r.text
        assert r.json()["version"] == 3  # code has version 2
        again = client.post("/api/workflows/refund_desk/checks", json={"check": LOOKUP})
        assert again.json()["version"] == 4
        listed = client.get("/api/workflows/refund_desk/checks").json()["checks"]
        mine = next(c for c in listed if c["check"]["id"] == "CT-LOOKUP")
        assert mine["origin"] == "editor" and mine["check"]["version"] == 4
        history = client.get("/api/workflows/refund_desk/checks/CT-LOOKUP/versions").json()
        assert [h["version"] for h in history] == [4, 3, 0] and history[1]["author"] == "noor"

    def test_a_new_check_applies_to_the_next_run(self, client, example):
        new = {"id": "CT-NEW", "name": "Refund is not negative", "scope": "step", "step": "s4",
               "expression": "s4.refund_amount >= 0"}
        assert client.post("/api/workflows/refund_desk/checks", json={"check": new}).status_code == 201
        run = start_run(client, example)["run"]
        assert any(c["check_id"] == "CT-NEW" and c["status"] == "pass" for c in run["check_results"])

    def test_switching_a_check_off_removes_it_from_new_runs(self, client, example):
        off = {**LOOKUP, "enabled": False}
        client.post("/api/workflows/refund_desk/checks", json={"check": off})
        run = start_run(client, example, "stale_price")["run"]
        assert all(c["check_id"] != "CT-LOOKUP" for c in run["check_results"])

    def test_dry_run_evaluates_on_a_stored_run_without_saving(self, client, example):
        run = start_run(client, example, "stale_price")["run"]
        r = client.post("/api/workflows/refund_desk/checks/dry-run", json={"check": LOOKUP, "run_id": run["id"]})
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "fail"
        assert all(c["origin"] == "code" for c in client.get("/api/workflows/refund_desk/checks").json()["checks"])

    def test_refuses_bad_expressions_steps_names_and_truth_functions(self, client):
        cases = [({"expression": "__import__('os')"}, "Invalid expression"), ({"step": "s9"}, "Unknown step"),
                 ({"expression": "truth.nope(s2.items)"}, "Unknown truth function"),
                 ({"expression": "s7.x == 1"}, "Unknown name"), ({"scope": "everything"}, "Invalid check")]
        for change, title in cases:
            r = client.post("/api/workflows/refund_desk/checks", json={"check": {**LOOKUP, **change}})
            assert r.status_code == 422 and r.json()["title"] == title, (change, r.text)

    def test_imported_workflows_and_unknown_checks(self, client):
        r = client.post("/api/workflows/whowhen/checks", json={"check": {**LOOKUP}})
        assert r.status_code == 409
        assert client.get("/api/workflows/refund_desk/checks/NOPE/versions").status_code == 404
