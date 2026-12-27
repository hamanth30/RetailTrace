import { Link } from "react-router-dom";
import { useContext } from "react";
import { WeekContext, OutletLink } from "./OutletLink";
import { useState } from "react";
import {
  ChevronDown,
  Check,
  Plus,
  Search,
  SlidersHorizontal,
  TriangleAlert,
  ArrowDownRight,
  Clock3,
  ChevronRight,
  ChevronLeft,
} from "lucide-react";
import { type Rec, type Summary, label, useData } from "./api";

export function Feedback({
  error,
  retry,
  loading = "Loading…",
}: {
  error?: string;
  retry: () => void;
  loading?: string;
}) {
  return (
    <div className="feedback" role="status">
      {error || loading}
      {error && <button onClick={retry}>Retry</button>}
    </div>
  );
}
export function Assignment({ row }: { row: Rec }) {
  return (
    <span className={row.assignment === "Ambiguous" ? "warning" : "muted"}>
      {row.assignment === "Ambiguous" && <TriangleAlert />}
      {row.assignment} territory
    </span>
  );
}
export function Explanation({ code }: { code: string }) {
  const data = useData<Rec>("/outlets/" + code + "/priority");
  const r = data.data;
  if (!r) return <Feedback {...data} />;
  return <PriorityDetails r={r} />;
}
export function PriorityDetails({ r }: { r: Rec }) {
  const amount = (p: typeof r.billing.current) =>
    p
      ? Number(p.value).toLocaleString("en-GB") + " · " + p.units + " units"
      : "Unavailable";
  return (
    <div className="why">
      <b>
        {r.category === "recovery" ? "Recovery" : "Coverage"} · Rank{" "}
        {r.rank ?? "unavailable"} · Policy {r.policy_version}
      </b>
      <p>
        Previous month: {amount(r.billing.previous)}
        <br />
        Reference month: {amount(r.billing.current)}
      </p>
      {r.reasons.map((s) => (
        <p key={s}>{s}</p>
      ))}
      <div className="inline">
        {r.factors.map((f) => (
          <span className="pill" key={f.name}>
            {f.name.replace("_", " ")} +{f.points}
          </span>
        ))}
      </div>
      {r.missing_evidence.length > 0 && (
        <p>
          Missing evidence: {r.missing_evidence.join(", ").replaceAll("_", " ")}
        </p>
      )}
      <p>Discuss: {r.focus}</p>
    </div>
  );
}
function Card({
  row: r,
  added,
  add,
  manual,
}: {
  row: Rec;
  added: boolean;
  add: () => void;
  manual: boolean;
}) {
  const [open, toggle] = useState(false);
  const week = useContext(WeekContext);
  const pct = r.billing.percent;
  return (
    <article className="card">
      <div className="row spread">
        <div className="inline">
          <span className={"tag " + r.priority}>
            {r.priority} · {r.score ?? "—"}
          </span>
          <small>
            #{r.rank ?? "—"} {r.category}
          </small>
        </div>
        <small>{r.outlet_code}</small>
      </div>
      <h3>
        <OutletLink code={r.outlet_code}>
          {r.outlet_name?.trim() || r.outlet_code}
        </OutletLink>
      </h3>
      <div className="meta">
        {r.type} · {r.reporting_town} · <Assignment row={r} />
      </div>
      {!manual && (
        <>
          <div className="evidence">
            <span>
              {pct !== null && Number(pct) < 0 && <ArrowDownRight />}
              {pct !== null
                ? Number(pct).toLocaleString("en", {
                    maximumFractionDigits: 2,
                  }) + "% billing"
                : !r.billing.current || !r.billing.previous
                  ? "Billing comparison unavailable"
                  : "Zero baseline"}
            </span>
            <span>
              <Clock3 />
              {r.visits.last
                ? label(r.visits.last) + " · " + r.visits.days + " days prior"
                : "No visit recorded"}
            </span>
          </div>
          <p className="reason">
            {r.reasons.find((x) => !x.startsWith("Confirm territory"))}
          </p>
          <p>{r.focus}</p>
        </>
      )}
      {manual && (
        <Link
          className="link"
          to={"/visits/" + r.outlet_code + "?week=" + week}
        >
          Start or resume visit
        </Link>
      )}
      {open && <Explanation code={r.outlet_code} />}
      <footer className="row spread">
        <button
          className="link"
          aria-expanded={open}
          onClick={() => toggle(!open)}
        >
          Why this outlet <ChevronDown />
        </button>
        <button className="add" disabled={added} onClick={add}>
          {added ? (
            <>
              <Check />
              In plan
            </>
          ) : (
            <>
              <Plus />
              Schedule Visit
            </>
          )}
        </button>
      </footer>
    </article>
  );
}
type Props = {
  path: string;
  manual: boolean;
  rows: Rec[];
  codes: string[];
  add: (row: Rec) => void;
  category: Rec["category"];
  change: (v: Rec["category"]) => void;
};
export function Recommendations({
  path,
  manual,
  rows,
  codes,
  add,
  category,
  change,
}: Props) {
  const [filters, set] = useState<Record<string, string>>({});
  const [show, expand] = useState(false);
  const [page, move] = useState(0);
  const params = new URLSearchParams(manual ? {} : { category });
  Object.entries(filters).forEach(([k, v]) => {
    if (v) params.set(k, v);
  });
  const query = useData<Rec[]>(
    path + "?" + params + "&limit=6&offset=" + 6 * page,
  );
  const summary = useData<Summary>(path + "/summary?" + params);
  const count = summary.data?.total;
  const options = (key: "reporting_town" | "type") =>
    Array.from(new Set(rows.map((r) => r[key]))).sort();
  const update = (key: string, value: string) => {
    set({ ...filters, [key]: value });
    move(0);
  };
  const reset = () => {
    set({});
    move(0);
  };
  const choices: [string, string, string[]][] = [
    ["priority", "Priority", ["High", "Medium", "Low", "Review"]],
    ["outlet_type", "Outlet type", options("type")],
    ["town", "Town", options("reporting_town")],
    ["assignment", "Assignment", ["Inferred", "Ambiguous"]],
  ];
  const has = Object.values(filters).some(Boolean);
  return (
    <section className="recommend">
      <div className="row spread">
        <h2>{manual ? "Outlet directory" : "Recommended visits"}</h2>
        <small aria-live="polite">
          {count !== undefined ? count + " outlets" : ""}
        </small>
      </div>
      {!manual && (
        <div className="tabs">
          {(["recovery", "coverage"] as const).map((c) => (
            <button
              key={c}
              aria-pressed={c === category}
              onClick={() => {
                change(c);
                move(0);
              }}
            >
              {c === "recovery" ? "Business recovery" : "Coverage & discovery"}
            </button>
          ))}
        </div>
      )}
      <div className="row tools">
        <label className="search">
          <Search />
          <input
            type="search"
            maxLength={100}
            value={filters.q || ""}
            onChange={(e) => update("q", e.target.value)}
            placeholder="Search name or code"
            aria-label="Search name or code"
          />
        </label>
        <button onClick={() => expand(!show)} aria-expanded={show}>
          <SlidersHorizontal />
          Filters
        </button>
      </div>
      {show && (
        <div className="filtergrid">
          {choices.map(([key, title, values]) => (
            <label key={key}>
              {title}
              <select
                value={filters[key] || ""}
                onChange={(e) => update(key, e.target.value)}
              >
                <option value="">All</option>
                {values.map((value) => (
                  <option key={value}>{value}</option>
                ))}
              </select>
            </label>
          ))}
        </div>
      )}
      {has && (
        <div className="inline">
          {Object.entries(filters)
            .filter(([, v]) => v)
            .map(([k, v]) => (
              <button className="pill" key={k} onClick={() => update(k, "")}>
                {v} ×
              </button>
            ))}
          <button className="link" onClick={reset}>
            Reset filters
          </button>
        </div>
      )}
      {query.error || summary.error ? (
        <Feedback
          error="Recommendations unavailable."
          retry={() => {
            query.retry();
            summary.retry();
          }}
        />
      ) : !query.data || count === undefined ? (
        <p role="status">Loading recommendations…</p>
      ) : !count ? (
        <p className="feedback">
          {!rows.length
            ? "No eligible outlets."
            : "No matches. Try another filter."}
        </p>
      ) : (
        <>
          <div className="cards">
            {query.data.map((r) => (
              <Card
                key={r.outlet_code}
                row={r}
                manual={manual}
                added={codes.includes(r.outlet_code)}
                add={() => add(r)}
              />
            ))}
          </div>
          <div className="row spread pager">
            <button disabled={!page} onClick={() => move(page - 1)}>
              <ChevronLeft />
              Previous
            </button>
            Page {page + 1} of {Math.ceil(count / 6)}
            <button
              disabled={6 * (page + 1) >= count}
              onClick={() => move(page + 1)}
            >
              Next
              <ChevronRight />
            </button>
          </div>
        </>
      )}
    </section>
  );
}
