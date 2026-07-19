"""Lifecycle classification. Thresholds are constants you can argue with."""
from metrics import trend_slope

MIN_ACTIVE = 5            # below this, a feature has no pulse
HABIT_SHARE = 0.35        # returning users / active users that counts as a habit
GROWTH_SLOPE = 0.5        # active users gained per week over the trend window
FLAT_BAND = 0.5           # |slope| below this = flat

STATES = ("GROWING", "PLATEAUED", "STALLED", "ABANDONED")


def classify(rows: list) -> dict:
    """One feature's weekly rows -> state + evidence."""
    latest = rows[-1]
    slope = trend_slope(rows)
    habit = latest["returning_share"] >= HABIT_SHARE

    if latest["active"] < MIN_ACTIVE:
        state = "ABANDONED"
    elif slope >= GROWTH_SLOPE:
        state = "GROWING"
    elif abs(slope) < FLAT_BAND and habit:
        state = "PLATEAUED"
    else:
        state = "STALLED"   # flat without habit, or shrinking

    return {
        "state": state,
        "active": latest["active"],
        "returning_share": latest["returning_share"],
        "slope": slope,
        "evidence": f"active={latest['active']}, slope={slope}/wk, "
                    f"returning={latest['returning_share']:.0%}",
    }


ACTIONS = {
    "GROWING": "protect it: no breaking changes, watch capacity",
    "PLATEAUED": "decide: good ceiling, or invest in onboarding",
    "STALLED": "investigate before it becomes furniture",
    "ABANDONED": "remove it or schedule a rebuild decision; unused features are surface area",
}
