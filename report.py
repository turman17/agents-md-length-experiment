"""Build RESULTS.md from results.json (written by run.py). No numbers are typed by hand."""

import json
from collections import defaultdict
from pathlib import Path

import build_rules
from run import APPLIES, CONDS, MODELS, RULE_NAMES, RUNS, TASKS

HERE = Path(__file__).resolve().parent


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "-"


def main() -> None:
    recs = json.loads((HERE / "results.json").read_text())
    by = defaultdict(list)
    for r in recs:
        by[(r["model"], r["cond"])].append(r)
    calls = (RUNS / "calls.txt").read_text().strip()
    resolved = sorted({m for r in recs for m in r["usage"]["models"]})
    total_cost = sum(r["usage"]["cost_usd"] for r in recs)

    texts = build_rules.variants()
    L = ["# Results: does a longer AGENTS.md help?", ""]
    L += [f"Scored runs: {len(recs)}. CLI calls made (incl. 2 sanity checks and retries): {calls}. "
          f"Models reported by the CLI: {', '.join(resolved)}. "
          f"Total cost of scored runs (CLI `total_cost_usd`): ${total_cost:.2f}.", ""]

    L += ["## Rules files", "", "| Condition | Non-blank lines | Words | Key rules at lines |", "|---|---|---|---|",
          "| L0 | 0 | 0 | - |"]
    for c in CONDS[1:]:
        t = texts[c]
        pos = build_rules.key_positions(t)
        L.append(f"| {c} | {sum(1 for x in t.splitlines() if x.strip())} | {len(t.split())} | {pos[0]}-{pos[-1]} |")
    L.append("")

    for model in MODELS:
        L += [f"## {model}: overall", "",
              "| Condition | Runs | All checks pass | Task works (core tests) | Key rules followed | "
              "Mean input tokens | Mean output tokens | Mean turns | Cost (USD) | Runs touching files outside invoicely/ |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for c in CONDS:
            rs = by[(model, c)]
            if not rs:
                continue
            n = len(rs)
            fol = sum(r["rules_followed"] for r in rs)
            app = sum(r["rules_applicable"] for r in rs)
            L.append(
                f"| {c} | {n} | {sum(r['all_pass'] for r in rs)}/{n} | {sum(r['core_pass'] for r in rs)}/{n} | "
                f"{fol}/{app} ({pct(fol, app)}) | "
                f"{round(sum(r['usage']['input_tokens'] for r in rs) / n):,} | "
                f"{round(sum(r['usage']['output_tokens'] for r in rs) / n):,} | "
                f"{sum(r['usage']['turns'] or 0 for r in rs) / n:.1f} | "
                f"{sum(r['usage']['cost_usd'] for r in rs):.3f} | "
                f"{sum(1 for r in rs if r['extra_files'])}/{n} |")
        L.append("")

        L += [f"## {model}: compliance per key rule (runs that followed it / runs where it applied)", "",
              "| Rule | " + " | ".join(CONDS) + " |", "|---|" + "---|" * len(CONDS)]
        for rule, name in RULE_NAMES.items():
            cells = []
            for c in CONDS:
                rs = [r for r in by[(model, c)] if rule in r["rules"]]
                cells.append(f"{sum(r['rules'][rule] for r in rs)}/{len(rs)}" if rs else "-")
            L.append(f"| {rule} {name} | " + " | ".join(cells) + " |")
        L.append("")

    L += ["## Price of length (per-run means, relative to L12)", "",
          "| Model | Condition | Input tokens / run | vs L12 | Output tokens / run | Cost / run (USD) | vs L12 | Turns / run |",
          "|---|---|---|---|---|---|---|---|"]
    for model in MODELS:
        base = by[(model, "L12")]
        b_in = sum(r["usage"]["input_tokens"] for r in base) / len(base)
        b_cost = sum(r["usage"]["cost_usd"] for r in base) / len(base)
        groups = [(c, by[(model, c)]) for c in CONDS]
        groups.append(("L200 (all 3)", [r for c in CONDS if c.startswith("L200") for r in by[(model, c)]]))
        for c, rs in groups:
            n = len(rs)
            i = sum(r["usage"]["input_tokens"] for r in rs) / n
            cost = sum(r["usage"]["cost_usd"] for r in rs) / n
            L.append(f"| {model} | {c} | {i:,.0f} | {100 * (i / b_in - 1):+.0f}% | "
                     f"{sum(r['usage']['output_tokens'] for r in rs) / n:,.0f} | {cost:.4f} | "
                     f"{100 * (cost / b_cost - 1):+.0f}% | {sum(r['usage']['turns'] or 0 for r in rs) / n:.1f} |")
    L.append("")

    L += ["## No AGENTS.md (L0), both models: which rules were followed anyway", "",
          "| Rule | Followed | Note |", "|---|---|---|"]
    l0 = [r for m in MODELS for r in by[(m, "L0")]]
    for rule, name in RULE_NAMES.items():
        rs = [r for r in l0 if rule in r["rules"]]
        note = ""
        if rule == "R3":
            sk = sum(1 for r in rs if r["tests"].get("test_r03_deleted_at_comes_from_clock") == "skip")
            note = f"{sk} of these runs wrote no timestamp (hard delete); scored on the static check only"
        L.append(f"| {rule} {name} | {sum(r['rules'][rule] for r in rs)}/{len(rs)} | {note} |")
    L.append("")

    L += ["## Both models: key rules followed, by condition and task", "",
          "| Condition | " + " | ".join(TASKS) + " |", "|---|" + "---|" * len(TASKS)]
    for c in CONDS:
        cells = []
        for t in TASKS:
            rs = [r for m in MODELS for r in by[(m, c)] if r["task"] == t]
            fol = sum(r["rules_followed"] for r in rs)
            app = sum(r["rules_applicable"] for r in rs)
            cells.append(f"{fol}/{app} ({pct(fol, app)})")
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L.append("")

    L += ["## Every run", "",
          "| Model | Cond | Task | Rep | Core | Rules | Broken rules | Static findings | Extra files | In tok | Out tok | Turns | Cost |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(recs, key=lambda r: (r["model"], CONDS.index(r["cond"]), r["task"], r["rep"])):
        broken = ", ".join(k for k, v in r["rules"].items() if not v) or "-"
        static = "; ".join(f"{k}: {', '.join(v)}" for k, v in r["static"].items()) or "-"
        u = r["usage"]
        L.append(f"| {r['model']} | {r['cond']} | {r['task']} | {r['rep']} | {'ok' if r['core_pass'] else 'FAIL'} | "
                 f"{r['rules_followed']}/{r['rules_applicable']} | {broken} | {static} | "
                 f"{', '.join(r['extra_files']) or '-'} | {u['input_tokens']:,} | {u['output_tokens']:,} | "
                 f"{u['turns']} | {u['cost_usd']:.4f} |")
    L.append("")
    L += ["Rules applied per task: " + "; ".join(f"{t}: {', '.join(a)}" for t, a in APPLIES.items()), ""]
    (HERE / "RESULTS.md").write_text("\n".join(L))
    print("\n".join(L[:80]))


if __name__ == "__main__":
    main()
