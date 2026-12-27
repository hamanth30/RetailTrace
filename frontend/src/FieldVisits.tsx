import { useState } from "react";
import { Link, useSearchParams, useLocation } from "react-router-dom";
import {
  ArrowRight,
  CalendarDays,
  Play,
  Search,
  SlidersHorizontal,
  Plus,
  CalendarCheck,
  Clock3,
  CircleCheck,
} from "lucide-react";
import {
  type Plan,
  type Rec,
  type BDM,
  label,
  usePages,
  useData,
  datePlus,
} from "./api";
import { type Entry, type Visit, ist } from "./visitApi";
import { Assignment, Feedback } from "./Recommendations";
import { pending, period, scheduled, totals } from "./schedule";
import "./field.css";

type Slot = ReturnType<typeof scheduled>[number];
type Props = { bdm: BDM; today: string; edit: (week: string) => void };
export function PlannerTabs({ saved = false }: { saved?: boolean }) {
  return (
    <div className="switcher">
      <Link aria-current={!saved ? "page" : undefined} to="/beat">
        Create Visit Plan
      </Link>
      <Link aria-current={saved ? "page" : undefined} to="/beat/saved">
        Saved Visit Plans
      </Link>
    </div>
  );
}
function Pager({
  count,
  page,
  move,
}: {
  count: number;
  page: number;
  move: (p: number) => void;
}) {
  return count > 6 ? (
    <div className="row spread">
      <button disabled={!page} onClick={() => move(page - 1)}>
        Previous
      </button>
      <span>
        Page {page + 1} of {Math.ceil(count / 6)}
      </span>
      <button disabled={(page + 1) * 6 >= count} onClick={() => move(page + 1)}>
        Next
      </button>
    </div>
  ) : null;
}
function Outlet({ r, code }: { r?: Rec; code: string }) {
  return (
    <>
      <div className="row spread">
        <b className="eyebrow">{code}</b>
        {r && (
          <span className={"tag " + r.priority}>
            {r.priority} · {r.score ?? "Review"} · #{r.rank ?? "—"} {r.category}
          </span>
        )}
      </div>
      <h3 className="private">{r?.outlet_name || code}</h3>
      {r && (
        <small>
          {r.type} · {r.reporting_town} · <Assignment row={r} />
        </small>
      )}
    </>
  );
}
function Open({
  code,
  active,
  week,
}: {
  code: string;
  active?: Entry;
  week?: string;
}) {
  const same = active?.outlet_code === code;
  return (
    <div className="field-actions">
      <Link state={{ from: "Field Visits" }} to={"/outlets/" + code}>
        View Outlet Intelligence
      </Link>
      {same ? (
        <Link className="primary" to={"/visits/" + active.id}>
          <Play /> Resume Visit
        </Link>
      ) : !active ? (
        <Link
          className="primary"
          to={"/visits/" + code + (week ? "?week=" + week : "")}
        >
          <Play />
          Start Field Visit
        </Link>
      ) : (
        <small>Finish the active visit first</small>
      )}
    </div>
  );
}
function Active({ entry, r, bdm }: { entry: Entry; r?: Rec; bdm: string }) {
  const data = useData<Visit>("/visits/" + entry.id + "?bdm_code=" + bdm);
  const v = data.data;
  return (
    <article className="panel stack">
      <Outlet r={r} code={entry.outlet_code} />
      <strong>
        {entry.demo ? "Demonstration" : "Field"} ·{" "}
        {entry.week ? "Scheduled · " + period(entry.week) : "Unplanned"} · In
        progress
      </strong>
      <p>Started {ist(entry.started_at)}</p>
      {v ? (
        <>
          <p>
            {v.classification} · GPS {v.location?.result || "pending"} · Code{" "}
            {v.identity?.result || "pending"} · Landmark{" "}
            {v.landmark_recorded_at ? "saved" : "optional"}
          </p>
          <b>
            {Object.keys(v.draft.answers).length} of{" "}
            {v.checklist.questions.length} answers saved
          </b>
        </>
      ) : (
        <Feedback {...data} />
      )}
      <Open code={entry.outlet_code} active={entry} />
    </article>
  );
}
function SlotCard({
  slot,
  r,
  entries,
  full = false,
}: {
  slot: Slot;
  r?: Rec;
  entries: Entry[];
  full?: boolean;
}) {
  const linked = entries.find(
    (e) =>
      e.week === slot.week &&
      e.outlet_code === slot.outlet_code &&
      e.status === "completed",
  );
  const active = entries.find((e) => e.status === "active");
  return (
    <article className="panel stack">
      <Outlet r={r} code={slot.outlet_code} />
      <b>
        {label(slot.day, true)} ·{" "}
        {slot.completion
          ? slot.completion === "demo"
            ? "Demo completed"
            : "Completed"
          : slot.status === "planned"
            ? "Scheduled"
            : slot.status === "cancelled"
              ? "Cancelled"
              : "Rescheduled"}
      </b>
      <Link to={"/beat/saved?week=" + slot.week}>
        Week of {label(slot.week, true)}
      </Link>
      {full && (
        <>
          {slot.note && <p className="private">{slot.note}</p>}
          {slot.history?.map((h, i) => (
            <div key={i}>
              <small>
                {h.action === "rescheduled"
                  ? "Moved " + label(h.from) + " → " + label(h.to)
                  : "Cancelled " + label(h.from)}
              </small>
              {h.reason && <p className="private">{h.reason}</p>}
            </div>
          ))}
        </>
      )}
      {linked && (
        <Link className="field-button" to={"/visits/" + linked.id}>
          View completed visit <ArrowRight />
        </Link>
      )}
      {pending(slot) && (
        <Open code={slot.outlet_code} active={active} week={slot.week} />
      )}
    </article>
  );
}
function Saved({
  plans,
  bdm,
  today,
  edit,
  rows,
  entries,
}: Props & { plans: Plan[]; rows: Rec[]; entries: Entry[] }) {
  const [params] = useSearchParams(),
    week = params.get("week");
  const [filter, set] = useState("All weeks"),
    [day, pick] = useState(""),
    [page, move] = useState(0);
  const list = plans.filter((p) => {
    const end = datePlus(p.week, 6);
    return week
      ? p.week === week
      : (!day || (p.week <= day && day <= end)) &&
          (filter === "All weeks" ||
            filter ===
              (end < today
                ? "Previous"
                : p.week > today
                  ? "Upcoming"
                  : "Current"));
  });
  return (
    <>
      <h1>Outlet Visit Planner</h1>
      <PlannerTabs saved />
      {week ? (
        <Link to="/beat/saved">← All saved plans</Link>
      ) : (
        <div className="row wrap">
          <label>
            Planning period
            <select
              value={filter}
              onChange={(e) => {
                set(e.target.value);
                move(0);
              }}
            >
              {["All weeks", "Previous", "Current", "Upcoming"].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
          <label>
            Week containing
            <input
              type="date"
              value={day}
              onChange={(e) => {
                pick(e.target.value);
                move(0);
              }}
            />
          </label>
        </div>
      )}
      {!list.length && <p className="panel">No saved plans for this period.</p>}
      {list.slice(page * 6, page * 6 + 6).map((p) => {
        const n = totals(p.items);
        const slots = scheduled([p]);
        return (
          <section key={p.week} className="stack">
            <article className="panel stack saved-plan">
              <div className="row spread wrap">
                <h2>
                  <CalendarDays /> {period(p.week)}
                </h2>
                <span className="pill">Saved · revision {p.revision}</span>
              </div>
              <small>
                {bdm.bdm_code} · {bdm.territory} · Updated{" "}
                {p.updated_at ? ist(p.updated_at) : "Unavailable"}
              </small>
              <div className="numbers">
                {Object.entries({
                  "Scheduled Visits": p.items.length,
                  Active: n.active,
                  Completed: n.complete,
                  Pending: n.pending,
                  Rescheduled: n.rescheduled,
                  Cancelled: n.cancelled,
                }).map(([k, v]) => (
                  <div key={k}>
                    <b>{v}</b>
                    {k}
                  </div>
                ))}
              </div>
              <div className="bars">
                <label>
                  Weekly Visit Target · {n.active} / {p.capacity}
                  <progress value={n.active} max={p.capacity} />
                  {n.active > p.capacity
                    ? n.active - p.capacity + " over target"
                    : p.capacity - n.active + " remaining"}
                </label>
                <label>
                  Visit Progress · {n.complete} / {n.active}
                  <progress value={n.complete} max={n.active || 1} />
                  {n.active
                    ? Math.round((n.complete * 100) / n.active) + "% complete"
                    : "No active visits"}{" "}
                  · {n.demos} demo
                </label>
              </div>
              <small>
                Scheduled total includes cancellations. Active excludes
                cancellations and counts each rescheduled visit once. Completed
                includes demos.
              </small>
              <div className="row wrap">
                {!week && (
                  <Link
                    className="field-button"
                    to={"/beat/saved?week=" + p.week}
                  >
                    View Full Plan
                  </Link>
                )}
                <button onClick={() => edit(p.week)}>Edit Schedule</button>
                <Link to={"/field-visits?tab=scheduled&week=" + p.week}>
                  Open Scheduled Field Visits →
                </Link>
              </div>
            </article>
            {week &&
              Array.from(new Set(slots.map((s) => s.day))).map((d) => (
                <section className="stack" key={d}>
                  <h2>{label(d, true)}</h2>
                  <div className="field-grid">
                    {slots
                      .filter((s) => s.day === d)
                      .map((s) => (
                        <SlotCard
                          key={s.outlet_code}
                          slot={s}
                          full
                          entries={entries}
                          r={rows.find((r) => r.outlet_code === s.outlet_code)}
                        />
                      ))}
                  </div>
                </section>
              ))}
          </section>
        );
      })}
      <Pager count={list.length} page={page} move={move} />
    </>
  );
}

function Priority({
  rows,
  slots,
  active,
  selecting,
}: {
  rows: Rec[];
  slots: Slot[];
  active?: Entry;
  selecting: boolean;
}) {
  const [group, choose] = useState(selecting ? "all" : "recovery"),
    [filters, set] = useState<Record<string, string>>({}),
    [show, toggle] = useState(false),
    [page, move] = useState(0);
  const match = (r: Rec) =>
    slots.filter((s) => pending(s) && s.outlet_code === r.outlet_code);
  const groups = [
    ["recovery", "Business Recovery"],
    ["coverage", "Coverage and Discovery"],
  ];
  const status = (r: Rec) => (match(r).length ? "Scheduled" : "Unscheduled");
  const options = (k: "type" | "reporting_town" | "assignment" | "priority") =>
    Array.from(new Set(rows.map((r) => r[k]))).sort();
  const choices: [string, string, string[]][] = [
    ["reporting_town", "Town", options("reporting_town")],
    ["type", "Outlet type", options("type")],
    ["priority", "Priority", options("priority")],
    ["schedule", "Schedule", ["Scheduled", "Unscheduled"]],
    ["assignment", "Assignment", options("assignment")],
  ];
  const filtered = rows.filter(
    (r) =>
      (group === "all" || r.category === group) &&
      (!filters.q ||
        (r.outlet_code + " " + (r.outlet_name || ""))
          .toLowerCase()
          .includes(filters.q.trim().toLowerCase())) &&
      choices.every(
        ([k]) =>
          !filters[k] ||
          filters[k] === (k === "schedule" ? status(r) : r[k as keyof Rec]),
      ),
  );
  function update(k: string, v: string) {
    set({ ...filters, [k]: v });
    move(0);
  }
  return (
    <>
      {selecting && <h2>Choose an outlet</h2>}
      <div className="row wrap categories">
        {(selecting ? [["all", "Both categories"], ...groups] : groups).map(
          ([id, title]) => (
            <button
              key={id}
              aria-pressed={group === id}
              onClick={() => {
                choose(id);
                move(0);
              }}
            >
              {title}
            </button>
          ),
        )}
      </div>
      <div className="row">
        <label className="search">
          <Search />
          <input
            autoFocus={selecting}
            type="search"
            aria-label="Search eligible outlets"
            placeholder="Search outlet name or code"
            value={filters.q || ""}
            onChange={(e) => update("q", e.target.value)}
          />
        </label>
        <button aria-expanded={show} onClick={() => toggle(!show)}>
          <SlidersHorizontal /> Filters
        </button>
      </div>
      {show && (
        <div className="filtergrid">
          {choices.map(([k, title, values]) => (
            <label key={k}>
              {title}
              <select
                value={filters[k] || ""}
                onChange={(e) => update(k, e.target.value)}
              >
                <option value="">All</option>
                {values.map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </select>
            </label>
          ))}
        </div>
      )}
      <div className="row spread">
        <small>
          {filtered.length} outlets · Historical snapshot{" "}
          {rows[0] && label(rows[0].reference_date, true)}
        </small>
        {Object.values(filters).some(Boolean) && (
          <button
            className="link"
            onClick={() => {
              set({});
              move(0);
            }}
          >
            Clear filters
          </button>
        )}
      </div>
      {!filtered.length && (
        <p className="panel">No eligible outlets match this selection.</p>
      )}
      {groups.map(([id, title]) => {
        const chunk = filtered
          .slice(page * 6, page * 6 + 6)
          .filter((r) => r.category === id);
        return chunk.length ? (
          <section className="stack" key={id}>
            {group === "all" && <h2>{title}</h2>}
            <div className="field-grid">
              {chunk.map((r) => {
                const slot = match(r)[0];
                return (
                  <article
                    className="panel stack priority-card"
                    key={r.outlet_code}
                  >
                    <Outlet r={r} code={r.outlet_code} />
                    <div className="row wrap">
                      <span className="pill">
                        {slot
                          ? "Scheduled · " + label(slot.day, true)
                          : "Unscheduled"}
                      </span>
                      {active?.outlet_code === r.outlet_code && (
                        <strong>In progress</strong>
                      )}
                    </div>
                    <div className="signals">
                      <span>
                        Billing{" "}
                        <b>
                          {r.billing.percent === null
                            ? "N/A"
                            : r.billing.percent + "%"}
                        </b>
                      </span>
                      <span>
                        Last visit{" "}
                        <b>
                          {r.visits.days === null
                            ? "No record"
                            : r.visits.days + " days before snapshot"}
                        </b>
                      </span>
                    </div>
                    <p>{r.reasons[0]}</p>
                    <p className="focus">{r.focus}</p>
                    <Open code={r.outlet_code} active={active} />
                  </article>
                );
              })}
            </div>
          </section>
        ) : null;
      })}
      <Pager count={filtered.length} page={page} move={move} />
    </>
  );
}

export function FieldVisits(props: Props) {
  const { bdm, today } = props,
    base = "/bdms/" + bdm.bdm_code;
  const path = useLocation().pathname,
    [params] = useSearchParams();
  const plans = usePages<Plan>(
      path === "/visit-history" ? "" : base + "/beat-plans",
    ),
    recs = usePages<Rec>(base + "/recommendations"),
    history = useData<Entry[]>(base + "/visits");
  const saved = path === "/beat/saved",
    past = path === "/visit-history";
  const selecting = params.has("new"),
    tab = params.get("tab") || "priority",
    week = params.get("week");
  if (!history.data || !recs.data || (!past && !plans.data))
    return (
      <Feedback
        error={history.error || recs.error || plans.error}
        retry={() => {
          history.retry();
          recs.retry();
          plans.retry();
        }}
      />
    );
  const entries = history.data,
    active = entries.find((e) => e.status === "active"),
    rows = recs.data,
    all = plans.data || [];
  const find = (code: string) => rows.find((r) => r.outlet_code === code);
  const slots = scheduled(all),
    counts = totals(slots),
    list = slots.filter((s) => !week || s.week === week);
  const buckets = [
    ["today", "Today"],
    ["upcoming", "Upcoming"],
    ["late", "Overdue"],
    ["done", "Completed"],
    ["cancel", "Cancelled"],
  ];
  const bucket = (s: Slot) =>
    s.completion
      ? "done"
      : s.status === "cancelled"
        ? "cancel"
        : s.day === today
          ? "today"
          : s.day < today
            ? "late"
            : "upcoming";
  return (
    <div className="field stack">
      {saved ? (
        <Saved {...props} plans={all} entries={entries} rows={rows} />
      ) : past ? (
        <>
          <h1>Visit History</h1>
          <p>Application sessions · {bdm.bdm_code} · Latest first</p>
          {!entries.length && <p>No recorded sessions yet.</p>}
          <div className="field-grid">
            {entries.map((e) => (
              <article key={e.id} className="panel stack">
                <Outlet code={e.outlet_code} r={find(e.outlet_code)} />
                <strong>
                  {e.demo ? "Demonstration" : "Field"} · {e.status} ·{" "}
                  {e.week ? "Scheduled" : "Unplanned"}
                </strong>
                <small>{ist(e.started_at)}</small>
                <Link to={"/visits/" + e.id}>
                  {e.status === "active"
                    ? "Resume Visit"
                    : "View visit summary"}{" "}
                  →
                </Link>
              </article>
            ))}
          </div>
        </>
      ) : (
        <>
          <div className="row spread wrap">
            <div>
              <small>
                {bdm.territory} · {bdm.bdm_code} · {label(today, true)} IST
              </small>
              <h1>Field Visits</h1>
            </div>
            {active ? (
              <Link className="primary" to={"/visits/" + active.id}>
                <Play />
                Resume Visit
              </Link>
            ) : (
              <Link className="primary" to="/field-visits?new=1">
                <Plus />
                Start New Visit
              </Link>
            )}
          </div>
          <div className="field-counts">
            {[
              [
                CalendarCheck,
                "Today",
                slots.filter((s) => pending(s) && s.day === today).length,
              ],
              [Clock3, "Pending", counts.pending],
              [CircleCheck, "Completed", counts.complete],
            ].map(([Icon, title, value]) => {
              const Glyph = Icon as typeof CalendarCheck;
              return (
                <div key={String(title)}>
                  <Glyph />
                  <span>{String(title)}</span>
                  <b>{String(value)}</b>
                </div>
              );
            })}
          </div>
          <small>
            All saved weeks · Today counts pending visits · {counts.demos} demo
            completions included
          </small>
          <div className="switcher">
            {[
              ["priority", "Priority Outlets"],
              ["scheduled", "Scheduled Visits"],
              ["active", "Active Visits"],
            ].map(([key, name]) => (
              <Link
                key={key}
                to={"/field-visits?tab=" + key}
                aria-current={tab === key ? "page" : undefined}
              >
                {name}
              </Link>
            ))}
          </div>
          {tab === "active" ? (
            active ? (
              <Active
                entry={active}
                bdm={bdm.bdm_code}
                r={find(active.outlet_code)}
              />
            ) : (
              <p className="panel">No visits in progress.</p>
            )
          ) : tab === "scheduled" ? (
            <>
              {week && (
                <Link to="/field-visits?tab=scheduled">
                  {period(week)} · Show all weeks
                </Link>
              )}
              {buckets.map(([id, title]) => {
                const group = list.filter((s) => bucket(s) === id);
                return (
                  <section key={id} className="stack">
                    <h2>
                      {title} · {group.length}
                    </h2>
                    {!group.length && id === "today" && (
                      <small>No Visits Scheduled for today.</small>
                    )}
                    <div className="field-grid">
                      {group.map((s) => (
                        <SlotCard
                          key={s.week + s.outlet_code}
                          slot={s}
                          entries={entries}
                          r={find(s.outlet_code)}
                        />
                      ))}
                    </div>
                  </section>
                );
              })}
            </>
          ) : (
            <Priority
              key={String(selecting)}
              selecting={selecting}
              rows={rows}
              slots={slots}
              active={active}
            />
          )}
        </>
      )}
    </div>
  );
}
