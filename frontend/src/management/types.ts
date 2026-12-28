import type { BDM, Plan } from "../api";
import type { Follow, Visit } from "../visitApi";
export type Counts = Record<string, number>;
export type Bill = {
  month: string;
  value: string | null;
  units: number | null;
  positive: number;
  zero: number;
  recorded: number;
  missing: number;
};
export type Priority = {
  category: string;
  band: string;
  count: number;
  scheduled: number;
  completed: number;
  unaddressed: number;
};
export type Candidate = {
  outlet_code: string;
  priority: string;
  category: string;
  candidate: string;
  rank: number | null;
  assignment: string;
  scheduled: boolean;
  completed: boolean;
  reason: string;
};
export type Session = Visit & { review: boolean; outlet_name: string };
export type Action = Follow & { bdm_code: string; overdue: boolean };
export type Week = { plan: Plan & { bdm_code: string }; metrics: Counts };
export type Report = {
  today: string;
  reference: string;
  types: string[];
  weeks: string[];
  history: Counts;
  activity: Counts;
  months: Bill[];
  breakdown: (Bill & { group: string; name: string; outlets: number })[];
  managers: (BDM & {
    candidates: number;
    ambiguous: number;
    historical: number;
    unique: number;
    high: number;
    covered: number;
    activity: Counts;
  })[];
  priorities: Priority[];
  outcomes: { topic: string; outcome: string; count: number }[];
  records: unknown[];
  total: number;
};
export type Props = {
  data: Report;
  q: Record<string, string>;
  change: (values: Record<string, string>) => void;
};
export const topics: Record<string, string> = {
  performance: "Billing discussion",
  blockers: "Business blockers",
  support: "Distributor support",
  collections: "Collections",
  order: "Next order",
};
