# haiku-vs-sonnet-extraction

**Can the small, cheap model read a messy ship noon report as well as the big one?** This folder runs Claude Haiku 5.5 and Claude Sonnet 5.5 over 500 synthetic noon reports, scores every field against a known answer, and compares accuracy, speed and cost.

On this task, **Haiku matched Sonnet at about 1/15th of the cost.** It did not beat Sonnet: the one-point gap (see results) is two reports out of 500, which is within noise.

```bash
cd evals/haiku-vs-sonnet-extraction
pip install -r requirements.txt            # just the anthropic SDK
export ANTHROPIC_API_KEY=...               # your own key, read from the environment

python make_reports.py 500 > reports.jsonl
python eval.py claude-haiku-5-5 reports.jsonl
python eval.py claude-sonnet-5-5 reports.jsonl
python summarise.py results-*.json
```

`make_reports.py` needs no key and no network. `eval.py` makes one API call per report per model (1,000 calls for the full run) and writes `results-<model>.json`. The key is never stored by any script here.

## What it tests

Each report is a short, shuffled block of text like the one a ship's master sends at noon: steaming hours, distance, average speed, fuel consumed, fuel remaining, main-engine load, and remarks about delays. The model must return eight fields as JSON:

`report_date, hours_run, distance_nm, avg_speed_kn, fuel_used_t, fuel_remaining_t, engine_load_pct, delay_hours`

A report counts as **fully correct** only if all eight fields match (numbers within 0.5% or 0.05, dates exactly, nulls only where the value is genuinely missing).

## All data is synthetic

Nothing here comes from a real ship, company or voyage. The generator uses a fixed seed (`random.Random(42)`), so `python make_reports.py 500` produces the same 500 reports every time. The data is reproducible; model replies are not guaranteed to be, so a rerun may differ by a report or two.

## The traps

Each report can contain one or more of these. They are tagged in the data, and `summarise.py` reports accuracy per trap.

| Trap | What it looks like | Share of 500 |
|---|---|---|
| `date_dmy` | `04/10/2026` written day/month/year. The prompt never says dates are DMY. | 174 |
| `unit_kg` | Fuel used given as `12400 kg`, answer wanted in tonnes | 108 |
| `sum_two_grades` | Remaining fuel split as `ROB VLSFO 392.0 / MGO 168.0`; answer is the total | 113 |
| `missing` | `ME load: n/a`; the right answer is `null`, not a guess | 73 |
| `minutes` | Delay given as `drifted 90 min awaiting orders`, answer wanted in hours | 84 |

There is also a distractor: a `DTG` (distance to go) line carrying a number that is not the distance steamed.

## Results (500 reports, seed 42)

| | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|
| Fully correct | **500 / 500 (100%)** | **498 / 500 (99.6%)** |
| Avg time per report | 1.73 s | 2.01 s |
| Tokens in / out | 123,413 / 163,544 | 123,413 / 118,794 |
| Approx. cost | **$0.09** | **$1.43** |
| Price assumed (per MTok in / out) | $0.10 / $0.50 | $2 / $10 |

Cost is computed from the token counts above at the listed prices, so it moves if prices change. Haiku produced more output tokens than Sonnet here, but its per-token price is low enough that it still comes out about 15x cheaper overall.

### Sonnet's two misses

- **Report 143:** returned an empty result. The cause has not been investigated. It may be a parse or token problem (the reply could not be turned into JSON) rather than a model error.
- **Report 432:** read `04/10/2026` as 4 April instead of 10 April. The prompt never says dates are day/month/year, so this case is genuinely ambiguous, and arguably a flaw in the prompt as much as in the model.

## Caveats

- **A 2-in-500 gap is within noise.** Don't read "100% vs 99.6%" as Haiku being better.
- **Synthetic reports are clean and templated.** Real noon reports have typos, free-text remarks, mixed languages and missing lines, so ~100% almost certainly overstates real-world accuracy for both models.
- **Single run, single seed.** One pass over one set of 500 reports. No repeats, no confidence intervals.
- **`cascade.py` was not exercised.** It sends each report to the cheap model first and escalates to the bigger one only when sanity checks fail (hours out of range, distance not matching speed x hours, kg left unconverted, minutes left as hours). It is included as a starting point, but Haiku never failed here, so it never escalated and is untested against real escalations.

## Why `max_tokens` is 2000

Both models think before they answer, and that thinking counts against `max_tokens`. An earlier run with `max_tokens=300` truncated some replies, so the JSON never arrived. 2000 leaves room for the thinking and the answer. If you lower it, expect empty results that look like model errors but are not.

## Files

| File | What |
|---|---|
| `make_reports.py` | generates the synthetic reports and their correct answers (seed 42) |
| `eval.py` | runs one model over the reports, scores each field, writes `results-<model>.json` |
| `summarise.py` | accuracy per field, per trap, tokens and average time for each results file |
| `cascade.py` | cheap-first, escalate-on-failed-sanity-check wrapper (not exercised) |
| `requirements.txt` | `anthropic` |

`reports.jsonl` and `results-*.json` are generated and git-ignored.
