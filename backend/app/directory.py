from sqlalchemy import case, exists, func, select

from .schema_v1 import bdms, outlets, visits

b, o, v = bdms.c, outlets.c, visits.c
staff = select(b.bdm_code, b.territory, b.name).order_by(b.bdm_code)
territories = (
    select(
        b.territory, func.min(b.bdm_code).label("candidate"), func.count().label("n")
    )
    .group_by(b.territory)
    .subquery()
)
t = territories.c


def directory_query(as_of=None):
    other = exists().where(v.outlet_code == o.outlet_code, v.bdm_code != t.candidate)
    if as_of is not None:
        other = other.where(v.visit_date <= as_of)
    return (
        select(
            o.outlet_code,
            o.outlet_name,
            o.type,
            o.reporting_town,
            case((t.n == 1, t.candidate)).label("candidate"),
            case(
                (t.n.is_(None), "Unassigned"),
                (t.n > 1, "Ambiguous"),
                (other, "Ambiguous"),
                else_="Inferred",
            ).label("assignment"),
        )
        .select_from(outlets.outerjoin(territories, o.reporting_town == t.territory))
        .order_by(o.outlet_code)
    )


directory = directory_query()
