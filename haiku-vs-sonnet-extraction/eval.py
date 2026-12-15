"""Run one Claude model over the reports and score each field.
Run: ANTHROPIC_API_KEY=... python eval.py claude-haiku-5-5 reports.jsonl"""
import json, sys, time, anthropic
from make_reports import FIELDS

PROMPT = ("Extract these fields from the ship report as JSON with exactly these keys: "
          + ", ".join(FIELDS) + ". Dates as YYYY-MM-DD, fuel in tonnes, "
          "delay in hours, total remaining fuel across grades. Use null if missing. JSON only.")

def ok(field, got, want):
    if want is None or got is None: return got == want
    if field == "report_date": return str(got) == want
    try: return abs(float(got) - want) <= max(0.05, 0.005 * abs(want))
    except (TypeError, ValueError): return False

def run(model, path):
    client, rows = anthropic.Anthropic(), []
    for r in map(json.loads, open(path)):
        t0 = time.time()
        msg = client.messages.create(model=model, max_tokens=2000,
              messages=[{"role": "user", "content": PROMPT + "\n\n" + r["text"]}])
        try: out = json.loads(next((b.text for b in msg.content if b.type == "text"), "").strip().strip("`").removeprefix("json"))
        except json.JSONDecodeError: out = {}
        rows.append({"id": r["id"], "traps": r["traps"], "secs": time.time() - t0,
                     "in": msg.usage.input_tokens, "out": msg.usage.output_tokens,
                     "hits": {f: ok(f, out.get(f), r["gold"][f]) for f in FIELDS}, "got": out})
    json.dump(rows, open(f"results-{model}.json", "w"), indent=1)

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
