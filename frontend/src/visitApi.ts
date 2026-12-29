import { base, secureFetch } from "./api";
export type Task = { description: string; due: string };
export type Follow = Task & {
  id: string;
  session_id: string;
  status: string;
  demo: boolean;
  outlet_code: string;
};
export type Draft = {
  answers: Record<string, { outcome: string; notes: string }>;
  reason: string;
  tasks: Task[];
};
export type Entry = {
  id: string;
  bdm_code: string;
  outlet_code: string;
  demo: boolean;
  status: string;
  week: string | null;
  started_at: string;
  ended_at?: string;
  classification: string;
};
export type Visit = Entry & {
  revision: number;
  seconds?: number;
  demo_code?: string;
  checklist: {
    version: string;
    outlet_type: string;
    questions: { id: string; text: string; purpose: string }[];
  };
  draft: Draft;
  location?: {
    result: string;
    distance?: number;
    accuracy?: number;
    overlap: boolean;
    captured_at?: string;
    received_at: string;
    radius: number;
    limit: number;
  };
  identity?: { result: string; received_at: string };
  landmark_text: string | null;
  location_description: string | null;
  landmark_recorded_at: string | null;
  followups?: Follow[];
};
export const ist = (s: string) =>
  new Date(s).toLocaleString("en-GB", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "medium",
  }) + " IST";
export async function write<T>(
  path: string,
  method: string,
  data: unknown,
): Promise<T> {
  const res = await secureFetch(base + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
    signal: AbortSignal.timeout(25000),
  });
  if (!res.ok)
    throw Error(
      [409, 422, 404].includes(res.status)
        ? (await res.json()).detail
        : "Save unconfirmed. Reload to check before retrying.",
    );
  return res.json();
}
export async function capture(): Promise<object> {
  if (!window.isSecureContext) return { outcome: "insecure" };
  if (!navigator.geolocation) return { outcome: "unsupported" };
  return new Promise((resolve) =>
    navigator.geolocation.getCurrentPosition(
      ({ coords, timestamp }) =>
        resolve({
          outcome: "device",
          latitude: coords.latitude,
          longitude: coords.longitude,
          accuracy: coords.accuracy,
          captured_at: new Date(timestamp).toISOString(),
        }),
      (e) =>
        resolve({
          outcome:
            e.code === 1 ? "denied" : e.code === 3 ? "timeout" : "unavailable",
        }),
      { maximumAge: 0, timeout: 12000, enableHighAccuracy: true },
    ),
  );
}
