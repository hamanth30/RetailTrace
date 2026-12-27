import { Activity } from "./VisitLinks";
import { useState, useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  ArrowRight,
  CalendarDays,
  History,
  MessageSquareText,
  Store,
} from "lucide-react";
import {
  CartesianGrid,
  LineChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { type Rec, type Plan, label, useData } from "./api";
import { Feedback, PriorityDetails, Assignment } from "./Recommendations";
import "./profile.css";

type Month = { month: string; value: string | null; units: number | null };
type Visit = {
  visit_id: string;
  bdm_code: string;
  visit_date: string;
  check_in: string | null;
  duration_mins: number | null;
  purpose: string | null;
  remarks: string | null;
};
type Detail = Rec & {
  candidate: string | null;
  evidence_present: number;
  evidence_total: number;
  billing: Rec["billing"] & {
    change: string | null;
    observed_months: number;
    prior_months: number;
    prior_average: string | null;
    status: string;
  };
  visits: Rec["visits"] & { count: number };
};
type Intelligence = {
  recommendation: Detail;
  town: string;
  status: string | null;
  credit_days: string | null;
  registered_location: boolean;
  months: Month[];
  timeline: Visit[];
  preparation: {
    version: string;
    questions: { id: string; text: string; purpose: string }[];
  };
  gaps: string[];
};
function amount(value: string | null) {
  return value === null
    ? "Unavailable"
    : Number(value).toLocaleString("en-GB", { maximumFractionDigits: 2 });
}
function monthName(day: string, short = false) {
  return new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", {
    month: short ? "short" : "long",
    year: short ? undefined : "numeric",
    timeZone: "UTC",
  });
}

function Billing({ months, r }: { months: Month[]; r: Detail }) {
  const [metric, setMetric] = useState<"value" | "units">("value");
  const b = r.billing,
    potential = r.factors.find((f) => f.name === "potential");
  const data = months.map((m) => ({
    ...m,
    name: monthName(m.month, true),
    n: m[metric] === null ? null : Number(m[metric]),
  }));
  return (
    <section className="panel billing">
      <div className="row spread">
        <h2>Billing performance</h2>
        <small>{b.observed_months} months observed</small>
      </div>
      <div className="periods">
        {months.slice(-2).map((m) => (
          <div key={m.month}>
            <small>{monthName(m.month)}</small>
            <strong>{amount(m.value)}</strong>
            <p>{m.units === null ? "Units unavailable" : m.units + " units"}</p>
          </div>
        ))}
      </div>
      <div className="change">
        {b.change === null ? (
          "Change unavailable"
        ) : (
          <>
            Change{" "}
            <b>
              {Number(b.change) > 0 ? "+" : ""}
              {amount(b.change)}
            </b>
          </>
        )}{" "}
        ·{" "}
        {b.percent === null ? (
          b.status === "zero_baseline" ? (
            "No percentage from zero"
          ) : (
            "Percentage unavailable"
          )
        ) : (
          <b>{b.percent}%</b>
        )}
      </div>
      <div className="row spread">
        <h3>Six-month history</h3>
        <div className="row">
          {(["value", "units"] as const).map((k) => (
            <button
              key={k}
              aria-pressed={metric === k}
              onClick={() => setMetric(k)}
            >
              {k === "value" ? "Amount" : "Units"}
            </button>
          ))}
        </div>
      </div>
      {b.observed_months === 0 && (
        <p>No billing records in this historical extract.</p>
      )}
      <div
        className="plot"
        aria-label="Six calendar months. Exact values follow the chart."
      >
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <LineChart
            data={data}
            margin={{ top: 14, left: 0, right: 17, bottom: 3 }}
          >
            <CartesianGrid
              vertical={false}
              stroke="#e2e8f0"
              strokeDasharray="4 4"
            />
            <XAxis
              dataKey="name"
              interval={0}
              tickLine={false}
              axisLine={false}
              tick={{ fontSize: 11 }}
            />
            <YAxis
              width={44}
              tick={{ fontSize: 10 }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(n) =>
                Intl.NumberFormat("en", { notation: "compact" }).format(n)
              }
            />
            <Tooltip
              filterNull={false}
              content={({ active, label: tick }) => {
                const m = data.find((v) => v.name === tick);
                return active && m ? (
                  <div className="tip">
                    {monthName(m.month)}
                    <br />
                    Amount · {amount(m.value)}
                    <br />
                    Units · {m.units ?? "Unavailable"}
                  </div>
                ) : null;
              }}
            />
            <Line
              dataKey="n"
              type="linear"
              connectNulls={false}
              stroke="#0f766e"
              strokeWidth={2.5}
              isAnimationActive={false}
              dot={{ r: 4, fill: "#fff" }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="stripMonths">
        {data.map((m) => (
          <span
            key={m.month}
            className={m.n === null ? "gap" : m.n === 0 ? "zero" : ""}
          >
            {m.name}
            <b>{m.n === null ? "N/A" : m.n === 0 ? "Zero" : "●"}</b>
          </span>
        ))}
      </div>
      <small>● Observed · Zero recorded · N/A unavailable</small>
      <details>
        <summary>Exact monthly values</summary>
        <table>
          <thead>
            <tr>
              <th>Month</th>
              <th>Amount</th>
              <th>Units</th>
            </tr>
          </thead>
          <tbody>
            {months.map((m) => (
              <tr key={m.month}>
                <td>{monthName(m.month)}</td>
                <td>{amount(m.value)}</td>
                <td>{m.units ?? "Unavailable"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
      <p>
        Prior average <b>{amount(b.prior_average)}</b> across {b.prior_months}{" "}
        earlier months. Historical potential{" "}
        {potential ? potential.points + " points" : "unavailable"}.
      </p>
      <small>
        Currency unconfirmed. Billing period closure is unconfirmed.
      </small>
    </section>
  );
}
function Timeline({ events, r }: { events: Visit[]; r: Detail }) {
  return (
    <section className="panel timeline">
      <h2>
        <History /> Historical visits · {r.visits.count}
      </h2>
      <p>
        {r.visits.last
          ? label(r.visits.last, true) +
            " · " +
            r.visits.days +
            " days before the " +
            label(r.reference_date, true) +
            " snapshot."
          : "No recorded visits in the extract."}{" "}
        Historical logs have no GPS evidence.
      </p>
      {events.map((v) => (
        <article key={v.visit_id}>
          <div className="row spread">
            <b>{label(v.visit_date, true)}</b>
            <small>
              {v.bdm_code} · {v.visit_id}
            </small>
          </div>
          <p>{v.purpose || "Purpose unavailable"}</p>
          <small>
            {v.check_in?.slice(0, 5) ?? "Time unavailable"} ·{" "}
            {v.duration_mins === null
              ? "Duration unavailable"
              : v.duration_mins + " min"}
          </small>
          {v.remarks ? (
            <details>
              <summary>Historical remark</summary>
              <p className="private">{v.remarks}</p>
            </details>
          ) : (
            <p>Remarks unavailable</p>
          )}
        </article>
      ))}
    </section>
  );
}
function BeatContext({
  code,
  bdm,
  week,
  plan,
  dirty,
  retry,
  error,
}: {
  code: string;
  bdm: string;
  week: string;
  plan?: Plan;
  dirty: boolean;
  retry: () => void;
  error?: string;
}) {
  const item = plan?.items.find((s) => s.outlet_code === code);
  return (
    <section className="panel beat-context">
      <h2>
        <CalendarDays />
        Weekly Visit Plan
      </h2>
      <small>
        {bdm} · Week of {label(week, true)} ·{" "}
        {dirty
          ? "Unsaved draft"
          : plan?.revision
            ? "Saved schedule"
            : "Planning"}
      </small>
      {!plan ? (
        <Feedback retry={retry} error={error} />
      ) : item ? (
        <>
          <strong>
            {item.completion
              ? item.completion === "demo"
                ? "Demo completed"
                : "Completed"
              : item.cancel
                ? "Cancelled"
                : item.original && item.original !== item.day
                  ? "Date changed"
                  : (item.status ?? "Draft")}{" "}
            · {label(item.day, true)}
          </strong>
          <p>Selection · {item.source}</p>
          {item.history?.map((h, i) => (
            <p key={i}>
              {h.action === "rescheduled"
                ? "Moved from " + label(h.from) + " to " + label(h.to)
                : "Cancelled for " + label(h.from)}
            </p>
          ))}
        </>
      ) : (
        <p>
          {plan.revision || dirty
            ? "No visit scheduled for this outlet this week."
            : "No Visits Scheduled"}
        </p>
      )}
      <Link to="/beat" className="row">
        Open Weekly Visit Plan <ArrowRight />
      </Link>
    </section>
  );
}

export default function Profile(props: Parameters<typeof BeatContext>[0]) {
  const { code, bdm } = props,
    location = useLocation(),
    nav = useNavigate();
  const valid = /^OA[0-9]{4}$/.test(code);
  const result = useData<Intelligence>(
    valid ? "/outlets/" + code + "/intelligence" : "",
  );
  const data = result.data;
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [code]);
  const back = (
    <button
      className="link"
      onClick={() => (location.state?.from ? nav(-1) : nav("/outlets"))}
    >
      <ArrowLeft />
      Back to {location.state?.from || "Outlets"}
    </button>
  );
  if (!valid || result.error === "Record unavailable")
    return (
      <>
        {back}
        <h1>Outlet unavailable</h1>
        <p>Check the outlet code or choose another outlet.</p>
      </>
    );
  if (!data)
    return (
      <>
        {back}
        <Feedback {...result} loading="Loading outlet history…" />
      </>
    );
  const r = data.recommendation;
  return (
    <div className="profile">
      {back}
      <div className="inline">
        <span className="eyebrow">
          {r.outlet_code} · {r.reporting_town}
        </span>
        <span className={"tag " + r.priority}>
          {r.priority} · {r.score ?? "Review"}
        </span>
        <b>
          #{r.rank ?? "—"} {r.category}
        </b>
      </div>
      <h1 className="private">{r.outlet_name?.trim() || r.outlet_code}</h1>
      <p>
        {r.type} · {data.status || "Status unavailable"} ·{" "}
        <Assignment row={r} /> · {r.candidate ?? "No candidate"}
      </p>
      {r.candidate !== bdm && (
        <p className="warning">
          Outside the selected BDM’s inferred territory.
        </p>
      )}
      {r.assignment === "Ambiguous" && (
        <p className="warning">
          Confirm responsibility before planning a visit.
        </p>
      )}
      {r.candidate === bdm && (
        <Link
          className="primary row"
          to={"/visits/" + code + "?week=" + props.week}
        >
          Start or resume visit
        </Link>
      )}
      <Activity bdm={bdm} outlet={code} />
      <div className="brief">
        <small>Historical snapshot · {label(r.reference_date, true)}</small>
        <strong>{r.focus}</strong>
        <p>
          {r.visits.days === null
            ? "No recorded visits"
            : r.visits.days + " days between last visit and snapshot"}{" "}
          · {r.evidence_present}/{r.evidence_total} scoring inputs available
        </p>
        <details>
          <summary>Why this priority? · Policy {r.policy_version}</summary>
          <PriorityDetails r={r} />
        </details>
      </div>
      <div className="profile-grid">
        <Billing months={data.months} r={r} />
        <section className="panel prepare">
          <h2>
            <MessageSquareText />
            Conversation preparation
          </h2>
          <small>
            {r.type} · Guidance only · v{data.preparation.version}
          </small>
          <ol>
            {data.preparation.questions.map((q, i) => (
              <li key={q.id}>
                <b>{i + 1}</b>
                <div>
                  <strong>{q.purpose}</strong>
                  <p>{q.text}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>
        <Timeline events={data.timeline} r={r} />
        <div className="rail">
          <BeatContext {...props} />
          <section className="panel">
            <h2>
              <Store />
              Outlet details
            </h2>
            <p>
              Source town · {data.town}
              <br />
              Reporting town · {r.reporting_town}
              <br />
              Credit terms (days) · {data.credit_days ?? "Unavailable"}
              <br />
              Registered location ·{" "}
              {data.registered_location ? "Available" : "Unavailable"}
            </p>
            {data.gaps.length > 0 && (
              <details>
                <summary>Data gaps · {data.gaps.length}</summary>
                {data.gaps.map((s) => (
                  <p key={s}>{s}</p>
                ))}
              </details>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}
