import { label } from "../api";
import { ist } from "../visitApi";
import { period } from "../schedule";
import {
  topics,
  type Props,
  type Session,
  type Action,
  type Week,
} from "./types";

export function Activity({ data, change, q }: Props) {
  return (
    <>
      {!q.plansOnly && (
        <>
          <h2>
            BDM activity · {data.managers.length}{" "}
            {data.managers.length === 1 ? "manager" : "managers"}
          </h2>
          <small>
            Historical visits use the recorded visitor. Candidates use inferred
            territory, including ambiguous assignments. Coverage counts distinct
            high-priority candidates with matching completed visits.
          </small>
          {!data.managers.length && <p>No matching BDMs.</p>}
          <div className="mg-grid">
            {data.managers.map((b) => (
              <article key={b.bdm_code} className="panel stack">
                <div className="row spread wrap">
                  <b>
                    {b.bdm_code} · {b.territory}
                  </b>
                  <span className="private">{b.name}</span>
                </div>
                <p>
                  {b.candidates} candidates · {b.ambiguous} ambiguous
                </p>
                <small>
                  May–Jul 2026 · {b.historical} visits to {b.unique} outlets
                </small>
                <b>
                  {b.activity.completed} completed · {b.activity.active} in
                  progress
                </b>
                <small>
                  {b.activity.planned} planned and {b.activity.unplanned}{" "}
                  unplanned starts · {b.activity.open} open actions ·{" "}
                  {b.activity.review} for review · {b.covered}/{b.high} high
                  priority covered
                </small>
                <div className="row wrap">
                  <button
                    onClick={() => change({ bdm: q.bdm ? "" : b.bdm_code })}
                  >
                    {q.bdm ? "Clear BDM" : "Inspect BDM"}
                  </button>
                  <button
                    onClick={() =>
                      change({ view: "evidence", bdm: b.bdm_code })
                    }
                  >
                    Visit records
                  </button>
                </div>
              </article>
            ))}
          </div>
        </>
      )}
      <h2 id="weekly">Saved weekly plans</h2>
      <small>
        Full weeks across both modes. Target use counts all non-cancelled slots
        once. Completion counts linked completions only, including marked demos.
      </small>
      {(data.records as Week[]).map(({ plan: p, metrics: m }) => (
        <article className="panel stack" key={p.bdm_code + p.week}>
          <h3>
            {p.bdm_code} · {period(p.week)}
          </h3>
          <div className="bars">
            <label>
              Target use · {m.active}/{p.capacity}
              <progress value={m.active} max={p.capacity} />
              {m.remaining < 0
                ? -m.remaining + " over target"
                : m.remaining + " remaining"}
            </label>
            <label>
              Completion · {m.completed}/{m.active} · {m.demos} demo
              <progress value={m.completed} max={m.active || 1} />
              {m.active
                ? Math.round((m.completed * 100) / m.active) + "% complete"
                : "No active slots"}
            </label>
          </div>
          <small>
            {m.scheduled} scheduled · {m.pending} pending · {m.rescheduled}{" "}
            rescheduled · {m.cancelled} cancelled
          </small>
          <details>
            <summary>View saved plan · revision {p.revision}</summary>
            {p.items.map((i) => (
              <div className="mg-line" key={i.outlet_code}>
                <b>
                  {label(i.day, true)} · {i.outlet_code}
                </b>
                {i.completion ? i.completion + " completed" : i.status}
                {i.completion && (
                  <button
                    onClick={() =>
                      change({
                        view: "evidence",
                        bdm: p.bdm_code,
                        week: p.week,
                        mode: i.completion!,
                        status: "completed",
                        linkage: "planned",
                        start: "",
                        end: "",
                        kind: "",
                        outlet: i.outlet_code,
                      })
                    }
                  >
                    Review completion
                  </button>
                )}
                {i.history?.map((h, n) => (
                  <small key={n}>
                    {h.action} · {h.from} {h.to}
                  </small>
                ))}
              </div>
            ))}
          </details>
        </article>
      ))}
    </>
  );
}

function Review({ v }: { v: Session }) {
  const gps = v.location;
  return (
    <article className="panel stack">
      <div className="row spread wrap">
        <b>
          {v.bdm_code} · {v.outlet_code}
        </b>
        <span className="pill">
          {v.demo ? "Demonstration" : "Field"} · {v.status}
        </span>
      </div>
      <h3 className="private">{v.outlet_name || v.outlet_code}</h3>
      <small>Session {v.id}</small>
      <b>{v.week ? "Planned · " + period(v.week) : "Unplanned"}</b>
      <p>Started {ist(v.started_at)}</p>
      {v.ended_at && (
        <p>
          Ended {ist(v.ended_at)} · {v.seconds} seconds
        </p>
      )}
      <strong className={v.review ? "warning" : ""}>
        {v.classification} {v.review && "· Requires review"}
      </strong>
      <p>
        GPS · {gps?.result || "No reading"} · Accuracy{" "}
        {gps?.accuracy != null ? gps.accuracy + " m" : "unknown"} · Distance{" "}
        {gps?.distance != null ? gps.distance + " m" : "unknown"}
      </p>
      <p>
        Overlap ·{" "}
        {gps?.overlap
          ? "Possible counter ambiguity"
          : !gps || gps.result === "missing registered coordinates"
            ? "Unknown"
            : "No flag"}{" "}
        · Identity · {v.identity?.result || "Not recorded"}
      </p>
      <div className="mg-note">
        <b>BDM-reported location</b>
        <p className="private">{v.landmark_text || "No landmark"}</p>
        <p className="private">{v.location_description || "No shop details"}</p>
        {v.landmark_recorded_at && <small>{ist(v.landmark_recorded_at)}</small>}
      </div>
      {v.draft.reason && <p className="private">{v.draft.reason}</p>}
      <p>
        {
          Object.values(v.draft.answers).filter(
            (a) => a.outcome === "Not discussed",
          ).length
        }{" "}
        marked Not discussed
      </p>
      <details>
        <summary>
          {v.status === "completed" ? "Reported outcomes" : "Saved draft"} ·{" "}
          {Object.keys(v.draft.answers).length}/{v.checklist.questions.length}{" "}
          answered
        </summary>
        {v.checklist.questions.map((question) => {
          const a = v.draft.answers[question.id];
          return (
            <div key={question.id} className="mg-line">
              <b>
                {topics[question.id]} · {a?.outcome || "No answer"}
              </b>
              <small>{question.text}</small>
              <p className="private">{a?.notes}</p>
            </div>
          );
        })}
      </details>
    </article>
  );
}
export function Evidence({ data, q, change }: Props) {
  return (
    <>
      {q.view === "insights" ? (
        <>
          <h2>
            Reported outcomes · {data.activity.completed} completed visits
          </h2>
          <p>
            Each saved topic counts once per completed session. “Not discussed”
            records an answer without a discussion. Reports do not establish
            causes, payments or actual orders.
          </p>
          <div className="mg-grid">
            {Object.entries(topics).map(([id, title]) => (
              <article key={id} className="panel stack">
                <h3>{title}</h3>
                {!data.outcomes.some((x) => x.topic === id) && (
                  <small>No completed responses.</small>
                )}
                {data.outcomes
                  .filter((x) => x.topic === id)
                  .map((x) => (
                    <button
                      key={x.outcome}
                      aria-pressed={q.topic === id && q.outcome === x.outcome}
                      onClick={() => change({ topic: id, outcome: x.outcome })}
                    >
                      {x.outcome} · {x.count} ↗
                    </button>
                  ))}
              </article>
            ))}
          </div>
          <h2 id="supporting">Supporting conversations</h2>
          {q.topic && (
            <button onClick={() => change({ topic: "", outcome: "" })}>
              {topics[q.topic]} · {q.outcome} ×
            </button>
          )}
        </>
      ) : (
        <>
          <h2>
            Visit evidence · {data.total}{" "}
            {data.total === 1 ? "session" : "sessions"}
          </h2>
          <div className="mg-note">
            Location, static codes and reported landmarks cannot prove a
            conversation or physical presence. Review flags identify incomplete,
            conflicting or overlapping signals.
            <details>
              <summary>Why GPS can be ambiguous</summary>OA0099 and OA0818 share
              a registered point. OA0169 and OA0812 share another. Identical
              coordinates cannot establish physical adjacency or distinguish
              counters. Check identity results and reported shop details
              together.
            </details>
          </div>
          {(q.session || q.outlet) && (
            <button onClick={() => change({ session: "", outlet: "" })}>
              Show all matching sessions
            </button>
          )}
        </>
      )}
      <div className="mg-grid">
        {(data.records as Session[]).map((v) => (
          <Review key={v.id} v={v} />
        ))}
      </div>
    </>
  );
}
export function Followups({ data, q, change }: Props) {
  const a = data.activity;
  return (
    <>
      <h2>Follow-up monitoring</h2>
      <small>
        All matching visits · {a.open} open including {a.overdue} overdue ·{" "}
        {a.closed} completed · {a.cancelled} cancelled. Action categories were
        not collected.
      </small>
      <div className="row wrap">
        <label>
          Action status
          <select
            value={q.task || ""}
            onChange={(e) => change({ task: e.target.value })}
          >
            <option value="">All</option>
            {["open", "overdue", "completed", "cancelled"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
        <label>
          Due date · IST
          <input
            type="date"
            value={q.due || ""}
            onChange={(e) => change({ due: e.target.value })}
          />
        </label>
      </div>
      {(data.records as Action[]).map((t) => (
        <article className="panel stack" key={t.id}>
          <b>
            {t.bdm_code} · {t.outlet_code} ·{" "}
            {t.demo ? "Demonstration" : "Field"}
          </b>
          <p className="private">{t.description}</p>
          <div className="row spread wrap">
            <strong className={t.overdue ? "warning" : ""}>
              {t.overdue ? "Overdue" : t.status} · Due {label(t.due, true)}
            </strong>
            <button
              onClick={() =>
                change({ view: "evidence", session: t.session_id })
              }
            >
              Review linked visit
            </button>
          </div>
        </article>
      ))}
    </>
  );
}
