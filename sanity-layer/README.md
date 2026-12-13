# sanity-layer

**Which wrong numbers can your checks actually see?** An LLM extractor returns valid JSON. Every field is the right type and inside a sensible range. One of the numbers is wrong. This folder measures which cheap checks catch which kinds of wrong number, and what each check costs in false alarms.

Write-up: [The Number Looks Right: Catching the Extraction Errors That Range Checks Miss](https://levelup.gitconnected.com/the-number-looks-right-catching-the-extraction-errors-that-range-checks-miss-60ade63edc9f) (Level Up Coding).

```bash
cd sanity-layer
python3 sanity_layer.py        # both runs, about a second, standard library only
python3 test_sanity_layer.py   # 10 checks, including the published numbers
```

## What it does

1. Generates 2,000 synthetic daily records from a cargo ship's log (`hours` under way, `speed` in knots, `distance` in nautical miles, engine `load` %, `fuel` in tonnes) whose fields are consistent with each other: distance ≈ speed × hours, fuel ≈ 30 t/day × load × hours/24.
2. Injects six kinds of extraction error into 300 records each: unit swap (×1000), decimal shift (÷10), two fields swapped, digit transposition, yesterday's record copied in, and a 1.6% unit drift (tonnes treated as long tons).
3. Runs three checks, cheapest first, and reports the share of each error type caught, cumulatively:
   - **L1 range checks**: each field inside a plausible interval
   - **L2 cross-field invariants**: distance vs speed × hours (6% tolerance), fuel vs load × hours (12% tolerance)
   - **L3 repeat check**: every field identical to the previous record
4. Does it twice: once with generator noise inside the check tolerances, once with the noise tripled.

## The result

![Catch rate vs false alarms](catch-rate-vs-false-alarms.png)

```
noise x1 (clean fit)           L1    +L2    +L3
false alarms, 1999 clean        0%     0%     0%
ALL 1800 injected errors       33%    61%    78%

noise x3 (wider than tolerances)
false alarms, 1999 clean        0%    47%    47%
ALL 1800 injected errors       33%    78%    86%
```

Per error type, clean run: unit swap and field swap are caught by range checks every time; the decimal shift gets past range checks every time and is caught by the invariants every time; the stale copy passes everything except the repeat check; transpositions are caught 68% of the time, only when the swap moves the distance more than 6%; the 1.6% drift passes everything.

Noisy run: the catch rate goes **up** (78% → 86%) and the 1.6% drift is suddenly "caught" 46% of the time. It isn't. The invariant is flagging 47% of *clean* records too. **A catch rate without a false-alarm rate is not a measurement.** A check that flags everything catches 100% of errors.

## What to take from it

- Range checks stop the loud errors. Those are the ones a person would spot anyway.
- Cross-field invariants stop the plausible errors. They need someone who knows the domain to write them.
- History checks stop copies and jumps. Nothing per-record can.
- Errors smaller than the natural scatter of the data get through, and a check tight enough to catch them flags normal days.
- Set tolerances from your own clean history, and report false alarms every time you change a check.

This is the runtime half: one record, right now, does it make sense. The testing half, before the extractor ships and with no labels, is [`wobbly`](https://github.com/tarunagarwal1981/wobbly).

## Files

| File | What |
|---|---|
| `sanity_layer.py` | generator, six error injectors, three layers, both runs (seed 7) |
| `test_sanity_layer.py` | 10 checks: each layer on hand-made records, the fuel invariant, transpositions always change the value, both headline rows pinned |
| `make_chart.py` | the chart above, from the numbers in the script |

All data is synthetic. The percentages describe this test, not any extractor or any real pipeline.
