from hmac import compare_digest
from math import asin, cos, radians, sin, sqrt
from uuid import NAMESPACE_URL, uuid5


def distance(a, b):
    x, y = map(radians, a)
    u, v = map(radians, b)
    return 12742000 * asin(
        sqrt(min(1, sin((x - u) / 2) ** 2 + cos(x) * cos(u) * sin((y - v) / 2) ** 2))
    )


def demo_code(outlet):
    # Public, reproducible training labels only.
    return "DEMO-" + uuid5(NAMESPACE_URL, "retailtrace/demo/" + outlet).hex[:12].upper()


def identify(outlet, code, demo, configured):
    if demo:
        return (
            "simulated match"
            if compare_digest(code.upper(), demo_code(outlet))
            else "simulated mismatch"
        )
    if not configured:
        return "unprovisioned"
    valid = configured.get(outlet)
    if not valid:
        return "unprovisioned"
    return "match" if compare_digest(code, valid.get_secret_value()) else "mismatch"


def locate(loc, demo, pins, key, radius, limit):
    if demo != (loc.outcome == "simulated"):
        raise ValueError("Use the selected visit mode.")
    pin = pins.get(key)
    overlap = bool(
        pin
        and any(k != key and distance(pin, p) <= 2 * radius for k, p in pins.items())
    )
    result = {
        **loc.model_dump(mode="json"),
        "overlap": overlap,
        "radius": radius,
        "limit": limit,
        "result": loc.outcome,
    }
    if loc.outcome != "device":
        return result
    if pin is None:
        return dict(result, result="missing registered coordinates")
    point = loc.latitude, loc.longitude
    d = distance(point, pin)
    a = loc.accuracy
    nearby = any(k != key and distance(point, p) <= radius + a for k, p in pins.items())
    state = (
        "uncertain"
        if a > limit
        else "within"
        if d + a <= radius
        else "outside"
        if d - a > radius
        else "uncertain"
    )
    return dict(result, distance=round(d, 2), result=state, overlap=overlap or nearby)


def classify(demo, location, identity):
    gps = (location or {}).get("result")
    token = (identity or {}).get("result")
    if demo:
        return (
            "Demonstration conflict"
            if token == "simulated mismatch"
            else "Demonstration signals"
            if gps == "simulated" and token == "simulated match"
            else "Demonstration incomplete"
        )
    if token == "mismatch" or gps == "outside":
        return "Conflicting evidence"
    if gps == "within" and token == "match":
        return "Multiple signals"
    return "Incomplete evidence"
