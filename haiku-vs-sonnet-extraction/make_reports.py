"""Make synthetic messy daily ship reports with correct answers.
All data is made up. Run: python make_reports.py 500 > reports.jsonl"""
import json, random, sys
from datetime import date, timedelta

FIELDS = ["report_date", "hours_run", "distance_nm", "avg_speed_kn",
          "fuel_used_t", "fuel_remaining_t", "engine_load_pct", "delay_hours"]

def one(rng, i):
    d = date(2026, 1, 1) + timedelta(days=rng.randint(0, 330))
    hours = rng.choice([24.0, 24.0, 24.0, 23.0, 25.0, round(rng.uniform(6, 22), 1)])
    speed = round(rng.uniform(9, 15), 1)
    dist = round(hours * speed)
    used = round(hours * rng.uniform(0.9, 1.6), 1)
    rob = round(rng.uniform(150, 900), 1)
    load = rng.randint(55, 88)
    delay = rng.choice([0, 0, 0, 0, 1.5, 3, 6])
    traps = []
    # date formats
    fmt = rng.choice(["iso", "dmy", "text"])
    ds = {"iso": d.isoformat(), "dmy": d.strftime("%d/%m/%Y"),
          "text": d.strftime("%d %b %y").upper()}[fmt]
    if fmt == "dmy": traps.append("date_dmy")
    # fuel in kg sometimes
    if rng.random() < 0.2:
        used_s = f"{round(used*1000)} kg"; traps.append("unit_kg")
    else:
        used_s = f"{used} MT"
    # remaining fuel split over two grades sometimes
    if rng.random() < 0.2:
        a = round(rob * 0.7, 1); b = round(rob - a, 1)
        rob_s = f"ROB VLSFO {a} / MGO {b}"; traps.append("sum_two_grades")
    else:
        rob_s = f"ROB {rob}"
    # missing load
    if rng.random() < 0.15:
        load_s, load = "ME load: n/a", None; traps.append("missing")
    else:
        load_s = f"ME load {load}%"
    # distractor number: distance to go
    dtg = rng.randint(200, 3000)
    delay_s = ("no delays" if delay == 0 else
               f"stopped {delay} hrs for pilot/berth waiting")
    if delay and rng.random() < 0.4:
        delay_s = f"drifted {int(delay*60)} min awaiting orders"; traps.append("minutes")
    lines = [f"NOON RPT {ds}", f"STEAMING HRS {hours}  DIST {dist} NM  AVG SPD {speed} KTS",
             f"DTG {dtg} NM", f"FO CONS {used_s}  {rob_s}", load_s, f"RMKS: {delay_s}"]
    mid = lines[1:5]; rng.shuffle(mid); lines[1:5] = mid
    gold = dict(zip(FIELDS, [d.isoformat(), hours, dist, speed, used, rob, load, float(delay)]))
    return {"id": i, "text": "\n".join(lines), "gold": gold, "traps": traps}

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    rng = random.Random(42)
    for i in range(n):
        print(json.dumps(one(rng, i)))
