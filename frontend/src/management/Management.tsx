import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { SlidersHorizontal, RotateCcw } from "lucide-react";
import { useData, type BDM } from "../api";
import { Feedback } from "../Recommendations";
import { period } from "../schedule";
import type { Report } from "./types";
import Executive from "./Executive";
import { Activity, Evidence, Followups } from "./Records";
import "./management.css";

const tabs = {
  overview: "Executive Overview",
  activity: "BDM Activity",
  evidence: "Visit Evidence",
  insights: "Business Insights",
  followups: "Follow-up Monitoring",
};
export default function Management({ staff }: { staff: BDM[] }) {
  const [params, set] = useSearchParams();
  const q = Object.fromEntries(params);
  const view = q.view || "overview";
  const response = useData<Report>(
    "/management/overview?" +
      new URLSearchParams(
        [...params].filter(([k]) => k !== "plansOnly"),
      ).toString(),
  );
  const data = response.data;
  const [expanded, expand] = useState(() => window.innerWidth >= 700);
  useEffect(() => {
    if (!data) return;
    const target =
      view === "overview" && (q.band || q.offset || q.coverage)
        ? "candidates"
        : view === "insights" && q.topic
          ? "supporting"
          : view === "activity" && q.offset
            ? "weekly"
            : null;
    if (target) document.getElementById(target)?.scrollIntoView();
  }, [data, view, q.band, q.coverage, q.topic, q.offset]);
  const prev = useRef<Report | undefined>(undefined);
  useEffect(() => {
    if (data) prev.current = data;
  }, [data]);
  const options = data || prev.current;
  const rangeError = q.start && q.end && q.start > q.end;
  function change(values: Record<string, string>) {
    const next: Record<string, string> = {
      ...q,
      offset: "",
      session: "",
      outlet: "",
      ...values,
    };
    if (values.view && !values.plansOnly) delete next.plansOnly;
    if (values.view)
      for (const k of [
        "topic",
        "outcome",
        "task",
        "due",
        "category",
        "band",
        "coverage",
      ])
        if (!(k in values)) delete next[k];
    if (values.mode) {
      delete next.evidence;
      delete next.outcome;
      delete next.topic;
    }
    set(Object.fromEntries(Object.entries(next).filter(([, v]) => v)));
  }
  function pick(
    k: string,
    title: string,
    items: string[],
    format = (x: string) => x,
  ) {
    return (
      <label>
        {title}
        <select
          value={q[k] || ""}
          onChange={(e) => change({ [k]: e.target.value })}
        >
          <option value="">All</option>
          {items.map((x) => (
            <option key={x} value={x}>
              {format(x)}
            </option>
          ))}
        </select>
      </label>
    );
  }
  function date(k: string, title: string) {
    return (
      <label>
        {title}
        <input
          type="date"
          value={q[k] || ""}
          onChange={(e) => change({ [k]: e.target.value })}
        />
      </label>
    );
  }
  const start = Number(q.offset || 0),
    size = Number(q.limit || 10);
  const props = data && { q, change, data };
  return (
    <div className="mg stack">
      <div className="row spread wrap">
        <div>
          <small className="eyebrow">MANAGER WORKSPACE · READ ONLY</small>
          <h1>Management Overview</h1>
        </div>
        <label>
          Session mode
          <select
            value={q.mode || "field"}
            onChange={(e) => change({ mode: e.target.value })}
          >
            <option value="field">Field mode</option>
            <option value="demo">Demo only</option>
          </select>
        </label>
      </div>
      <small>
        Organization-wide reporting. Business records are read only.
      </small>
      <div className="mg-tabs">
        {Object.entries(tabs).map(([v, title]) => (
          <button
            key={v}
            aria-pressed={!q.plansOnly && v === view}
            onClick={() => change({ view: v })}
          >
            {title}
          </button>
        ))}
        <button
          aria-pressed={!!q.plansOnly}
          onClick={() => change({ view: "activity", plansOnly: "1" })}
        >
          Visit Plan Monitoring
        </button>
      </div>
      <div className="panel stack">
        <div className="row spread wrap">
          <button
            className="link"
            aria-expanded={expanded}
            onClick={() => expand(!expanded)}
          >
            <SlidersHorizontal /> Report filters {expanded ? "-" : "+"}
          </button>
          <button
            className="link"
            onClick={() => set({ view: view in tabs ? view : "overview" })}
          >
            <RotateCcw /> Reset filters
          </button>
        </div>
        {!expanded && (
          <small>
            {[
              "bdm",
              "territory",
              "kind",
              "week",
              "start",
              "end",
              "status",
              "linkage",
              "evidence",
            ]
              .map((k) => q[k])
              .filter(Boolean)
              .join(" / ") || "All territories and dates"}
          </small>
        )}
        <div className="stack" hidden={!expanded}>
          <div className="mg-filters">
            {pick(
              "bdm",
              "BDM",
              staff.map((b) => b.bdm_code),
            )}
            {pick(
              "territory",
              "Territory",
              [...new Set(staff.map((b) => b.territory))].sort(),
            )}
            {pick("kind", "Outlet type", options?.types || [])}
            {pick("week", "Planning week", options?.weeks || [], period)}
          </div>
          <details>
            <summary>
              Visit filters · IST{" "}
              {["start", "end", "linkage", "status", "evidence"]
                .map((k) => q[k])
                .filter(Boolean)
                .join(" · ")}
            </summary>
            <div className="mg-filters">
              {date("start", "Started from")}
              {date("end", "Started through")}
              {pick("status", "Visit status", [
                "active",
                "completed",
                "abandoned",
              ])}
              {pick("linkage", "Visit plan", ["planned", "unplanned"])}
              {pick("evidence", "Evidence", [
                "review",
                ...(q.mode === "demo"
                  ? [
                      "Demonstration signals",
                      "Demonstration incomplete",
                      "Demonstration conflict",
                    ]
                  : [
                      "Multiple signals",
                      "Incomplete evidence",
                      "Conflicting evidence",
                    ]),
              ])}
            </div>
          </details>
          <small>
            BDM and territory apply throughout. Outlet type filters outlets and
            visits. Week selects whole plans and linked sessions. Visit filters
            apply to sessions and their actions.{" "}
            {q.mode === "demo"
              ? "Simulated activity only."
              : "Field sessions only."}
          </small>
        </div>
      </div>
      {rangeError ? (
        <p role="alert">Choose a start date on or before the end date.</p>
      ) : !data || !props ? (
        <Feedback {...response} />
      ) : (
        <>
          {view === "overview" ? (
            <Executive {...props} />
          ) : view === "activity" ? (
            <Activity {...props} />
          ) : view === "followups" ? (
            <Followups {...props} />
          ) : (
            <Evidence {...props} />
          )}
          {!data.total || !data.records.length ? (
            <p className="panel">
              No matching{" "}
              {view === "overview"
                ? "outlets"
                : view === "activity"
                  ? "saved plans"
                  : view === "followups"
                    ? "follow-ups"
                    : view === "insights"
                      ? "completed conversations"
                      : "visits"}
              . Try another period or reset filters.
            </p>
          ) : (
            <div className="row spread wrap">
              <button
                disabled={!start}
                onClick={() =>
                  change({ offset: String(Math.max(0, start - size)) })
                }
              >
                Previous
              </button>
              <small>
                {start + 1}–{Math.min(start + size, data.total)} of {data.total}
              </small>
              <button
                disabled={start + size >= data.total}
                onClick={() => change({ offset: String(start + size) })}
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
