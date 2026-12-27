import { type Plan, type Stop, label, datePlus } from "./api";
export const pending = (s: Stop) => s.status !== "cancelled" && !s.completion;
export const period = (w: string) =>
  label(w) + " – " + label(datePlus(w, 6), true);
export const timing = (day: string, today: string) =>
  day === today ? "Today" : day < today ? "Late" : "Early";
export const scheduled = (plans: Plan[]) =>
  plans
    .flatMap((plan) => plan.items.map((stop) => ({ ...stop, week: plan.week })))
    .sort((a, b) => a.day.localeCompare(b.day));
export function totals(items: Stop[]) {
  const active = items.filter((s) => s.status !== "cancelled");
  const complete = active.filter((s) => s.completion).length;
  return {
    active: active.length,
    complete,
    pending: active.length - complete,
    cancelled: items.length - active.length,
    rescheduled: active.filter((s) => s.status === "rescheduled").length,
    demos: active.filter((s) => s.completion === "demo").length,
  };
}
