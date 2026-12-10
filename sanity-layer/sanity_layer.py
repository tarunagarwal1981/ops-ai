"""Sanity layer for LLM-extracted numbers: synthetic demo for the article
"The Number Looks Right: Catching the Extraction Errors That Range Checks Miss".

Each record is one day from a cargo ship's log: hours under way, speed (knots), distance
(nautical miles), main-engine load (% of rated power) and fuel burned (tonnes).
Records are SYNTHETIC (generated here, seed 7). The 'extraction errors' are injected by
this script to mimic mistakes an extractor can make. Nothing here is production data.

Two runs are reported:
  - x1:  generator noise +-3% on distance, +-5% on fuel. The invariants (6% and 12%
         tolerance) fit this data well, so false alarms are zero. Best case.
  - x3:  generator noise tripled (+-9%, +-15%), wider than the tolerances. False alarms
         appear on clean records and the "catch rate" of small errors rises for the wrong
         reason. This is the run that shows why catch rate alone is not enough.

Run: python3 sanity_layer.py   (Python 3, standard library only)
"""
import random

FIELDS = ["hours", "speed", "distance", "load", "fuel"]
FUEL_AT_FULL_LOAD = 30.0   # tonnes per 24 h at 100% load


def make_record(noise=1.0):
    hours = random.choice([24.0, 24.0, 24.0, 23.0, 22.5, 20.0])
    speed = round(random.uniform(9, 15), 1)
    load = round(random.uniform(45, 85), 1)
    d_noise = 0.03 * noise
    f_noise = 0.05 * noise
    distance = round(speed * hours * random.uniform(1 - d_noise, 1 + d_noise), 1)
    # fuel burned is roughly proportional to engine power (load) and to hours run
    fuel = round(FUEL_AT_FULL_LOAD * (load / 100) * hours / 24 * random.uniform(1 - f_noise, 1 + f_noise), 2)
    return dict(hours=hours, speed=speed, distance=distance, load=load, fuel=fuel)


def clean_series(n, noise=1.0):
    return [make_record(noise) for _ in range(n)]


# ---- injected extraction errors ----
def err_unit_swap(r, prev):      r = dict(r); r["fuel"] = round(r["fuel"] * 1000, 2); return r      # t -> kg
def err_decimal_shift(r, prev):  r = dict(r); r["fuel"] = round(r["fuel"] / 10, 2); return r
def err_field_swap(r, prev):     r = dict(r); r["distance"], r["fuel"] = r["fuel"], r["distance"]; return r
def err_transpose(r, prev):
    # swap tens and units (287.4 -> 278.4); if those match, try units/tenths,
    # then hundreds/tens. Every injected transposition changes the value.
    r = dict(r); d = list(f"{r['distance']:.1f}".replace(".", ""))   # e.g. "2874"
    for a, b in ((1, 2), (2, 3), (0, 1)):
        if d[a] != d[b]:
            d[a], d[b] = d[b], d[a]
            break
    else:                       # all digits identical (e.g. 222.2): no transposition possible
        d[2] = str((int(d[2]) + 1) % 10)
    r["distance"] = round(float("".join(d[:-1]) + "." + d[-1]), 1); return r
def err_stale_copy(r, prev):     return dict(prev)                                                    # yesterday's values
def err_small_unit(r, prev):     r = dict(r); r["fuel"] = round(r["fuel"] * 1.016, 2); return r      # tonnes treated as long tons (1 long ton = 1.016 t)

ERRORS = [
    ("unit swap (t -> kg)", err_unit_swap),
    ("decimal shift (/10)", err_decimal_shift),
    ("two fields swapped", err_field_swap),
    ("digit transposition", err_transpose),
    ("stale copy of prior day", err_stale_copy),
    ("1.6% unit drift (tonne vs long ton)", err_small_unit),
]

# ---- the three layers ----
BOUNDS = dict(hours=(0, 24), speed=(0, 25), distance=(0, 650), load=(0, 100), fuel=(0, 120))

def layer1_range(r, hist):
    return any(not (BOUNDS[k][0] <= r[k] <= BOUNDS[k][1]) for k in FIELDS)

def layer2_invariants(r, hist):
    if r["hours"] > 0 and abs(r["distance"] - r["speed"] * r["hours"]) > 0.06 * r["speed"] * r["hours"]:
        return True
    expect = FUEL_AT_FULL_LOAD * (r["load"] / 100) * r["hours"] / 24
    return abs(r["fuel"] - expect) > 0.12 * expect

def layer3_history(r, hist):
    # exact repeat of every field vs the previous record is a copy, not a new day
    return len(hist) > 0 and all(r[k] == hist[-1][k] for k in FIELDS)


LAYERS = [("L1 range", layer1_range), ("L2 +cross-field", layer2_invariants), ("L3 +repeat", layer3_history)]


def flagged(r, hist, upto):
    return any(f(r, hist) for _, f in LAYERS[:upto])


def run(noise=1.0, n=2000, per_error=300, seed=7):
    random.seed(seed)
    clean = clean_series(n, noise)
    print(f"=== generator noise x{noise:g}: distance +-{3*noise:g}%, fuel +-{5*noise:g}% "
          f"(invariant tolerances stay at 6% and 12%) ===")
    for upto, (name, _) in enumerate(LAYERS, 1):
        fp = sum(flagged(clean[i], clean[:i], upto) for i in range(1, n))
        print(f"false alarms on {n-1} clean records, layers up to {name}: {fp} ({100*fp/(n-1):.1f}%)")
    print()
    print(f"{'injected error (' + str(per_error) + ' each)':<36}{'L1 range':>10}{'+L2':>8}{'+L3':>8}")
    totals = [0, 0, 0]
    for label, fn in ERRORS:
        idx = random.sample(range(1, n), per_error)
        row = []
        for k, upto in enumerate((1, 2, 3)):
            hit = 0
            for i in idx:
                bad = fn(clean[i], clean[i - 1])
                hit += flagged(bad, clean[:i], upto)
            totals[k] += hit
            row.append(100 * hit / len(idx))
        print(f"{label:<36}{row[0]:>9.0f}%{row[1]:>7.0f}%{row[2]:>7.0f}%")
    all_n = per_error * len(ERRORS)
    print(f"{'ALL ' + str(all_n) + ' injected errors':<36}"
          + "".join(f"{100*t/all_n:>9.0f}%" if j == 0 else f"{100*t/all_n:>7.0f}%" for j, t in enumerate(totals)))
    print()


def main():
    run(noise=1.0)
    run(noise=3.0)


if __name__ == "__main__":
    main()
