"""Cheap model first; send to the bigger model only when a sanity check fails."""
def looks_wrong(x):
    try:
        if not 0 < x["hours_run"] <= 25: return True
        if abs(x["distance_nm"] - x["hours_run"] * x["avg_speed_kn"]) > 0.1 * x["distance_nm"]: return True
        if not 0 < x["fuel_used_t"] < 100: return True        # catches kg left unconverted
        if x["delay_hours"] is not None and x["delay_hours"] > 24: return True  # minutes left as hours
        return False
    except (KeyError, TypeError):
        return True

def extract(text, small, big):
    out = small(text)
    return (big(text), "big") if looks_wrong(out) else (out, "small")
