import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { MapPin, CheckCircle2 } from "lucide-react";
import { useData, label } from "./api";
import { Feedback } from "./Recommendations";
import { type Visit, type Draft, capture, ist, write } from "./visitApi";

function Evidence({ v }: { v: Visit }) {
  const gps = v.location,
    token = v.identity;
  return (
    <div className="cue">
      <strong>{v.classification}</strong>
      <p>
        {v.demo ? "Simulated location" : "Device location"} ·{" "}
        {gps?.result || "Not captured"}
      </p>
      {gps?.accuracy != null && (
        <p>
          Device accuracy ±{gps.accuracy} m ·{" "}
          {gps.captured_at && ist(gps.captured_at)}
        </p>
      )}
      {gps?.distance != null && (
        <p>
          Server distance {gps.distance} m · radius {gps.radius} m · accuracy
          limit {gps.limit} m
        </p>
      )}
      {gps && <small>Received {ist(gps.received_at)}</small>}
      {gps?.overlap && (
        <p className="warning">
          Registered areas overlap. GPS cannot distinguish these counters.
        </p>
      )}
      <p>Outlet identity · {token?.result || "Not checked"}</p>
      {token && <small>Checked {ist(token.received_at)}</small>}
      {v.landmark_recorded_at && (
        <div className="private">
          BDM-reported landmark · {v.landmark_text || "—"}
          <br />
          Shop location · {v.location_description || "—"}
          <br />
          <small>Recorded {ist(v.landmark_recorded_at)}</small>
        </div>
      )}
      <p>
        These signals cannot prove presence or a conversation. Static codes can
        be shared.
      </p>
    </div>
  );
}
const choices: Record<string, string[]> = {
  collections: ["Commitment reported", "Issue reported", "No update"],
  order: ["Order interest", "Requirements reported"],
  support: ["Support requested"],
};
export default function Guided({
  id,
  bdm,
  refresh,
}: {
  id: string;
  bdm: string;
  refresh: () => void;
}) {
  const query = useData<Visit>("/visits/" + id + "?bdm_code=" + bdm);
  return query.data ? (
    <Session initial={query.data} refresh={refresh} />
  ) : (
    <Feedback {...query} />
  );
}
function Session({
  initial,
  refresh,
}: {
  initial: Visit;
  refresh: () => void;
}) {
  const [v, set] = useState(initial),
    [step, go] = useState(0),
    [draft, edit] = useState<Draft>(initial.draft),
    [landmark, land] = useState(initial.landmark_text || ""),
    [shop, describe] = useState(initial.location_description || ""),
    [code, type] = useState(""),
    [busy, wait] = useState(false),
    [error, fail] = useState(""),
    [notice, say] = useState("");
  const questions = v.checklist.questions,
    q = questions[step - 1],
    a = q && draft.answers[q.id];
  const active = v.status === "active",
    review = step === 7 || !active;
  const dirty =
    active &&
    (!!code ||
      landmark !== (v.landmark_text || "") ||
      shop !== (v.location_description || "") ||
      JSON.stringify(draft) !== JSON.stringify(v.draft));
  useEffect(() => {
    if (!dirty && !busy) return;
    function block(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = "";
    }
    function leave(e: MouseEvent) {
      if (
        (e.target as HTMLElement).closest("a") &&
        (busy || !confirm("Leave without saving changes?"))
      ) {
        e.preventDefault();
        e.stopPropagation();
      }
    }
    window.addEventListener("beforeunload", block);
    document.addEventListener("click", leave, true);
    return () => {
      window.removeEventListener("beforeunload", block);
      document.removeEventListener("click", leave, true);
    };
  }, [dirty, busy]);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [step, v.status]);
  async function save(action = "save", next = step, location = false) {
    if (busy) return;
    if (
      action === "abandon" &&
      !confirm(
        "Abandon visit? Saved drafts remain. Unsaved work will be discarded.",
      )
    )
      return;
    if (
      action === "complete" &&
      !confirm(
        "Complete and lock this visit, save follow-ups and finalize any linked stop?",
      )
    )
      return;
    wait(true);
    fail("");
    say("");
    try {
      const gps = location
        ? v.demo
          ? { outcome: "simulated" }
          : await capture()
        : undefined;
      const saved = await write<Visit>("/visits/" + v.id, "PUT", {
        action,
        bdm_code: v.bdm_code,
        revision: v.revision,
        draft: action === "abandon" ? v.draft : draft,
        landmark_text: landmark,
        location_description: shop,
        code,
        location: gps,
      });
      set(saved);
      edit(saved.draft);
      land(saved.landmark_text || "");
      describe(saved.location_description || "");
      type("");
      go(next);
      say(
        action === "save"
          ? "Draft saved · revision " + saved.revision
          : "Visit " + saved.status,
      );
      if (saved.status !== "active") refresh();
    } catch (e) {
      const msg = (e as Error).message;
      fail(
        msg === "Invalid request"
          ? "Check your entries. Add notes for discussed outcomes and a description and date for every action."
          : msg,
      );
    } finally {
      wait(false);
    }
  }
  function answer(outcome: string, notes: string) {
    edit({
      ...draft,
      answers: { ...draft.answers, [q.id]: { outcome, notes } },
    });
  }
  return (
    <div className="guided">
      <div className={"mode " + (v.demo ? "demo" : "")}>
        <b>
          {v.demo ? "DEMONSTRATION · simulated" : "Field visit"} · {v.status}
        </b>
        <span>
          {v.outlet_code} · {v.bdm_code}
        </span>
      </div>
      <h1>
        {active
          ? step === 0
            ? "Visit evidence"
            : step === 6
              ? "Follow-up actions"
              : review
                ? "Review visit"
                : "Conversation"
          : v.status === "completed"
            ? "Visit completed"
            : "Visit abandoned"}
      </h1>
      <small>
        {v.checklist.outlet_type} ·{" "}
        {v.week ? "Linked week " + label(v.week, true) : "Unplanned"} · Started{" "}
        {ist(v.started_at)}
      </small>
      {v.ended_at && (
        <p>
          Ended {ist(v.ended_at)} · {v.seconds} seconds{" "}
          {v.week &&
            v.status === "completed" &&
            (v.demo ? "· Demo stop completed" : "· Stop completed")}
        </p>
      )}
      {active && (
        <progress aria-label="Visit progress" max={8} value={step + 1} />
      )}
      {(step === 0 || review) && <Evidence v={v} />}
      <fieldset className="panel" disabled={busy}>
        {active && step === 0 && (
          <>
            <h2>Location and outlet identity</h2>
            <p>
              {v.demo
                ? "Simulation saves no device coordinates."
                : "Capture once and save the reading or access error. Use HTTPS or localhost. You may continue without GPS."}
            </p>
            <button onClick={() => save("save", 0, true)}>
              <MapPin />
              {v.demo ? "Save simulated location" : "Capture and save location"}
            </button>
            {v.demo ? (
              <p>
                Demo label · <code>{v.demo_code}</code>
              </p>
            ) : (
              <small>
                Use the separate counter code if provisioned. Field codes
                require operator setup.
              </small>
            )}
            <label>
              Counter code
              <input
                autoComplete="off"
                type="password"
                maxLength={100}
                value={code}
                onChange={(e) => type(e.target.value)}
              />
            </label>
            <button disabled={!code.trim()} onClick={() => save()}>
              Check and save code
            </button>
            {v.identity && (
              <small aria-live="polite">Code result: {v.identity.result}</small>
            )}
            <h2>Additional location details</h2>
            <p>
              Optional BDM reports. Available without GPS. Leave out personal
              details. These cannot verify location or identity.
            </p>
            <label>
              Nearby landmark
              <input
                maxLength={250}
                value={landmark}
                onChange={(e) => land(e.target.value)}
              />
              <small>{landmark.length}/250</small>
            </label>
            <label>
              Specific shop location
              <textarea
                maxLength={500}
                placeholder="Building, floor, shop number or entrance"
                value={shop}
                onChange={(e) => describe(e.target.value)}
              />
              <small>{shop.length}/500</small>
            </label>
            <button onClick={() => save()}>Save location details</button>
            <small aria-live="polite">
              {landmark !== (v.landmark_text || "") ||
              shop !== (v.location_description || "")
                ? "Location details unsaved"
                : v.landmark_recorded_at
                  ? "Details saved " + ist(v.landmark_recorded_at)
                  : "No reported landmark or shop details"}
            </small>
            <label>
              Reason for incomplete or conflicting evidence
              <textarea
                maxLength={500}
                value={draft.reason}
                onChange={(e) => edit({ ...draft, reason: e.target.value })}
              />
            </label>
          </>
        )}
        {active && q && (
          <>
            <small>
              Question {step} of {questions.length} · v{v.checklist.version}
            </small>
            <h2>{q.purpose}</h2>
            <p>{q.text}</p>
            <label>
              Reported outcome
              <select
                value={a?.outcome || ""}
                onChange={(e) => answer(e.target.value, a?.notes || "")}
              >
                <option disabled value="">
                  Choose an outcome
                </option>
                {[
                  "Discussed",
                  ...(choices[q.id] || []),
                  "Not discussed",
                  "Unknown",
                  "Not applicable",
                ].map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <label>
              Discussion notes · add details for discussed outcomes
              <textarea
                disabled={!a}
                maxLength={500}
                value={a?.notes || ""}
                onChange={(e) => answer(a.outcome, e.target.value)}
                placeholder={
                  q.id === "order"
                    ? "Model, expected quantity and date"
                    : q.id === "collections"
                      ? "Reported details only, no accounting confirmation"
                      : "Details or agreed next steps"
                }
              />
            </label>
            {["order", "collections"].includes(q.id) && (
              <small>
                Reported information only. No payment or order is submitted.
              </small>
            )}
          </>
        )}
        {active && step === 6 && (
          <>
            <p>
              Optional · assigned to {v.bdm_code} when this visit is completed.
            </p>
            {draft.tasks.map((t, i) => (
              <div key={i} className="guided">
                <label>
                  Action description
                  <input
                    maxLength={500}
                    value={t.description}
                    onChange={(e) =>
                      edit({
                        ...draft,
                        tasks: draft.tasks.map((x, j) =>
                          j === i ? { ...x, description: e.target.value } : x,
                        ),
                      })
                    }
                  />
                </label>
                <label>
                  Due date
                  <input
                    type="date"
                    value={t.due}
                    onChange={(e) =>
                      edit({
                        ...draft,
                        tasks: draft.tasks.map((x, j) =>
                          j === i ? { ...x, due: e.target.value } : x,
                        ),
                      })
                    }
                  />
                </label>
                <button
                  onClick={() =>
                    edit({
                      ...draft,
                      tasks: draft.tasks.filter((_, j) => j !== i),
                    })
                  }
                >
                  Remove action
                </button>
              </div>
            ))}
            <button
              disabled={draft.tasks.length >= 10}
              onClick={() =>
                edit({
                  ...draft,
                  tasks: [...draft.tasks, { description: "", due: "" }],
                })
              }
            >
              Add follow-up
            </button>
          </>
        )}
        {review && (
          <>
            <h2>Reported conversation · v{v.checklist.version}</h2>
            {draft.reason && (
              <p className="private">Evidence limitations · {draft.reason}</p>
            )}
            {questions.map((question, i) => (
              <div key={question.id} className="answer">
                <b>{question.text}</b>
                <p>{draft.answers[question.id]?.outcome || "Unanswered"}</p>
                <p className="private">{draft.answers[question.id]?.notes}</p>
                {active && (
                  <button className="link" onClick={() => go(i + 1)}>
                    Edit response {i + 1}
                  </button>
                )}
              </div>
            ))}
            <h2>Follow-ups · {draft.tasks.length}</h2>
            {(v.followups?.length ? v.followups : draft.tasks).map((t, i) => (
              <p key={i} className="private">
                {t.description} · {label(t.due, true)} ·{" "}
                {"status" in t
                  ? String(t.status)
                  : active
                    ? "Pending"
                    : v.status === "completed"
                      ? "Created"
                      : "Unissued"}
              </p>
            ))}
            {active && <button onClick={() => go(0)}>Review evidence</button>}
          </>
        )}
        {error && <p role="alert">{error}</p>}
        <div role="status">
          {busy ? "Working…" : dirty ? "Unsaved changes" : notice}
        </div>
        {active && (
          <>
            {!review ? (
              <button
                className="primary"
                disabled={!!q && !a}
                onClick={() => save("save", step + 1)}
              >
                {step === 6 ? "Save and review" : "Save and continue"}
              </button>
            ) : (
              <button className="primary" onClick={() => save("complete")}>
                <CheckCircle2 />
                Complete visit
              </button>
            )}
            <div className="row">
              {step > 0 && <button onClick={() => go(step - 1)}>Back</button>}
              <button onClick={() => save()}>Save draft</button>
              <button className="danger" onClick={() => save("abandon")}>
                Abandon visit
              </button>
            </div>
            <small>
              Saving includes all entered details and any pending code. Only
              saved changes survive refresh.
            </small>
          </>
        )}
      </fieldset>
      <div className="row spread">
        <Link to={"/outlets/" + v.outlet_code}>Outlet profile</Link>
        <Link to="/beat">Outlet Visit Planner</Link>
        <Link to="/followups">My follow-ups</Link>
      </div>
    </div>
  );
}
