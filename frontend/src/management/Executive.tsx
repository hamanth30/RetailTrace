import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { label } from "../api";
import type { Props, Candidate } from "./types";

const format = (n: number | string | null) =>
  n == null ? "—" : Number(n).toLocaleString("en-IN");
const month = (d: string) => label(d, true).slice(2);
export default function Executive({ data, q, change }: Props) {
  const { activity: a, history: h, months } = data;
  const latest = months.at(-1),
    previous = months.at(-2);
  const diff =
    latest?.value != null && previous?.value != null
      ? Number(latest.value) - Number(previous.value)
      : null;
  const mode = q.mode === "demo" ? "Demonstration" : "Field";
  return (
    <>
      <section className="stack">
        <div className="row spread wrap">
          <h2>{mode} activity</h2>
          <small>Server dates · {label(data.today, true)} IST</small>
        </div>
        <div className="mg-kpi">
          {(
            [
              ["Sessions started", a.started, { view: "evidence" }],
              [
                "Completed",
                a.completed,
                { view: "evidence", status: "completed" },
              ],
              [
                "Requires review",
                a.review,
                { view: "evidence", evidence: "review" },
              ],
              ["Open actions", a.open, { view: "followups", task: "open" }],
            ] as [string, number, Record<string, string>][]
          ).map(([name, n, filters]) => (
            <button key={name} disabled={!n} onClick={() => change(filters)}>
              <span>{name} ↗</span>
              <strong>{n}</strong>
            </button>
          ))}
        </div>
        <small>
          {a.active} in progress · {a.abandoned} abandoned · {a.planned} planned
          starts · {a.unplanned} unplanned starts · {a.overdue} overdue actions
        </small>
        {!a.started && <p>No matching sessions in this mode and period.</p>}
      </section>
      <section className="panel stack">
        <div className="row spread wrap">
          <h2>Historical performance</h2>
          <span className="pill">Through {label(data.reference, true)}</span>
        </div>
        <div className="mg-kpi">
          {Object.entries({
            BDMs: data.managers.length,
            Outlets: h.outlets,
            "Positive billing": h.positive,
            "No positive observed": h.without_positive,
            "Visits · May–Jul": h.visits,
            "Unique visited": h.unique,
            Ambiguous: h.ambiguous,
          }).map(([k, v]) => (
            <div key={k}>
              <small>{k}</small>
              <b>{format(v)}</b>
            </div>
          ))}
        </div>
        <h3>Recorded billing value · Feb–Jul 2026</h3>
        <p>
          {latest && month(latest.month)} · {format(latest?.value ?? null)}{" "}
          {diff !== null && previous && (
            <>
              ({diff > 0 ? "+" : ""}
              {format(diff)} vs {month(previous.month)})
            </>
          )}{" "}
          · Currency unspecified. Monthly outlet samples vary.
        </p>
        {months.some((r) => r.value != null) ? (
          <div className="mg-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={months.map((m) => ({
                  ...m,
                  value: m.value == null ? null : Number(m.value),
                  name: month(m.month).slice(0, 3),
                }))}
              >
                <CartesianGrid vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="name" tickLine={false} />
                <YAxis
                  width={48}
                  tickFormatter={(x) =>
                    Intl.NumberFormat("en", { notation: "compact" }).format(x)
                  }
                />
                <Tooltip />
                <Bar
                  dataKey="value"
                  fill="#0f766e"
                  radius={[5, 5, 0, 0]}
                  isAnimationActive={false}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p>No billing observations.</p>
        )}
        <div className="mg-scroll" tabIndex={0}>
          <table>
            <caption>Monthly observations · missing means unknown</caption>
            <thead>
              <tr>
                {[
                  "Month",
                  "Value",
                  "Units",
                  "Recorded",
                  "Positive",
                  "Zero",
                  "Missing",
                ].map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {months.map((m) => (
                <tr key={m.month}>
                  {[
                    month(m.month),
                    format(m.value),
                    format(m.units),
                    m.recorded,
                    m.positive,
                    m.zero,
                    m.missing,
                  ].map((x, i) => (
                    <td key={i}>{x}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <details>
          <summary>Latest month by territory and outlet type</summary>
          {["reporting_town", "type"].map((g) => (
            <div className="mg-scroll" key={g} tabIndex={0}>
              <table>
                <thead>
                  <tr>
                    {[
                      g === "type" ? "Type" : "Territory",
                      "Outlets",
                      "Value",
                      "Units",
                      "Positive",
                      "Missing",
                    ].map((x) => (
                      <th key={x}>{x}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.breakdown
                    .filter((r) => r.group === g)
                    .map((r) => (
                      <tr key={r.name}>
                        <td>{r.name}</td>
                        <td>{r.outlets}</td>
                        <td>{format(r.value)}</td>
                        <td>{format(r.units)}</td>
                        <td>{r.positive}</td>
                        <td>{r.missing}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          ))}
        </details>
      </section>
      <h2>Priority coverage · {label(data.reference, true)}</h2>
      <small>
        Policy 3.0 · Ranked within candidate territory and category. Unaddressed
        means neither on a non-cancelled schedule nor completed in the selected
        session scope.
      </small>
      <div className="mg-grid">
        {["recovery", "coverage"].map((category) => (
          <article className="panel stack" key={category}>
            <h3>
              {category === "recovery"
                ? "Business Recovery"
                : "Coverage and Discovery"}
            </h3>
            {data.priorities
              .filter((p) => p.category === category && p.count > 0)
              .map((p) => (
                <button
                  className="mg-line"
                  key={p.band}
                  onClick={() =>
                    change({ category, band: p.band, coverage: "" })
                  }
                >
                  <b>
                    {p.band} · {p.count} ↗
                  </b>
                  <small>
                    {p.scheduled} scheduled · {p.completed} completed ·{" "}
                    {p.unaddressed} unaddressed
                  </small>
                </button>
              ))}
          </article>
        ))}
      </div>
      <div className="row spread wrap">
        <h3>
          <span id="candidates">{q.band || "All"}</span> ·{" "}
          {q.category || "Both categories"} ({data.total})
        </h3>
        <select
          aria-label="Coverage status"
          value={q.coverage || ""}
          onChange={(e) => change({ coverage: e.target.value })}
        >
          <option value="">All outlets</option>
          {["scheduled", "completed", "unaddressed"].map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <button
          onClick={() => change({ band: "", category: "", coverage: "" })}
        >
          Clear band
        </button>
      </div>
      <div className="mg-grid">
        {(data.records as Candidate[]).map((r) => (
          <article key={r.outlet_code} className="panel stack">
            <b>
              {r.outlet_code} · {r.priority} · {r.category} #{r.rank ?? "—"}
            </b>
            <small>
              {r.candidate} · {r.assignment} ·{" "}
              {r.scheduled ? "Scheduled" : "Unscheduled"} ·{" "}
              {r.completed ? "Completed" : "No matching completion"}
            </small>
            <p>{r.reason}</p>
          </article>
        ))}
      </div>
    </>
  );
}
