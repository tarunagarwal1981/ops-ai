"""Tests for sanity_layer.py. Run: python3 -m pytest test_sanity_layer.py -q  (or python3 test_sanity_layer.py)

The headline numbers in the write-up come from run(noise=1.0) and run(noise=3.0) with seed 7.
These tests pin them, so a change to a layer or the generator shows up here before it
shows up as a wrong number in an article.
"""
import io
import random
import sys
from contextlib import redirect_stdout

import sanity_layer as sl

PREV = dict(hours=24.0, speed=12.0, distance=288.0, load=60.0, fuel=9.07)
REC = dict(hours=24.0, speed=12.5, distance=300.0, load=65.0, fuel=11.53)


def flagged_by(fn, r, hist=(PREV,)):
    return fn(r, list(hist))


# ---- each layer on its own ----

def test_clean_record_passes_every_layer():
    for _, fn in sl.LAYERS:
        assert not flagged_by(fn, REC)


def test_range_catches_unit_swap_and_field_swap_only():
    assert flagged_by(sl.layer1_range, sl.err_unit_swap(REC, PREV))
    assert flagged_by(sl.layer1_range, sl.err_field_swap(REC, PREV))
    assert not flagged_by(sl.layer1_range, sl.err_decimal_shift(REC, PREV))
    assert not flagged_by(sl.layer1_range, sl.err_stale_copy(REC, PREV))
    assert not flagged_by(sl.layer1_range, sl.err_small_unit(REC, PREV))


def test_invariants_catch_decimal_shift_but_not_stale_copy():
    assert flagged_by(sl.layer2_invariants, sl.err_decimal_shift(REC, PREV))
    assert not flagged_by(sl.layer2_invariants, sl.err_stale_copy(REC, PREV))


def test_repeat_check_catches_stale_copy_only_with_history():
    stale = sl.err_stale_copy(REC, PREV)
    assert flagged_by(sl.layer3_history, stale)
    assert not flagged_by(sl.layer3_history, stale, hist=())


def test_small_drift_passes_everything():
    bad = sl.err_small_unit(REC, PREV)
    assert not any(flagged_by(fn, bad) for _, fn in sl.LAYERS)


# ---- the published numbers ----

def _run_output(noise):
    buf = io.StringIO()
    with redirect_stdout(buf):
        sl.run(noise=noise)
    return buf.getvalue()


def test_clean_run_reproduces_headline_numbers():
    out = _run_output(1.0)
    assert "layers up to L3 +repeat: 0 (0.0%)" in out
    assert "ALL 1800 injected errors                   33%     61%     78%" in out


def test_noisy_run_reproduces_false_alarm_trap():
    out = _run_output(3.0)
    assert "layers up to L2 +cross-field: 942 (47.1%)" in out
    assert "ALL 1800 injected errors                   33%     78%     86%" in out


def test_generator_noise_scales():
    random.seed(1)
    tight = [sl.make_record(1.0) for _ in range(500)]
    random.seed(1)
    loose = [sl.make_record(3.0) for _ in range(500)]
    dev = lambda rs: max(abs(r["distance"] / (r["speed"] * r["hours"]) - 1) for r in rs)
    assert dev(tight) <= 0.031
    assert dev(loose) > 0.06


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   ", name)
            except AssertionError as e:
                fails += 1
                print("FAIL ", name, e)
    sys.exit(1 if fails else 0)
