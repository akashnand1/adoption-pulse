"""Generate a 12-week event log for 8 features with different fates,
then run metrics -> lifecycle -> digest. Writes events.csv and digest.md."""
import csv
import random

from metrics import load_events, weekly_series
from digest import build_digest

WEEKS = 12
SEED = 11

# (feature, base_users, weekly_growth, habit_strength 0-1)
FEATURES = [
    ("live_tracking",   30, 1.20, 0.75),   # the hit
    ("instant_quote",   40, 1.08, 0.65),   # steady grower
    ("bulk_upload",     40, 1.00, 0.60),   # plateaued but sticky
    ("rate_calculator", 35, 0.97, 0.20),   # flat and no habit: stalled
    ("smart_dispatch",  50, 0.90, 0.30),   # shrinking
    ("export_v1",        6, 0.75, 0.05),   # abandoned
    ("driver_wallet",   12, 1.30, 0.70),   # small but compounding
    ("night_mode",      15, 1.00, 0.45),   # niche, sticky
]


def generate(path="events.csv"):
    rng = random.Random(SEED)
    rows = []
    for feature, base, growth, habit in FEATURES:
        pool = [f"u{feature[:3]}{i}" for i in range(400)]
        actives = set(rng.sample(pool, base))
        for week in range(WEEKS):
            for user in actives:
                day = week * 7 + rng.randrange(7)
                rows.append((user, feature, day))
            stay = {u for u in actives if rng.random() < habit}
            target = max(1, round(len(actives) * growth))
            fresh_needed = max(0, target - len(stay))
            fresh = set(rng.sample([u for u in pool if u not in stay], min(fresh_needed, 300)))
            actives = stay | fresh
    rng.shuffle(rows)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["user_id", "feature", "day"])
        w.writerows(rows)
    return path


def main():
    path = generate()
    series = weekly_series(load_events(path), WEEKS)
    digest = build_digest(series, week=WEEKS)
    with open("digest.md", "w") as f:
        f.write(digest + "\n")
    print(digest)


if __name__ == "__main__":
    main()
