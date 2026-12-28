import { FieldVisits, PlannerTabs } from "./FieldVisits";
import { Activity, Followups, Start } from "./VisitLinks";
import Guided from "./Guided";
import { WeekContext } from "./OutletLink";
import { lazy, Suspense, useEffect, useState } from "react";
import { useMatch, NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  ChartColumn,
  ClipboardList,
  History,
  MapPin,
  ArrowRight,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  LayoutDashboard,
  MapPinned,
  Store,
  TrendingDown,
  Compass,
  Route,
  Users,
  TriangleAlert,
} from "lucide-react";
import {
  active,
  datePlus,
  dayName,
  draft,
  label,
  payload,
  request,
  startOf,
  useData,
  usePages,
  type BDM,
  type Config,
  type Plan,
  type Rec,
  type Summary,
} from "./api";
import { Feedback, Recommendations } from "./Recommendations";
import { Add, Capacity, Planner, Review } from "./Planner";

const Management = lazy(() => import("./management/Management"));
const Profile = lazy(() => import("./Profile"));
const links = [
  { to: "/", title: "Dashboard", icon: LayoutDashboard },
  { to: "/beat", title: "Outlet Visit Planner", icon: CalendarDays },
  { to: "/field-visits", title: "Field Visits", icon: MapPin },
  { to: "/outlets", title: "Outlets", icon: Store },
  { to: "/visit-history", title: "Visit History", icon: History },
  { to: "/followups", title: "Follow-ups", icon: ClipboardList },
  { to: "/management", title: "Management Overview", icon: ChartColumn },
];
function Brand() {
  return (
    <div className="brand">
      <Route />
      RetailTrace
    </div>
  );
}

export function App() {
  const staff = useData<BDM[]>("/bdms?limit=100"),
    config = useData<Config>("/planning-settings");
  const [code, select] = useState(() => localStorage.getItem("rt.bdm") || "");
  const bdm = staff.data?.find((b) => b.bdm_code === code);
  const choose = (v: string) => {
    localStorage.setItem("rt.bdm", v);
    select(v);
  };
  if (!staff.data || !config.data || !bdm)
    return (
      <main className="welcome">
        <section className="panel">
          <Brand />
          <h1>Plan your field week</h1>
          <p>Every outlet. Every visit. Every insight.</p>
          {!staff.data || !config.data ? (
            <Feedback
              loading="Connecting…"
              error={
                staff.error || config.error
                  ? "Directory unavailable"
                  : undefined
              }
              retry={() => {
                staff.retry();
                config.retry();
              }}
            />
          ) : !staff.data.length ? (
            <p>No managers available.</p>
          ) : (
            <>
              <label>
                Choose a demo BDM
                <select value="" onChange={(e) => choose(e.target.value)}>
                  <option value="" disabled>
                    Select your territory
                  </option>
                  {staff.data.map((b) => (
                    <option key={b.bdm_code} value={b.bdm_code}>
                      {b.territory} · {b.name} · {b.bdm_code}
                    </option>
                  ))}
                </select>
              </label>
              <small>Demo identity selection only. No sign-in.</small>
            </>
          )}
        </section>
      </main>
    );
  return (
    <Workspace
      key={code}
      staff={staff.data}
      bdm={bdm}
      choose={choose}
      config={config.data}
    />
  );
}

function Workspace({
  staff,
  bdm,
  choose,
  config,
}: {
  staff: BDM[];
  bdm: BDM;
  choose: (v: string) => void;
  config: Config;
}) {
  const [week, setWeek] = useState(() => {
    const q = new URLSearchParams(window.location.search).get("week");
    return startOf(
      q && /^\d{4}-\d{2}-\d{2}$/.test(q) && Number.isFinite(Date.parse(q))
        ? q
        : config.today,
      config.week_start,
    );
  });
  const profileCode = useMatch("/outlets/:outletCode")?.params.outletCode;
  const location = useLocation(),
    nav = useNavigate();
  const visit = useMatch("/visits/:id")?.params.id;
  const tasks = location.pathname === "/followups";
  const field = ["/field-visits", "/visit-history", "/beat/saved"].includes(
    location.pathname,
  );
  const management = location.pathname === "/management";
  const special = management || profileCode || visit || tasks || field;
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname, location.search]);
  const code = bdm.bdm_code;
  const path = "/bdms/" + code + "/recommendations",
    planPath = "/bdms/" + code + "/beat-plans/" + week;
  const summary = useData<Summary>(special ? "" : path + "/summary");
  const directory = usePages<Rec>(special ? "" : path);
  const saved = useData<Plan>(
    management || field || tasks || visit ? "" : planPath,
  );
  const [edited, set] = useState<Plan>(),
    [confirmed, persist] = useState<Plan>();
  const plan = edited || confirmed || (saved.data && draft(saved.data));
  const rows = directory.data || [];
  const [category, change] = useState<Rec["category"]>("recovery");
  const [adding, add] = useState<Rec>(),
    [review, confirmPlan] = useState(false),
    [busy, wait] = useState(false);
  const [error, fail] = useState(""),
    [message, notify] = useState("");
  const dirty = !!edited;
  useEffect(() => {
    if (!dirty) return;
    function block(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = "";
    }
    window.addEventListener("beforeunload", block);
    return () => window.removeEventListener("beforeunload", block);
  }, [dirty]);
  const discard = () =>
    !dirty || window.confirm("Discard unsaved changes to this week?");
  function switchWeek(v: string) {
    if (v === week) return true;
    if (v && discard()) {
      set(undefined);
      persist(undefined);
      setWeek(v);
      notify("");
      fail("");
      return true;
    }
    return false;
  }
  function edit(p: Plan) {
    set(p);
    notify("");
    fail("");
  }
  async function save(ack: boolean, over: boolean) {
    if (!plan || busy) return;
    wait(true);
    fail("");
    try {
      const response = await request<Plan>(
        planPath,
        AbortSignal.timeout(25000),
        payload(plan, ack, over),
      );
      persist(draft(response));
      set(undefined);
      confirmPlan(false);
      notify("Week saved · revision " + response.revision);
    } catch (e) {
      fail(
        e instanceof Error
          ? e.message
          : "Save failed. Reload to check the latest revision.",
      );
    } finally {
      wait(false);
    }
  }
  const stats = summary.data;
  const current =
    links.find(
      (l) =>
        l.to ===
        (location.pathname === "/beat/saved" ? "/beat" : location.pathname),
    ) || links[0];
  const planner = current.to === "/beat",
    manual = current.to === "/outlets";
  const stops = plan?.items.filter(active) || [];
  const retry = () => {
    summary.retry();
    directory.retry();
    saved.retry();
  };
  const open = (row: Rec) => {
    if (plan) add(row);
    else notify("Load your plan before adding outlets.");
  };
  const next = (v: Rec["category"]) => {
    change(v);
    nav("/");
    document.getElementById("suggestions")?.scrollIntoView({ block: "start" });
  };
  return (
    <div className="shell">
      <aside>
        <Brand />
        <small>WORKSPACE</small>
        <nav>
          {links.map(({ to, title, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              aria-label={title}
              className={({ isActive }) =>
                isActive || (visit && to === "/field-visits") ? "active" : ""
              }
            >
              <Icon />
              <span className="nav-full">{title}</span>
              <span className="nav-short">
                {
                  (
                    {
                      "/": "Home",
                      "/beat": "Planner",
                      "/field-visits": "Field Visits",
                      "/outlets": "Outlets",
                      "/visit-history": "History",
                      "/followups": "Follow-ups",
                      "/management": "Manage",
                    } as Record<string, string>
                  )[to]
                }
              </span>
            </NavLink>
          ))}
        </nav>
        <div className="foot">
          <MapPinned />
          <b>{bdm.territory}</b>
          <p>Every outlet. Every visit. Every insight.</p>
        </div>
      </aside>
      <header>
        <Brand />
        <b>
          {visit
            ? "Guided visit"
            : tasks
              ? "Follow-ups"
              : profileCode
                ? "Outlet profile"
                : current.title}
        </b>
        <label className="identity">
          <Users />
          Demo BDM
          <select
            aria-label="Switch demo BDM"
            value={code}
            onChange={(e) => {
              if (
                (!visit ||
                  confirm("Switch BDM? Unsaved visit changes will be lost.")) &&
                discard()
              )
                choose(e.target.value);
            }}
          >
            {staff.map((b) => (
              <option key={b.bdm_code} value={b.bdm_code}>
                {b.name} · {b.bdm_code} · {b.territory}
              </option>
            ))}
          </select>
        </label>
      </header>
      <main className="content">
        <WeekContext.Provider value={week}>
          {management ? (
            <Suspense
              fallback={<p role="status">Loading management reports...</p>}
            >
              <Management staff={staff} />
            </Suspense>
          ) : field ? (
            <FieldVisits
              key={location.pathname}
              bdm={bdm}
              today={config.today}
              edit={(w) => {
                if (switchWeek(w)) {
                  if (!dirty) {
                    persist(undefined);
                    saved.retry();
                  }
                  nav("/beat?week=" + w);
                }
              }}
            />
          ) : tasks ? (
            <Followups bdm={code} />
          ) : visit ? (
            /^OA[0-9]{4}$/.test(visit) ? (
              <Start
                key={visit}
                outlet={visit}
                bdm={code}
                today={config.today}
                dirty={dirty}
              />
            ) : (
              <Guided
                key={visit}
                id={encodeURIComponent(visit)}
                bdm={code}
                refresh={() => {
                  persist(undefined);
                  saved.retry();
                }}
              />
            )
          ) : profileCode ? (
            <Suspense fallback={<p role="status">Loading profile...</p>}>
              <Profile
                key={profileCode}
                code={profileCode}
                bdm={code}
                week={week}
                plan={plan}
                dirty={dirty}
                retry={saved.retry}
                error={saved.error}
              />
            </Suspense>
          ) : (
            <>
              <div className="top">
                <div>
                  <div className="eyebrow">
                    Demo · {bdm.territory} · {code}
                  </div>
                  <h1>
                    {planner
                      ? "Weekly Visit Plan"
                      : manual
                        ? "Browse outlets"
                        : bdm.territory + " overview"}
                  </h1>
                </div>
                <div>
                  <small>Planning week · IST</small>
                  <div className="week">
                    <button
                      aria-label="Previous week"
                      onClick={() => switchWeek(datePlus(week, -7))}
                    >
                      <ChevronLeft />
                    </button>
                    <label>
                      <CalendarDays />
                      {label(week)} – {label(datePlus(week, 6), true)}
                      <input
                        aria-label="Select planning week"
                        type="date"
                        value={week}
                        onChange={(e) =>
                          e.target.value &&
                          switchWeek(startOf(e.target.value, config.week_start))
                        }
                      />
                    </label>
                    <button
                      aria-label="Next week"
                      onClick={() => switchWeek(datePlus(week, 7))}
                    >
                      <ChevronRight />
                    </button>
                  </div>
                </div>
              </div>
              {planner ? <PlannerTabs /> : <Activity bdm={code} />}
              {stats && (
                <div className="context">
                  Historical insights · {label(stats.reference_date, true)} ·
                  Billing period provisional · Currency unconfirmed
                </div>
              )}
              {message && (
                <div role="status" className="notice">
                  {message}
                </div>
              )}
              {dirty && (
                <div className="notice row spread">
                  Unsaved changes
                  <button
                    className="link"
                    onClick={() => {
                      if (discard()) {
                        set(undefined);
                        persist(undefined);
                        saved.retry();
                        notify("");
                        fail("");
                      }
                    }}
                  >
                    Discard & reload
                  </button>
                </div>
              )}
              {!plan && (
                <Feedback
                  loading="Loading weekly plan…"
                  error={saved.error && "Weekly plan unavailable."}
                  retry={saved.retry}
                />
              )}
              {!stats || !directory.data ? (
                <Feedback
                  error={summary.error || directory.error}
                  retry={retry}
                />
              ) : (
                <>
                  {!manual && !planner && (
                    <section className="metrics">
                      <button onClick={() => nav("/outlets")}>
                        <Store />
                        <span>
                          Candidate outlets<strong>{stats.total}</strong>
                        </span>
                      </button>
                      <button onClick={() => next("recovery")}>
                        <TrendingDown />
                        <span>
                          High recovery
                          <strong>{stats.categories.recovery.High}</strong>
                        </span>
                      </button>
                      <button onClick={() => next("coverage")}>
                        <Compass />
                        <span>
                          High coverage
                          <strong>{stats.categories.coverage.High}</strong>
                        </span>
                      </button>
                      <button onClick={() => nav("/beat")}>
                        <CalendarDays />
                        <span>
                          {dirty ? "Draft visits" : "Scheduled Visits"}
                          <strong>
                            {plan ? stops.length + " / " + plan.capacity : "—"}
                          </strong>
                        </span>
                      </button>
                    </section>
                  )}
                  <div className="columns">
                    <div id="suggestions">
                      {planner ? (
                        plan && (
                          <Planner
                            plan={plan}
                            edit={edit}
                            dirty={dirty}
                            rows={rows}
                            browse={() => nav("/outlets")}
                            review={() => confirmPlan(true)}
                          />
                        )
                      ) : (
                        <Recommendations
                          key={current.to}
                          path={path}
                          rows={rows}
                          codes={plan?.items.map((s) => s.outlet_code) || []}
                          manual={manual}
                          add={open}
                          category={category}
                          change={change}
                        />
                      )}
                    </div>
                    <div className="rail">
                      {plan && !planner && (
                        <section className="panel preview">
                          <div className="row spread">
                            <h2>Weekly Visit Plan</h2>
                            <span className="pill">
                              {dirty
                                ? "Draft"
                                : plan.revision
                                  ? "Saved"
                                  : "Not saved"}
                            </span>
                          </div>
                          <Capacity plan={plan} />
                          {Array.from({ length: 7 }, (_, i) =>
                            datePlus(week, i),
                          ).map((day) => {
                            const visits = stops.filter((s) => s.day === day);
                            return (
                              <div className="strip" key={day}>
                                <b>{dayName(day)}</b>
                                <span>{label(day)}</span>
                                <i>
                                  {visits.length
                                    ? visits.length +
                                      (visits.length === 1
                                        ? " visit"
                                        : " visits")
                                    : "—"}
                                </i>
                              </div>
                            );
                          })}
                          <button
                            className="primary full"
                            onClick={() => nav("/beat")}
                          >
                            {plan.revision || dirty
                              ? "Open Weekly Visit Plan"
                              : "Create Visit Plan"}
                            <ArrowRight />
                          </button>
                        </section>
                      )}
                      <section className="panel caution">
                        <h3>
                          <TriangleAlert />
                          {stats.ambiguous} ambiguous assignments
                        </h3>
                        <p>
                          Territories are inferred from town and visit history.
                          Confirm responsibility before travelling.
                        </p>
                        <button
                          className="link"
                          onClick={() =>
                            nav(planner ? "/" : manual ? "/" : "/outlets")
                          }
                        >
                          {planner || manual
                            ? "Review recommendations"
                            : "Browse outlets"}
                          <ArrowRight />
                        </button>
                      </section>
                    </div>
                  </div>
                </>
              )}
              {adding && plan && (
                <Add
                  row={adding}
                  week={week}
                  manual={manual}
                  close={() => add(undefined)}
                  save={(s) => {
                    edit({ ...plan, items: [...plan.items, s] });
                    add(undefined);
                    notify(s.outlet_code + " added to draft");
                  }}
                />
              )}
              {review && plan && (
                <Review
                  code={code}
                  plan={plan}
                  rows={rows}
                  close={() => confirmPlan(false)}
                  busy={busy}
                  error={error}
                  save={save}
                />
              )}
            </>
          )}
        </WeekContext.Provider>
      </main>
    </div>
  );
}
