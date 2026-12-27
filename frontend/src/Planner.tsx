import { Link } from "react-router-dom";
import { OutletLink } from "./OutletLink";
import { useEffect, useRef, useState, type ReactNode } from "react";
import {
  ArrowUp,
  ArrowDown,
  CalendarPlus,
  Check,
  Trash2,
  X,
} from "lucide-react";
import {
  active,
  datePlus,
  dayName,
  label,
  type Plan,
  type Rec,
  type Stop,
} from "./api";
import { Assignment, Explanation } from "./Recommendations";

export function Dialog({
  title,
  children,
  close,
  busy = false,
}: {
  title: string;
  children: ReactNode;
  close: () => void;
  busy?: boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current!;
    d.showModal();
    return () => d.close();
  }, []);
  return (
    <dialog
      aria-labelledby="modal-title"
      ref={ref}
      onCancel={(e) => {
        e.preventDefault();
        if (!busy) close();
      }}
    >
      <div className="row spread">
        <h2 id="modal-title">{title}</h2>
        <button aria-label="Close" disabled={busy} onClick={close}>
          <X />
        </button>
      </div>
      {children}
    </dialog>
  );
}
export function Dates({
  week,
  value,
  onChange,
}: {
  week: string;
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <select
      aria-label="Visit date"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    >
      {Array.from({ length: 7 }, (_, i) => datePlus(week, i)).map((d) => (
        <option value={d} key={d}>
          {dayName(d)} {label(d, true)}
        </option>
      ))}
    </select>
  );
}
export function Add({
  row,
  week,
  close,
  save,
  manual,
}: {
  row: Rec;
  week: string;
  close: () => void;
  save: (s: Stop) => void;
  manual: boolean;
}) {
  const [day, setDay] = useState(week);
  const [note, setNote] = useState("");
  return (
    <Dialog title="Schedule Visit" close={close}>
      <h3>{row.outlet_name || row.outlet_code}</h3>
      <p>
        {row.outlet_code} · {row.reporting_town} · <Assignment row={row} />
      </p>
      <label>
        Visit date
        <Dates week={week} value={day} onChange={setDay} />
      </label>
      <label>
        Planning note (optional)
        <textarea
          maxLength={500}
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </label>
      <button
        className="primary full"
        onClick={() =>
          save({
            day,
            note,
            outlet_code: row.outlet_code,
            source: manual ? "manual" : row.category,
          })
        }
      >
        <CalendarPlus />
        Add to draft
      </button>
    </Dialog>
  );
}
export function Capacity({ plan }: { plan: Plan }) {
  const n = plan.items.filter(active).length;
  return (
    <div className="capacity">
      <div className="row spread">
        <strong>
          {n} / {plan.capacity} visits
        </strong>
        <span className={n > plan.capacity ? "warning" : "muted"}>
          {n > plan.capacity
            ? n - plan.capacity + " over target"
            : plan.capacity - n + " remaining"}
        </span>
      </div>
      <progress
        value={n}
        max={plan.capacity || 1}
        aria-label="Weekly Visit Target"
      />
    </div>
  );
}
export function Planner({
  plan,
  edit,
  rows,
  browse,
  review,
  dirty,
}: {
  plan: Plan;
  edit: (p: Plan) => void;
  rows: Rec[];
  browse: () => void;
  review: () => void;
  dirty: boolean;
}) {
  const [why, show] = useState("");
  const update = (s: Stop, patch: Partial<Stop>) =>
    edit({
      ...plan,
      items: plan.items.map((v) => (v === s ? { ...s, ...patch } : v)),
    });
  function swap(s: Stop, other: Stop) {
    const items = [...plan.items],
      a = items.indexOf(s),
      b = items.indexOf(other);
    items[a] = other;
    items[b] = s;
    edit({ ...plan, items });
  }
  const error = plan.items.some(
    (s) =>
      s.original &&
      s.status !== "cancelled" &&
      (s.cancel || s.original !== s.day) &&
      !s.reason?.trim(),
  );
  return (
    <section className="planner">
      <div className="panel">
        <div className="row spread">
          <h2>Weekly Visit Target</h2>
          <input
            className="target"
            type="number"
            aria-label="Weekly Visit Target"
            min={1}
            step={1}
            value={plan.capacity || ""}
            onChange={(e) =>
              edit({ ...plan, capacity: Number(e.target.value) })
            }
          />
        </div>
        <Capacity plan={plan} />
        <p>Group nearby stops by town. Visit order is yours to choose.</p>
        <div className="inline">
          <button onClick={browse}>
            <CalendarPlus />
            Choose outlets
          </button>
          <button
            className="primary"
            disabled={
              !dirty ||
              !plan.items.length ||
              !Number.isInteger(plan.capacity) ||
              plan.capacity < 1 ||
              error
            }
            onClick={review}
          >
            Review & save
          </button>
        </div>
        {error && (
          <p className="warning">
            Enter a reason for each date change or cancellation.
          </p>
        )}
      </div>
      {!plan.items.length && <p className="feedback">No Visits Scheduled</p>}
      {Array.from({ length: 7 }, (_, i) => datePlus(plan.week, i)).map(
        (day) => {
          const group = plan.items.filter((s) => s.day === day);
          if (!group.length) return null;
          const visits = group.filter(active);
          return (
            <section key={day} className="day">
              <h2>
                {dayName(day)} {label(day)} · {visits.length}{" "}
                {visits.length === 1 ? "visit" : "visits"}
              </h2>
              {group.map((s) => {
                const i = visits.indexOf(s),
                  r = rows.find((r) => r.outlet_code === s.outlet_code),
                  cancelled = s.status === "cancelled";
                return (
                  <article className="card" key={s.outlet_code}>
                    <div className="row spread">
                      <h3>
                        {i >= 0 ? i + 1 + ". " : ""}
                        <OutletLink code={s.outlet_code}>
                          {r?.outlet_name || s.outlet_code}
                        </OutletLink>
                      </h3>
                      {active(s) && !s.completion && (
                        <div className="row">
                          <button
                            disabled={!i}
                            aria-label="Move up"
                            onClick={() => swap(s, visits[i - 1])}
                          >
                            <ArrowUp />
                          </button>
                          <button
                            disabled={i === visits.length - 1}
                            aria-label="Move down"
                            onClick={() => swap(s, visits[i + 1])}
                          >
                            <ArrowDown />
                          </button>
                        </div>
                      )}
                    </div>
                    <p>
                      {s.outlet_code} · {r?.reporting_town} ·{" "}
                      {r && <Assignment row={r} />}
                    </p>
                    <strong>
                      {s.completion
                        ? s.completion === "demo"
                          ? "Demo completed"
                          : "Completed"
                        : cancelled
                          ? "Cancelled"
                          : s.cancel
                            ? "Cancellation pending"
                            : s.original && s.original !== s.day
                              ? "Date changed"
                              : s.status || "Draft"}
                    </strong>
                    {active(s) && s.original && !s.completion && !dirty && (
                      <Link
                        className="link"
                        to={"/visits/" + s.outlet_code + "?week=" + plan.week}
                      >
                        Start or resume visit
                      </Link>
                    )}
                    {active(s) && !s.completion && (
                      <>
                        <div className="filtergrid">
                          <label>
                            Visit date
                            <Dates
                              value={s.day}
                              week={plan.week}
                              onChange={(day) => update(s, { day })}
                            />
                          </label>
                          <label>
                            Planning note
                            <input
                              value={s.note}
                              maxLength={500}
                              onChange={(e) =>
                                update(s, { note: e.target.value })
                              }
                            />
                          </label>
                        </div>
                        <button
                          className="link"
                          onClick={() =>
                            show(why === s.outlet_code ? "" : s.outlet_code)
                          }
                        >
                          Review reasons
                        </button>
                        {why === s.outlet_code && (
                          <Explanation code={s.outlet_code} />
                        )}
                      </>
                    )}
                    {!cancelled &&
                      s.original &&
                      (s.cancel || s.original !== s.day) && (
                        <label>
                          Reason (required)
                          <input
                            maxLength={250}
                            value={s.reason || ""}
                            onChange={(e) =>
                              update(s, { reason: e.target.value })
                            }
                          />
                        </label>
                      )}
                    {!s.completion && !cancelled && (
                      <button
                        className="danger"
                        onClick={() =>
                          s.original
                            ? update(s, { cancel: !s.cancel, day: s.original })
                            : edit({
                                ...plan,
                                items: plan.items.filter((v) => v !== s),
                              })
                        }
                      >
                        <Trash2 />
                        {!s.original
                          ? "Remove"
                          : s.cancel
                            ? "Undo cancellation"
                            : "Cancel visit"}
                      </button>
                    )}
                  </article>
                );
              })}
            </section>
          );
        },
      )}
    </section>
  );
}
export function Review({
  plan,
  rows,
  code,
  close,
  busy,
  error,
  save,
}: {
  plan: Plan;
  rows: Rec[];
  code: string;
  close: () => void;
  busy: boolean;
  error: string;
  save: (ack: boolean, overflow: boolean) => void;
}) {
  const [ack, setAck] = useState(false),
    [over, setOver] = useState(false);
  const uncertain = plan.items
    .filter(active)
    .some((s) =>
      rows.some(
        (r) => r.outlet_code === s.outlet_code && r.assignment === "Ambiguous",
      ),
    );
  const extra = plan.items.filter(active).length > plan.capacity;
  return (
    <Dialog title="Confirm Schedule" close={close} busy={busy}>
      <p>
        {code} · Week of {label(plan.week, true)} · Demo planning
      </p>
      <Capacity plan={plan} />
      {[...plan.items]
        .sort((a, b) => a.day.localeCompare(b.day))
        .map((s) => (
          <p key={s.outlet_code}>
            {dayName(s.day)} {label(s.day)} · {s.outlet_code} ·{" "}
            {s.cancel
              ? "Cancelled"
              : rows.find((r) => r.outlet_code === s.outlet_code)?.assignment}
          </p>
        ))}
      {uncertain && (
        <label>
          <input
            type="checkbox"
            checked={ack}
            onChange={(e) => setAck(e.target.checked)}
          />{" "}
          I reviewed ambiguous assignments.
        </label>
      )}
      {extra && (
        <label>
          <input
            type="checkbox"
            checked={over}
            onChange={(e) => setOver(e.target.checked)}
          />{" "}
          Save above target.
        </label>
      )}
      <p>
        Save this plan to the shared demo database? This records planned visits
        only.
      </p>
      {error && <p role="alert">{error}</p>}
      <button
        className="primary full"
        disabled={busy || (uncertain && !ack) || (extra && !over)}
        onClick={() => save(ack, over)}
      >
        <Check />
        {busy ? "Saving…" : "Confirm Schedule"}
      </button>
    </Dialog>
  );
}
