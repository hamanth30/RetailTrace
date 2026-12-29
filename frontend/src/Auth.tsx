import { useEffect, useState, useRef, type ReactNode } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Route, LogOut } from "lucide-react";
import { base } from "./api";
import "./auth.css";
export type Account = {
  user_id: string;
  username: string;
  display_name: string;
  role: "manager" | "bdm";
  bdm_code: string;
  territory: string;
};
async function auth(action: string, data?: object) {
  return fetch(base + "/auth/" + action, {
    method: data ? "POST" : "GET",
    headers: data
      ? { "Content-Type": "application/json", "X-RetailTrace": "1" }
      : {},
    body: data ? JSON.stringify(data) : undefined,
    cache: "no-store",
    signal: AbortSignal.timeout(20000),
  });
}
export function Gate({
  children,
}: {
  children: (account: Account, logout: ReactNode) => ReactNode;
}) {
  const [user, set] = useState<Account | null>(),
    [message, say] = useState(""),
    [busy, wait] = useState(false),
    [visible, toggle] = useState(false);
  const [manager, showManager] = useState(false);
  const [attempt, retry] = useState(0);
  const [profiles, list] =
    useState<{ bdm_code: string; name: string; territory: string }[]>();
  useEffect(() => {
    if (user !== null) return;
    let live = true;
    list(undefined);
    auth("profiles")
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((rows) => {
        if (live) {
          list(rows);
          if (!rows.length)
            say(
              "BDM access is off or no profiles are available. Check the local demo setting and restart the API.",
            );
        }
      })
      .catch(() => {
        if (live) {
          list([]);
          say(
            "Profiles unavailable. Check the backend connection and try again.",
          );
        }
      });
    return () => {
      live = false;
    };
  }, [user, attempt]);
  const loc = useLocation(),
    nav = useNavigate();
  const channelRef = useRef<BroadcastChannel | null>(null);
  useEffect(() => {
    let alive = true;
    function clear() {
      set(null);
      showManager(false);
      toggle(false);
      say("Session ended. Sign in again.");
    }
    const channel = new BroadcastChannel("rt-auth");
    channelRef.current = channel;
    channel.onmessage = clear;
    async function restore() {
      try {
        const r = await auth("me");
        if (!alive) return;
        if (r.status === 401) {
          if (user) clear();
          else set(null);
          return;
        }
        if (!r.ok) throw Error();
        const next = await r.json();
        if (alive) set(next);
      } catch {
        if (alive) {
          say("Unable to check your session. Reload to retry.");
          set(null);
        }
      }
    }
    if (user === undefined) void restore();
    const timer = user ? setInterval(restore, 60000) : undefined;
    window.addEventListener("expired", clear);
    return () => {
      alive = false;
      clearInterval(timer);
      channel.close();
      window.removeEventListener("expired", clear);
    };
  }, [user]);
  async function submit(data?: FormData) {
    wait(true);
    say("");
    try {
      const r = await auth(
        data ? (manager ? "login" : "demo") : "logout",
        data ? Object.fromEntries(data) : {},
      );
      if (!r.ok && !(r.status === 401 && !data)) {
        say(
          r.status === 429
            ? "Too many attempts. Wait one minute."
            : r.status === 401 || r.status === 422
              ? "Invalid username or password."
              : "Service unavailable. Please retry.",
        );
        return;
      }
      const next = data ? await r.json() : null;
      channelRef.current?.postMessage("changed");
      toggle(false);
      list(undefined);
      showManager(false);
      set(next);
      nav(!next ? "/login" : next.role === "manager" ? "/management" : "/", {
        replace: true,
      });
    } catch {
      say("Request could not be confirmed. Please retry.");
    } finally {
      wait(false);
    }
  }
  if (user === undefined)
    return <main className="welcome">Checking session...</main>;
  if (!user)
    return loc.pathname !== "/login" ? (
      <Navigate replace to="/login" />
    ) : (
      <main className="welcome portal">
        <form
          className="panel stack"
          onSubmit={(e) => {
            e.preventDefault();
            if (!busy && (manager || profiles?.length))
              void submit(new FormData(e.currentTarget));
          }}
        >
          <div className="brand">
            <Route />
            RetailTrace
          </div>
          <small>Every outlet. Every visit. Every insight.</small>
          {!manager ? (
            <>
              <span className="pill">Assessment demo access</span>
              <h1>Welcome to RetailTrace</h1>
              <p className="intro">
                Use billing trends and visit history to choose which outlets to
                visit, plan your week and track follow-ups from each
                conversation.
              </p>
              <label>
                Choose your BDM profile
                <select
                  disabled={!profiles?.length || busy}
                  name="bdm_code"
                  required
                  defaultValue=""
                >
                  <option value="" disabled>
                    {profiles === undefined
                      ? "Loading profiles..."
                      : profiles.length
                        ? "Select a profile"
                        : "No profiles available"}
                  </option>
                  {profiles?.map((b) => (
                    <option key={b.bdm_code} value={b.bdm_code}>
                      {b.name} / {b.bdm_code} / {b.territory}
                    </option>
                  ))}
                </select>
              </label>
              <small>
                For local assessment only. Selecting a profile does not verify
                identity.
              </small>
              {message && <p role="alert">{message}</p>}
              {profiles?.length === 0 && (
                <button
                  type="button"
                  onClick={() => {
                    say("");
                    retry((n) => n + 1);
                  }}
                >
                  Retry profiles
                </button>
              )}
              <button className="primary" disabled={busy || !profiles?.length}>
                {busy ? "Opening..." : "Continue to Dashboard"}
              </button>
              <small className="manager-link">
                Want to log in as a manager?{" "}
                <button
                  className="link"
                  disabled={busy}
                  type="button"
                  onClick={() => {
                    say("");
                    showManager(true);
                  }}
                >
                  Manager Login
                </button>
              </small>
            </>
          ) : (
            <>
              <h1>Manager Login</h1>
              <label>
                Username
                <input
                  required
                  name="username"
                  autoComplete="username"
                  maxLength={64}
                />
              </label>
              <label htmlFor="pass">Password</label>
              <div className="row">
                <input
                  required
                  id="pass"
                  name="password"
                  autoComplete="current-password"
                  maxLength={128}
                  type={visible ? "text" : "password"}
                />
                <button
                  type="button"
                  aria-label={visible ? "Hide password" : "Show password"}
                  onClick={() => toggle(!visible)}
                >
                  {visible ? <EyeOff /> : <Eye />}
                </button>
              </div>
              {message && <p role="alert">{message}</p>}
              <button className="primary" disabled={busy}>
                {busy ? "Signing in..." : "Sign In"}
              </button>
              {
                <button
                  type="button"
                  className="link"
                  disabled={busy}
                  onClick={() => {
                    say("");
                    toggle(false);
                    showManager(false);
                  }}
                >
                  Back to BDM Login
                </button>
              }
            </>
          )}
        </form>
      </main>
    );
  if (user.role === "manager" && loc.pathname !== "/management")
    return <Navigate replace to="/management" />;
  if (user.role === "bdm" && ["/management", "/login"].includes(loc.pathname))
    return <Navigate replace to="/" />;
  return (
    <div key={user.user_id}>
      {children(
        user,
        <>
          <button
            disabled={busy}
            onClick={() => {
              if (confirm("Log out and discard unsaved changes?"))
                void submit();
            }}
          >
            <LogOut />
            {user.role === "bdm" ? "Exit Demo" : "Logout"}
          </button>
          {message && <span role="alert">{message}</span>}
        </>,
      )}
    </div>
  );
}
