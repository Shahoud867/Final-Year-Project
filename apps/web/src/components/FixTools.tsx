import { Lightbulb, PlayCircle, RotateCcw, Wand2 } from "lucide-react";
import { useState } from "react";
import { ApiError, api, waitForJob } from "../api";
import type { FindingDetail, Suggestion } from "../types";
import { Card, Chip, ErrorBox, JsonView, Notice } from "./ui";

const message = (e: unknown, fallback: string) => (e instanceof ApiError ? e.message : fallback);

/**
 * Fix suggestion (F15): for a suspect no check can correct, ask the model for one corrected output field, then verify
 * it with the same replays and controls as any other correction. The model proposes; rule VR-1 decides.
 */
export function SuggestFix({ f, onDone }: { f: FindingDetail; onDone: () => void }) {
  const candidates = f.hypotheses.filter((h) => h.status !== "confirmed");
  const [hypId, setHypId] = useState(candidates[0]?.id ?? "");
  const [suggestion, setSuggestion] = useState<Suggestion | null>(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const open = f.allowed_actions.includes("verify");
  if (candidates.length === 0) return null;

  async function ask() {
    setBusy("asking"); setError(""); setSuggestion(null);
    try { setSuggestion(await api.suggest(hypId)); } catch (e) { setError(message(e, "No suggestion could be made.")); }
    setBusy("");
  }
  async function verify() {
    if (!suggestion) return;
    setBusy("verifying"); setError("");
    try {
      const { job_id } = await api.verifySuggestion(hypId, suggestion);
      await waitForJob(job_id);
      setSuggestion(null);
      onDone();
    } catch (e) { setError(message(e, "The suggestion could not be verified.")); }
    setBusy("");
  }
  return (
    <Card title="Suggest a fix" icon={Lightbulb} sub="a model proposes one change; replays with controls decide">
      <p className="small muted">For a suspect whose checks do not say what its output should have been. The suggestion is
        never trusted on its own: verifying it runs 5 replays with it and 2 controls without it, under rule VR-1.</p>
      <div className="row">
        <label className="small" htmlFor="suggest-for">Suspect</label>
        <select id="suggest-for" value={hypId} onChange={(e) => { setHypId(e.target.value); setSuggestion(null); }} disabled={!!busy}>
          {candidates.map((h) => <option key={h.id} value={h.id}>{h.rank}. {h.agent} ({h.step_id})</option>)}
        </select>
        <button type="button" className="btn sm" onClick={ask} disabled={!!busy || !open}>
          <Wand2 size={13} aria-hidden="true" />{busy === "asking" ? "Asking the model…" : "Ask for a suggestion"}
        </button>
      </div>
      {!open ? <p className="small dim">Verification is closed for this finding.</p> : null}
      {suggestion ? (
        <div className="stack" aria-live="polite">
          <Notice tone="warn" title={`Suggested: change ${suggestion.field}`}>
            {suggestion.reason || "No reason given."} <Chip>{suggestion.model}</Chip>
          </Notice>
          <JsonView value={{ [suggestion.field]: suggestion.value }} label="Suggested value" maxHeight={180} />
          <button type="button" className="btn primary sm" onClick={verify} disabled={!!busy}>
            <PlayCircle size={13} aria-hidden="true" />{busy === "verifying" ? "Replaying…" : "Verify this suggestion"}
          </button>
        </div>
      ) : null}
      <ErrorBox message={error} />
    </Card>
  );
}

/** Recovered run (F16): apply the confirmed correction and open the run that should have happened. */
export function ApplyFix({ f, onDone }: { f: FindingDetail; onDone: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  if (f.recovered_run_id) {
    return <a className="btn sm" href={`#/runs/${f.recovered_run_id}`}><RotateCcw size={13} aria-hidden="true" />Open the recovered run</a>;
  }
  return (
    <span className="row tight">
      <button type="button" className="btn sm" disabled={!f.can_recover || busy}
              title={f.can_recover ? "Replay the run with the confirmed correction and keep the result as a run"
                : "Available once a replay has confirmed a correction"}
              onClick={async () => {
                setBusy(true); setError("");
                try {
                  const r = await api.recover(f.id);
                  onDone();
                  window.location.hash = `#/runs/${r.run_id}`;
                } catch (e) { setError(message(e, "The fix could not be applied.")); }
                setBusy(false);
              }}>
        <RotateCcw size={13} aria-hidden="true" />{busy ? "Applying…" : "Apply the verified fix"}
      </button>
      {error ? <span role="alert" className="small t-bad">{error}</span> : null}
    </span>
  );
}
