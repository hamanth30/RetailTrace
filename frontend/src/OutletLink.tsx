import { createContext, useContext, type ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";
export const WeekContext = createContext("");
export function OutletLink({
  code,
  children,
}: {
  code: string;
  children: ReactNode;
}) {
  const week = useContext(WeekContext),
    { pathname } = useLocation();
  return (
    <Link
      style={{
        color: "#0f766e",
        textDecoration: "underline",
        textUnderlineOffset: "3px",
      }}
      to={"/outlets/" + code + "?week=" + week}
      state={{
        from:
          pathname === "/field-visits"
            ? "Field Visits"
            : pathname === "/beat"
              ? "Outlet Visit Planner"
              : pathname === "/outlets"
                ? "Outlets"
                : "Dashboard",
      }}
      aria-label={"Open outlet " + code}
    >
      {children}
    </Link>
  );
}
