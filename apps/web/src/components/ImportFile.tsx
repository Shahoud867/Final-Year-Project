import { FileUp } from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";
import { ApiError, api } from "../api";
import type { FileImportResult } from "../types";
import { Card, ErrorBox, Field, Notice, Segmented, describe } from "./ui";

type Format = "granite" | "whowhen";
const MAX_BYTES = 4_000_000;

/**
 * Import a trace from a file (F10): a Granite Trace v1 document, or a Who&When failure log. The trace is checked and
 * its suspects are ranked at once; only a trace of a workflow Granite can run can also be replayed.
 */
export function ImportFile() {
  const [format, setFormat] = useState<Format>("granite");
  const [file, setFile] = useState<File | null>(null);
  const [checks, setChecks] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<FileImportResult | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(""); setResult(null);
    if (!file) { setError("Choose a JSON file first."); return; }
    if (file.size > MAX_BYTES) { setError("The file is larger than 4 MB."); return; }
    let document: unknown;
    let extra: unknown[] = [];
    try { document = JSON.parse(await file.text()); } catch { setError("The file is not valid JSON."); return; }
    if (checks.trim()) {
      try {
        const parsed: unknown = JSON.parse(checks);
        if (!Array.isArray(parsed)) throw new Error("not a list");
        extra = parsed;
      } catch { setError("The checks must be a JSON list of check objects."); return; }
    }
    setBusy(true);
    try { setResult(await api.importFile({ format, document, checks: extra, source: file.name })); }
    catch (err) { setError(err instanceof ApiError ? err.message : "The file could not be imported."); }
    setBusy(false);
  }

  return (
    <Card title="Import a file" icon={FileUp} sub="a trace from your own system, or a Who&When log">
      <form className="stack" onSubmit={submit} noValidate>
        <Segmented name="import-format" label="File format" value={format} onChange={setFormat}
                   options={[{ value: "granite", label: "Granite Trace v1" }, { value: "whowhen", label: "Who&When log" }]} />
        <Field id="import-file" label="JSON file" hint={format === "granite"
          ? "A trace of refund_desk or math_crew gets that workflow's checks and can be replayed; any other trace gets only the checks you add below."
          : "One log of the Who&When benchmark. Its labels are kept apart and never shown to the analysis."}>
          <input id="import-file" type="file" accept="application/json,.json" onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                 {...describe("import-file", { hint: true })} />
        </Field>
        {format === "granite" ? (
          <Field id="import-checks" label="Checks to apply (optional)" hint='A JSON list, e.g. [{"id": "OUT", "name": "...", "scope": "outcome", "step": "b", "expression": "b.total > 0"}]'>
            <textarea id="import-checks" className="mono" rows={3} value={checks} onChange={(e) => setChecks(e.target.value)} {...describe("import-checks", { hint: true })} />
          </Field>
        ) : null}
        <div className="row"><button type="submit" className="btn primary sm" disabled={busy}>{busy ? "Importing…" : "Import"}</button></div>
      </form>
      {result ? (
        <Notice tone={result.findings.length ? "warn" : "ok"} title={`Imported ${result.steps} steps as ${result.workflow}`} role="status">
          {result.findings.length ? `${result.findings.length} finding(s) opened. ` : "No check failed. "}
          {result.replayable ? "Its suspects can be verified by replay. " : "Granite cannot run this workflow, so suspects are ranked but not replayed. "}
          <a href={`#/runs/${result.run_id}`}>Open the run</a>
          {result.findings[0] ? <> · <a href={`#/findings/${result.findings[0]}`}>Open the finding</a></> : null}
        </Notice>
      ) : null}
      <ErrorBox message={error} />
    </Card>
  );
}
