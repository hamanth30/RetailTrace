export type Manager = { bdm_code: string; territory: string };
export type Outlet = {
  outlet_code: string;
  outlet_name: string | null;
  reporting_town: string;
  type: string;
  assignment: "Inferred" | "Ambiguous" | "Unassigned";
};
