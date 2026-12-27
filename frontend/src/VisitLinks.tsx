import { scheduled, pending, timing, period } from "./schedule";
import { Link, useNavigate } from "react-router-dom";
import { useState } from "react";
import { useData, usePages, label, type Rec, type Plan } from "./api";
import { Feedback } from "./Recommendations";
import { type Entry, type Follow, type Visit, ist, write } from "./visitApi";
import { ClipboardList, Play } from "lucide-react";
import "./visit.css";

export function Activity({ bdm, outlet }: { bdm: string; outlet?: string }) {
  const result = useData<Entry[]>(
    "/bdms/" + bdm + "/visits" + (outlet ? "?outlet=" + outlet : ""),
  );
  const rows = result.data?.filter(
    (v) => v.status === "active" || (outlet && v.status === "completed"),
  );
  return (
    <section className="visit-links">
      {outlet && <h2>App visits · {bdm}</h2>}
      {result.error ? (
        <Feedback {...result} />
      ) : (
        rows?.map((v) => (
          <Link
            key={v.id}
            to={"/visits/" + v.id + (v.week ? "?week=" + v.week : "")}
          >
            <Play />
            {v.status === "active" ? "Resume" : "Completed"}{" "}
            {v.demo ? "demo" : "field visit"} · {v.outlet_code} ·{" "}
            {ist(v.started_at)}
          </Link>
        ))
      )}
      {outlet && rows?.length === 0 && (
        <small>No active or completed visits for this BDM.</small>
      )}
      <Link to="/followups">
        <ClipboardList />
        My follow-ups
      </Link>
    </section>
  );
}

export function Start({
  outlet,
  bdm,
  today,
  dirty,
}: {
  outlet: string;
  bdm: string;
  today: string;
  dirty: boolean;
}) {
  const plans = usePages<Plan>("/bdms/" + bdm + "/beat-plans");
  const [choice, select] = useState("");
  const history = useData<Entry[]>("/bdms/" + bdm + "/visits");
  const info = useData<Rec & { candidate: string }>(
    "/outlets/" + outlet + "/priority",
  );
  const [mode, set] = useState(""),
    [ack, check] = useState(false),
    [error, fail] = useState(""),
    [busy, wait] = useState(false);
  const nav = useNavigate();
  const active = history.data?.find((r) => r.status === "active");
  const options = scheduled(plans.data || []).filter(
    (s) => s.outlet_code === outlet && pending(s),
  );
  const stop = options.find((s) => s.week === choice);
  const rec = info.data;
  if (!plans.data || !history.data || !rec)
    return (
      <Feedback
        error={plans.error || history.error || info.error}
        retry={() => {
          plans.retry();
          history.retry();
          info.retry();
        }}
      />
    );
  if (active)
    return (
      <div className="panel guided">
        <h2>Visit already in progress</h2>
        <Activity bdm={bdm} />
      </div>
    );
  async function start() {
    if (busy) return;
    wait(true);
    try {
      const v = await write<Visit>("/visits", "POST", {
        bdm_code: bdm,
        outlet_code: outlet,
        demo: mode === "demo",
        week: stop?.week ?? null,
        acknowledge: ack,
      });
      nav("/visits/" + v.id + (stop ? "?week=" + stop.week : ""), {
        replace: true,
      });
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <section className="panel guided">
      <Link to={"/outlets/" + outlet}>← Outlet profile</Link>
      <small>
        {bdm} · {outlet} · {rec.assignment} territory
      </small>
      <h1 className="private">{rec.outlet_name || outlet}</h1>
      <p>
        {rec.type} · {rec.reporting_town}
      </p>
      <p className="cue">{rec.focus}</p>
      {dirty && (
        <p className="warning">
          Unsaved schedule edits stay in the planner. Only saved dates can be
          linked.
        </p>
      )}
      {rec.candidate !== bdm ? (
        <p>Outside this territory.</p>
      ) : (
        <>
          {options.length ? (
            <fieldset className="stack">
              <legend>Choose a scheduled visit or start unplanned</legend>
              {options.map((s) => (
                <label className="slot-choice" key={s.week}>
                  <input
                    type="radio"
                    name="link"
                    checked={choice === s.week}
                    onChange={() => select(s.week)}
                  />{" "}
                  Link to {label(s.day, true)} - {timing(s.day, today)}
                  <small>Week {period(s.week)}</small>
                </label>
              ))}
              <label className="slot-choice">
                <input
                  type="radio"
                  name="link"
                  checked={choice === "none"}
                  onChange={() => select("none")}
                />{" "}
                Unplanned visit
              </label>
            </fieldset>
          ) : (
            <strong>Unplanned visit</strong>
          )}
          <p>
            Starting saves a session now.{" "}
            {stop
              ? "Only this scheduled visit will update on completion."
              : "Unplanned visits leave schedules unchanged."}{" "}
            Actual times are retained.
          </p>
          {rec.assignment === "Ambiguous" && (
            <label>
              <input
                type="checkbox"
                checked={ack}
                onChange={(e) => check(e.target.checked)}
              />{" "}
              Ambiguous assignment · I confirm responsibility
            </label>
          )}
          <label>
            Visit mode
            <select value={mode} onChange={(e) => set(e.target.value)}>
              <option value="">Select a mode</option>
              <option value="field">Field visit · actual evidence</option>
              <option value="demo">Demonstration · simulated evidence</option>
            </select>
          </label>
          {mode === "demo" && (
            <p className="warning">
              This persistent demonstration cannot establish presence.
            </p>
          )}
          <button
            className="primary"
            disabled={
              (options.length > 0 && !choice) ||
              !mode ||
              busy ||
              (rec.assignment === "Ambiguous" && !ack)
            }
            onClick={start}
          >
            Start and save visit
          </button>
          {error && <p role="alert">{error}</p>}
        </>
      )}
    </section>
  );
}

export function Followups({ bdm }: { bdm: string }) {
  const list = useData<Follow[]>("/bdms/" + bdm + "/followups");
  const [busy, wait] = useState(false),
    [error, fail] = useState("");
  async function close(id: string, status: string) {
    if (busy || !confirm("Save this follow-up as " + status + "?")) return;
    wait(true);
    fail("");
    try {
      await write("/followups/" + id, "PATCH", { bdm_code: bdm, status });
      list.retry();
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <section className="guided">
      <h1>My follow-ups · {bdm}</h1>
      {error && <p role="alert">{error}</p>}
      {!list.data ? (
        <Feedback {...list} />
      ) : !list.data.length ? (
        <p>No follow-ups yet.</p>
      ) : (
        list.data.map((t) => (
          <article className="panel guided" key={t.id}>
            <Link to={"/visits/" + t.session_id}>
              {t.outlet_code} · {t.demo ? "Demo" : "Field visit"} →
            </Link>
            <strong className="private">{t.description}</strong>
            <p>
              Due {label(t.due, true)} · {t.status}
            </p>
            {t.status === "open" && (
              <div className="row">
                <button
                  disabled={busy}
                  onClick={() => close(t.id, "completed")}
                >
                  Complete action
                </button>
                <button
                  disabled={busy}
                  onClick={() => close(t.id, "cancelled")}
                >
                  Cancel action
                </button>
              </div>
            )}
          </article>
        ))
      )}
    </section>
  );
}
