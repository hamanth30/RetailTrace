import { useEffect, useState } from "react";
import type { Manager, Outlet } from "./directory";

export type BDM = Manager & { name: string };
export type Period = { value: string; units: number; month: string };
export type Rec = Outlet & {
  score: string | null;
  category: "recovery" | "coverage";
  priority: string;
  rank: number | null;
  reasons: string[];
  focus: string;
  reference_date: string;
  policy_version: string;
  factors: { name: string; points: string }[];
  missing_evidence: string[];
  billing: {
    current: Period | null;
    previous: Period | null;
    percent: string | null;
  };
  visits: { days: number | null; last: string | null };
};
export type Summary = {
  total: number;
  ambiguous: number;
  reference_date: string;
  categories: Record<Rec["category"], { High: number }>;
};
export type Stop = {
  completion?: "demo" | "field" | null;
  history?: { reason?: string; action: string; from: string; to: string }[];
  outlet_code: string;
  day: string;
  source: string;
  note: string;
  status?: string;
  reason?: string;
  cancel?: boolean;
  original?: string;
};
export type Plan = {
  updated_at?: string;
  week: string;
  revision: number;
  capacity: number;
  items: Stop[];
};
export type Config = { week_start: number; today: string; capacity: number };
export const base = import.meta.env.VITE_API_BASE || "/api/v1";
export async function secureFetch(url: string, init: RequestInit) {
  const headers = new Headers(init.headers);
  if (init.method && init.method !== "GET") headers.set("X-RetailTrace", "1");
  const res = await fetch(url, {
    ...init,
    headers,
    credentials: "same-origin",
  });
  if (res.status === 401) window.dispatchEvent(new Event("expired"));
  return res;
}
export async function request<T>(
  path: string,
  signal: AbortSignal,
  body?: unknown,
): Promise<T> {
  const res = await secureFetch(base + path, {
    signal,
    ...(body
      ? {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {}),
  });
  if (res.status === 404) throw Error("Record unavailable");
  if (!res.ok)
    throw Error(
      res.status === 409
        ? "Conflict. Reload the saved plan before editing."
        : res.status === 422
          ? (await res.json()).detail
          : "Service unavailable. Check the API and database.",
    );
  return res.json();
}
async function readPages<T>(path: string, signal: AbortSignal): Promise<T[]> {
  const all: T[] = [];
  for (;;) {
    const rows = await request<T[]>(
      path + "?limit=100&offset=" + all.length,
      signal,
    );
    all.push(...rows);
    if (rows.length < 100) return all;
  }
}
export function usePages<T>(path: string) {
  return useData<T[]>(path, 0, true);
}
export function useData<T>(path: string, version = 0, paged = false) {
  const [retry, setRetry] = useState(0);
  const key = JSON.stringify([path, version, retry, paged]);
  const [state, set] = useState<{ key: string; error?: string; data?: T }>();
  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    let alive = true;
    const timer = setTimeout(() => controller.abort(), 20000);
    (paged
      ? (readPages(path, controller.signal) as Promise<T>)
      : request<T>(path, controller.signal)
    )
      .then((data) => {
        if (alive) set({ key, data });
      })
      .catch((e) => {
        if (alive)
          set({
            key,
            error:
              e instanceof Error && e.message === "Record unavailable"
                ? e.message
                : "Data unavailable. Check your connection.",
          });
      })
      .finally(() => clearTimeout(timer));
    return () => {
      alive = false;
      clearTimeout(timer);
      controller.abort();
    };
  }, [key, path, paged]);
  return {
    ...(state?.key === key ? state : {}),
    retry: () => setRetry((n) => n + 1),
  };
}
export function datePlus(day: string, offset: number) {
  const d = new Date(day + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + offset);
  return d.toISOString().slice(0, 10);
}
export function startOf(day: string, first: number) {
  return datePlus(
    day,
    -((new Date(day + "T00:00:00Z").getUTCDay() + 6 - first + 7) % 7),
  );
}
export function label(day: string, year = false) {
  return new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: year ? "numeric" : undefined,
    timeZone: "UTC",
  });
}
export function dayName(day: string) {
  return new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", {
    weekday: "short",
    timeZone: "UTC",
  });
}
export const active = (s: Stop) => !s.cancel && s.status !== "cancelled";
export function draft(plan: Plan): Plan {
  return {
    ...plan,
    items: plan.items.map((s) => ({
      ...s,
      original: s.day,
      cancel: s.status === "cancelled",
    })),
  };
}
export function payload(plan: Plan, ack: boolean, overflow: boolean) {
  return {
    confirm: true,
    revision: plan.revision,
    capacity: plan.capacity,
    acknowledge_ambiguous: ack,
    allow_overflow: overflow,
    items: plan.items.map(
      ({ day, source, outlet_code, note, cancel, reason }) => ({
        day,
        source,
        outlet_code,
        note,
        cancel,
        reason,
      }),
    ),
  };
}
