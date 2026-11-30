import { FlaskConical, History, ListChecks, Save } from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";
import { ApiError, api } from "../api";
import { Badge, Card, Chip, Empty, ErrorBox, Field, Loading, Notice, PageHeader, describe } from "../components/ui";
import { when } from "../format";
import { useLoad } from "../hooks";
import type { CheckVersionRow, DryRun, EditableCheck } from "../types";

const BLANK: EditableCheck = { id: "", name: "", scope: "step", step: "", expression: "", severity: "high", enabled: true, type: "assert" };

/**
 * Check editor (F3): change a check, try it on a stored run, save it as a new version. The newest version applies to
 * runs, replays and investigations started after it is saved; results already stored keep their version.
 */
export function Checks() {
  const workflows = useLoad(() => api.workflows(), []);
  const [workflow, setWorkflow] = useState("refund_desk");
  const list = useLoad(() => api.checks(workflow), [workflow]);
  const runs = useLoad(() => api.runs({ limit: 50 }), []);
  const [draft, setDraft] = useState<EditableCheck>(BLANK);
  const [note, setNote] = useState("");
  const [runId, setRunId] = useState("");
  const [dry, setDry] = useState<DryRun | null>(null);
  const [history, setHistory] = useState<CheckVersionRow[] | null>(null);
  const [error, setError] = useState("");
  const [fields, setFields] = useState<Record<string, string>>({});
  const [saved, setSaved] = useState("");
  const [busy, setBusy] = useState(false);
  const ofWorkflow = (runs.data ?? []).filter((r) => r.workflow_key === workflow && r.status === "completed");

  const target = ofWorkflow.some((r) => r.id === runId) ? runId : ofWorkflow[0]?.id ?? "";
  function chooseWorkflow(key: string) {
    setWorkflow(key); setDraft(BLANK); setDry(null); setHistory(null); setSaved(""); setRunId("");
  }

  function pick(c: EditableCheck) {
    setDraft({ ...BLANK, ...c }); setDry(null); setSaved(""); setError(""); setFields({});
    api.checkVersions(workflow, c.id).then(setHistory).catch(() => setHistory(null));
  }
  const set = (k: keyof EditableCheck) => (e: { target: { value: string } }) => setDraft({ ...draft, [k]: e.target.value });
  const fail = (e: unknown) => {
    setError(e instanceof ApiError ? e.message : "Something went wrong.");
    setFields(e instanceof ApiError ? Object.fromEntries(Object.entries(e.fields).map(([k, v]) => [k.replace(/^check\./, ""), v])) : {});
  };

  async function tryIt() {
    setBusy(true); setError(""); setDry(null);
    try { setDry(await api.dryRunCheck(workflow, draft, target)); } catch (e) { fail(e); }
    setBusy(false);
  }
  async function save(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setError(""); setSaved("");
    try {
      const r = await api.saveCheck(workflow, draft, note);
      setSaved(`Saved ${r.check_id} as version ${r.version}. New runs and replays use it from now on.`);
      setNote(""); list.reload();
      setHistory(await api.checkVersions(workflow, r.check_id));
    } catch (err) { fail(err); }
    setBusy(false);
  }

  const steps = list.data?.steps ?? [];
  return (
    <div className="page">
      <PageHeader title="Checks" sub="Write or change a check, try it on a stored run, save it as a new version." />
      <div className="row">
        <label htmlFor="check-wf" className="small">Workflow</label>
        <select id="check-wf" value={workflow} onChange={(e) => chooseWorkflow(e.target.value)}>
          {(workflows.data ?? []).map((w) => <option key={w.key} value={w.key}>{w.title}</option>)}
        </select>
      </div>
      <div className="grid-2">
        <Card title="Checks in force" icon={ListChecks} sub="newest version of each">
          {list.loading ? <Loading /> : <ErrorBox message={list.error} onRetry={list.reload} />}
          {list.data && list.data.checks.length === 0 ? <Empty title="No checks">This workflow has no checks yet.</Empty> : null}
          <ul className="plain stack">
            {list.data?.checks.map(({ check, origin }) => (
              <li key={check.id}>
                <button type="button" className="btn ghost sm" onClick={() => pick(check)} aria-label={`Edit ${check.id}`}>
                  <span className="mono">{check.id}</span>
                </button>
                <span className="small">{check.name}</span>{" "}
                <Chip>{check.scope} · {check.step}</Chip>{" "}
                <Chip tone={origin === "editor" ? "replay" : "neutral"}>{origin === "editor" ? `edited, v${check.version}` : "in code"}</Chip>
                {check.enabled === false ? <> <Badge value="off" text="switched off" tone="warn" /></> : null}
              </li>
            ))}
          </ul>
          <button type="button" className="btn sm" onClick={() => { setDraft({ ...BLANK, step: steps[0]?.id ?? "" }); setHistory(null); }}>New check</button>
        </Card>

        <form onSubmit={save} noValidate>
          <Card title={draft.id ? `Edit ${draft.id}` : "New check"} icon={Save}>
            <div className="grid-2">
              <Field id="ck-id" label="Id" required error={fields.id}><input id="ck-id" className="mono" value={draft.id} onChange={set("id")} {...describe("ck-id", { error: fields.id })} /></Field>
              <Field id="ck-name" label="Name" required error={fields.name}><input id="ck-name" value={draft.name} onChange={set("name")} {...describe("ck-name", { error: fields.name })} /></Field>
              <Field id="ck-scope" label="Scope" hint="An outcome check opens a finding when it fails.">
                <select id="ck-scope" value={draft.scope} onChange={set("scope")} aria-describedby="ck-scope-hint"><option value="step">step</option><option value="outcome">outcome</option></select>
              </Field>
              <Field id="ck-step" label="Step">
                <select id="ck-step" value={draft.step} onChange={set("step")}>
                  <option value="" disabled>Choose…</option>
                  {steps.map((s) => <option key={s.id} value={s.id}>{s.id} · {s.agent}</option>)}
                </select>
              </Field>
            </div>
            <Field id="ck-expr" label="Expression" required error={fields.expression}
                   hint={`Steps by id (s2.items), task.<field>, functions such as approx, sum, pluck, number_in; truth: ${(list.data?.truth_functions ?? []).join(", ") || "none"}.`}>
              <textarea id="ck-expr" className="mono" rows={3} value={draft.expression} onChange={set("expression")} {...describe("ck-expr", { hint: true, error: fields.expression })} />
            </Field>
            <div className="row">
              <label className="small"><input type="checkbox" checked={draft.enabled !== false} onChange={(e) => setDraft({ ...draft, enabled: e.target.checked })} /> Switched on</label>
              <label className="small" htmlFor="ck-sev">Severity</label>
              <select id="ck-sev" value={draft.severity ?? "high"} onChange={set("severity")}>{["low", "medium", "high", "critical"].map((s) => <option key={s}>{s}</option>)}</select>
            </div>
            <Field id="ck-note" label="Why this change" hint="Kept with the version."><input id="ck-note" value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} /></Field>
            <div className="row">
              <label htmlFor="ck-run" className="small">Try it on</label>
              <select id="ck-run" value={target} onChange={(e) => setRunId(e.target.value)}>
                {ofWorkflow.length === 0 ? <option value="">No finished run of this workflow</option> : null}
                {ofWorkflow.map((r) => <option key={r.id} value={r.id}>{r.id}{r.fault_type ? ` · ${r.fault_type}` : " · clean"}</option>)}
              </select>
              <button type="button" className="btn sm" onClick={tryIt} disabled={busy || !target}><FlaskConical size={13} aria-hidden="true" />Dry run</button>
              <button type="submit" className="btn primary sm" disabled={busy}><Save size={13} aria-hidden="true" />Save as new version</button>
            </div>
            {dry ? (
              <Notice tone={dry.status === "pass" ? "ok" : dry.status === "fail" ? "bad" : "warn"} title={`On ${target}: ${dry.status}`} role="status">
                {dry.message} {dry.observed !== null && dry.observed !== undefined ? <>Observed <span className="mono">{JSON.stringify(dry.observed)}</span>, expected <span className="mono">{JSON.stringify(dry.expected)}</span>.</> : null}
              </Notice>
            ) : null}
            {saved ? <Notice tone="ok" title="Saved" role="status">{saved}</Notice> : null}
            <ErrorBox message={error} />
          </Card>
        </form>
      </div>
      {history ? (
        <Card title="Versions" icon={History} sub="newest first; version 0 is the one in code">
          <ol className="plain stack">
            {history.map((v) => (
              <li key={v.version} className="small">
                <strong>v{v.version}</strong> {v.author} {v.created_at ? when(v.created_at) : ""} {v.note ? `· ${v.note}` : ""}
                <div className="mono dim wrap-any">{v.check.expression}{v.check.enabled === false ? " (switched off)" : ""}</div>
              </li>
            ))}
          </ol>
        </Card>
      ) : null}
    </div>
  );
}
