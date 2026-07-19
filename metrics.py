"""Event log -> per-feature weekly series.

Event log format (CSV): user_id,feature,day  (day = integer day index)
One row per user-feature-day. That is all you need for honest adoption
numbers; anything richer is a bonus, not a requirement.
"""
import csv
from collections import defaultdict


def load_events(path: str) -> list:
    with open(path, newline="") as f:
        return [(r["user_id"], r["feature"], int(r["day"])) for r in csv.DictReader(f)]


def weekly_series(events: list, weeks: int) -> dict:
    """Per feature, per week: active, new and returning user counts."""
    by_feature = defaultdict(lambda: defaultdict(set))  # feature -> week -> users
    for user, feature, day in events:
        by_feature[feature][day // 7].add(user)

    series = {}
    for feature, wk in by_feature.items():
        seen = set()
        rows = []
        prev_week_users = set()
        for w in range(weeks):
            users = wk.get(w, set())
            new = users - seen
            returning = users & prev_week_users
            rows.append({
                "week": w,
                "active": len(users),
                "new": len(new),
                "returning": len(returning),
                "returning_share": round(len(returning) / len(users), 2) if users else 0.0,
            })
            seen |= users
            prev_week_users = users
        series[feature] = rows
    return series


def trend_slope(rows: list, window: int = 4) -> float:
    """Least-squares slope of active users over the last `window` weeks."""
    tail = rows[-window:]
    n = len(tail)
    if n < 2:
        return 0.0
    xs = list(range(n))
    ys = [r["active"] for r in tail]
    mx, my = sum(xs) / n, sum(ys) / n
    denom = sum((x - mx) ** 2 for x in xs)
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom, 3) if denom else 0.0
