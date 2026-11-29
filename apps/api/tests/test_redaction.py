"""Redaction before storage (FR-SEC-01, defect D-07): stored copies carry tokens, replays still use the originals."""

from __future__ import annotations

import io
import json
import zipfile

from granite_api.models import RedactionVault
from tests.conftest import open_finding


def _db(client):
    return client.app.state.session_factory()


class TestRedaction:
    def test_stored_run_shows_tokens_not_the_customers_email(self, client, example):
        finding = open_finding(client, example)
        run = client.get(f"/api/runs/{finding['run_id']}").json()
        email = example["email"]
        assert run["task_input"]["email"] == "<EMAIL_1>"
        assert email not in json.dumps(run)
        assert email not in json.dumps(client.get(f"/api/findings/{finding['id']}").json())

    def test_the_vault_holds_the_original_and_no_endpoint_returns_it(self, client, example):
        finding = open_finding(client, example)
        with _db(client) as s:
            vault = s.get(RedactionVault, finding["run_id"])
            assert vault is not None and vault.entries["<EMAIL_1>"] == example["email"]
        paths = client.get("/openapi.json").json()["paths"]
        assert not any("vault" in p for p in paths)

    def test_checks_and_replays_still_use_the_real_values(self, client, example):
        finding = open_finding(client, example)
        run = client.get(f"/api/runs/{finding['run_id']}").json()
        policy = next(c for c in run["check_results"] if c["check_id"] == "CHK-OUT-2")
        assert policy["status"] == "pass"  # the ownership check compared the real e-mail with the shop's records
        inv = client.post(f"/api/findings/{finding['id']}/investigations", json={}).json()
        assert client.get(f"/api/investigations/{inv['investigation_id']}").json()["confirmed_step"] == "s2"

    def test_regression_export_carries_the_real_task(self, client, example):
        finding = open_finding(client, example)
        client.post(f"/api/findings/{finding['id']}/investigations", json={})
        r = client.get(f"/api/findings/{finding['id']}/regression")
        z = zipfile.ZipFile(io.BytesIO(r.content))
        case = json.loads(z.read(next(n for n in z.namelist() if n.endswith(".json"))))
        assert case["task_input"]["email"] == example["email"]

    def test_evidence_hashes_still_verify(self, client, example):
        finding = open_finding(client, example)
        detail = client.get(f"/api/findings/{finding['id']}").json()
        for ev in detail["evidence"]:
            full = client.get(f"/api/evidence/{ev['id']}").json()
            assert full["hash_valid"] is True and example["email"] not in json.dumps(full)

    def test_can_be_switched_off(self, make_client, example):
        client = make_client(redact=False)
        finding = open_finding(client, example)
        run = client.get(f"/api/runs/{finding['run_id']}").json()
        assert run["task_input"]["email"] == example["email"]
