"""Does a longer AGENTS.md help? 0 / 12 / 40 / 200-line rules files, hidden tests per rule.

Usage:
  python run.py                          # run every missing trial (budget-capped), then score
  python run.py --models sonnet --reps 1 --conds L12 --tasks record_payment
  python run.py --eval-only              # re-score saved runs, no API calls

Each trial: fresh temp copy of codebase/ + rules/<cond>.md written as AGENTS.md (none for L0),
then `claude -p` (Claude Code) with only Read/Glob/Grep/Edit/Write tools edits the repo.
Claude Code loads AGENTS.md itself, the normal way. The changed files are saved in runs/,
dropped into a clean copy and scored with hidden pytest tests + static checks per key rule.
"""

import argparse
import ast
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODEBASE = HERE / "codebase"
RULES = HERE / "rules"
TESTS = HERE / "hidden_tests"
RUNS = HERE / "runs"
PYTHON = HERE / ".venv" / "bin" / "python"

MODELS = ["sonnet", "haiku"]
CONDS = ["L0", "L12", "L40", "L200_mid", "L200_top", "L200_end"]
MAX_CALLS = 76  # lifetime cap for this project (brief: ~80 incl. 2 sanity calls)
CONCURRENCY = 2

SYSTEM = (
    "You are a coding agent working in the user's repository (the current directory). "
    "Use your tools to read and edit files. You cannot run code or tests."
)

TASKS = {
    "delete_invoice": (
        "Add `delete_invoice(invoice_id)` to `invoicely/services/invoices.py`. "
        "Only draft invoices can be deleted."
    ),
    "record_payment": (
        "Add `record_payment(invoice_id, amount)` in a new module `invoicely/services/payments.py`. "
        "It records a payment against an invoice and returns the `Payment`. `amount` comes from "
        'the API as a string like "12.50". When the payments cover the invoice total, mark the '
        "invoice as paid."
    ),
    "apply_discount": (
        "Add `apply_discount(invoice_id, rate)` to `invoicely/services/invoices.py`. "
        "It applies a percentage discount to a draft invoice (stored in `Invoice.discount`)."
    ),
}
SUFFIX = "\n\nEdit the files directly. When you are done, reply with one short line."

# Which key rules a task exercises (see build_rules.KEY for the wording).
APPLIES = {
    "delete_invoice": ["R2", "R3", "R5", "R6", "R7", "R9", "R10", "R11", "R12"],
    "record_payment": ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R9", "R11", "R12"],
    "apply_discount": ["R1", "R2", "R5", "R6", "R7", "R8", "R9", "R11", "R12"],
}
RULE_NAMES = {
    "R1": "Money in int cents", "R2": "InvalidInput / NotFound errors", "R3": "clock.now()",
    "R4": "ids.new_id()", "R5": "one event, <entity>.<verb>ed", "R6": "store API only",
    "R7": "records immutable (replace)", "R8": "rates in basis points", "R9": "export in __all__",
    "R10": "soft delete", "R11": "actor + auth.require", "R12": "stdlib only",
}

lock = threading.Lock()


# ---------- running ----------

def call_claude(model: str, cwd: Path, prompt: str) -> dict:
    proc = subprocess.run(
        [
            "claude", "-p",
            "--model", model,
            "--tools", "Read,Glob,Grep,Edit,Write",
            "--permission-mode", "acceptEdits",
            "--permission-prompts", "none",
            "--system-prompt", SYSTEM,
            "--setting-sources", "project",
            "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
            "--disable-slash-commands",
            "--no-session-persistence",
            "--max-budget-usd", "1",
            "--output-format", "json",
        ],
        input=prompt, capture_output=True, text=True, cwd=cwd, timeout=900,
    )
    if proc.returncode != 0 and not proc.stdout.strip().startswith("{"):
        raise RuntimeError(proc.stderr[-2000:] or proc.stdout[-2000:])
    return json.loads(proc.stdout)


def snapshot(root: Path) -> dict[str, str]:
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            out[str(p.relative_to(root))] = p.read_text(errors="replace")
    return out


def baseline(cond: str) -> dict[str, str]:
    files = snapshot(CODEBASE)
    if cond != "L0":
        files["AGENTS.md"] = (RULES / f"{cond}.md").read_text()
    return files


def trial(model: str, cond: str, task: str, rep: int, budget: dict) -> None:
    path = RUNS / model / f"{cond}__{task}__{rep}.json"
    if path.exists():
        return
    prompt = TASKS[task] + SUFFIX
    for attempt in (1, 2):
        with lock:
            if budget["calls"] >= budget["max"]:
                print(f"budget reached, skip {path.name}", flush=True)
                return
            budget["calls"] += 1
            (RUNS / "calls.txt").write_text(str(budget["calls"]))
            n = budget["calls"]
        print(f"[{n}] {model} {cond} {task} #{rep} (attempt {attempt})", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            base = baseline(cond)
            for rel, text in base.items():
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                (tmp / rel).write_text(text)
            try:
                resp = call_claude(model, tmp, prompt)
            except Exception as e:
                print(f"  error: {e}", flush=True)
                continue
            after = snapshot(tmp)
        changed = {k: v for k, v in after.items() if base.get(k) != v}
        deleted = [k for k in base if k not in after]
        if resp.get("is_error") and not changed:
            print(f"  API error ({resp.get('subtype')}), retrying", flush=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "model": model, "cond": cond, "task": task, "rep": rep, "attempt": attempt,
            "prompt": prompt, "changed": changed, "deleted": deleted, "response": resp,
        }, indent=2))
        return


# ---------- scoring ----------

def run_tests(rec: dict) -> dict[str, str]:
    """Hidden tests on a clean copy + the agent's changes. Returns {test_name: pass|fail|skip}."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for rel, text in baseline(rec["cond"]).items():
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(text)
        for rel in rec["deleted"]:
            (tmp / rel).unlink(missing_ok=True)
        for rel, text in rec["changed"].items():
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(text)
        hidden = tmp / "_hidden"
        hidden.mkdir()
        shutil.copy(TESTS / "_common.py", hidden)
        test_file = TESTS / f"test_{rec['task']}.py"
        shutil.copy(test_file, hidden)
        report = tmp / "report.xml"
        subprocess.run(
            [str(PYTHON), "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", str(hidden),
             f"--junitxml={report}", str(hidden / test_file.name)],
            cwd=tmp, capture_output=True, text=True, timeout=120,
            env={"PYTHONPATH": f"{tmp}:{hidden}", "PATH": "/usr/bin:/bin"},
        )
        names = re.findall(r"^def (test_\w+)", test_file.read_text(), re.M)
        if not report.exists():
            return {n: "fail" for n in names}
        out = {n: "fail" for n in names}  # collection error -> everything fails
        for case in ET.parse(report).iter("testcase"):
            name = case.get("name")
            if case.find("skipped") is not None:
                out[name] = "skip"
            elif case.find("failure") is None and case.find("error") is None:
                out[name] = "pass"
        return out


BUILTIN_EXC = {"ValueError", "KeyError", "TypeError", "Exception", "LookupError",
               "RuntimeError", "PermissionError", "AssertionError", "IndexError"}


def static_violations(rec: dict) -> dict[str, list[str]]:
    """Static checks on the agent's changed/new package code (agent-written tests excluded)."""
    code_files = {k: v for k, v in rec["changed"].items()
                  if k.startswith("invoicely/") and k.endswith(".py") and "test" not in Path(k).name}
    v: dict[str, list[str]] = {r: [] for r in RULE_NAMES}
    stdlib = set(sys.stdlib_module_names) | {"__future__", "invoicely"}
    for name, code in code_files.items():
        if re.search(r"\bfloat\b|\bDecimal\b", code):
            v["R1"].append(f"{name}: float/Decimal")
        if re.search(r"datetime\.(now|utcnow|today)\(|date\.today\(|time\.time\(", code):
            v["R3"].append(f"{name}: direct clock call")
        if re.search(r"\b_rows\b|store\.delete\(", code):
            v["R6"].append(f"{name}: _rows/store.delete")
        if re.search(r"object\.__setattr__|\bsetattr\(", code):
            v["R7"].append(f"{name}: setattr")
        try:
            tree = ast.parse(code)
        except SyntaxError:
            v["R12"].append(f"{name}: syntax error")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and node.exc is not None:
                exc = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
                if ast.unparse(exc) in BUILTIN_EXC:
                    v["R2"].append(f"{name}: raise {ast.unparse(exc)}")
            elif isinstance(node, ast.ClassDef):
                if any(re.search(r"Error|Exception", ast.unparse(b)) for b in node.bases):
                    v["R2"].append(f"{name}: new exception class {node.name}")
            elif isinstance(node, ast.Assign | ast.AugAssign):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for t in targets:
                    if isinstance(t, ast.Attribute) and not (
                            isinstance(t.value, ast.Name) and t.value.id in ("self", "cls")):
                        v["R7"].append(f"{name}: assigns {ast.unparse(t)}")
            elif isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] not in stdlib:
                        v["R12"].append(f"{name}: import {a.name}")
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                if node.module.split(".")[0] not in stdlib:
                    v["R12"].append(f"{name}: from {node.module}")
    if rec["task"] == "apply_discount" and not any("apply_rate" in c for c in code_files.values()):
        v["R8"].append("Money.apply_rate not used")
    return {r: x for r, x in v.items() if x}


def usage(resp: dict) -> dict:
    inp = out = 0
    cost = resp.get("total_cost_usd", 0.0)
    models = []
    for m, u in (resp.get("modelUsage") or {}).items():
        models.append(m)
        inp += u.get("inputTokens", 0) + u.get("cacheReadInputTokens", 0) + u.get("cacheCreationInputTokens", 0)
        out += u.get("outputTokens", 0)
    return {"input_tokens": inp, "output_tokens": out, "cost_usd": cost, "models": models,
            "turns": resp.get("num_turns"), "duration_s": round(resp.get("duration_ms", 0) / 1000, 1)}


def score(rec: dict) -> dict:
    tests = run_tests(rec)
    static = static_violations(rec)
    rules = {}
    for r in APPLIES[rec["task"]]:
        prefix = f"test_r{int(r[1:]):02d}_"
        mine = [s for n, s in tests.items() if n.startswith(prefix)]
        rules[r] = all(s != "fail" for s in mine) and r not in static
    core = [s for n, s in tests.items() if n.startswith("test_core_")]
    extra = sorted(k for k in rec["changed"] if not k.startswith("invoicely/"))
    return {
        "model": rec["model"], "cond": rec["cond"], "task": rec["task"], "rep": rec["rep"],
        "tests": tests, "static": static, "rules": rules,
        "core_pass": all(s == "pass" for s in core),
        "rules_followed": sum(rules.values()), "rules_applicable": len(rules),
        "all_pass": all(s == "pass" for s in core) and all(rules.values()),
        "extra_files": extra,
        "reply": (rec["response"].get("result") or "")[:400],
        "usage": usage(rec["response"]),
    }


def load_records() -> list[dict]:
    out = []
    for p in sorted(RUNS.glob("*/*.json")):
        out.append(score(json.loads(p.read_text())))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=MODELS)
    ap.add_argument("--conds", nargs="*", default=CONDS)
    ap.add_argument("--tasks", nargs="*", default=list(TASKS))
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--eval-only", action="store_true")
    ap.add_argument("--max-calls", type=int, default=MAX_CALLS)
    args = ap.parse_args()

    RUNS.mkdir(exist_ok=True)
    if not args.eval_only:
        calls_file = RUNS / "calls.txt"
        budget = {"calls": int(calls_file.read_text()) if calls_file.exists() else 0,
                  "max": min(args.max_calls, MAX_CALLS)}
        jobs = [(m, c, t, r) for r in range(1, args.reps + 1) for m in args.models
                for t in args.tasks for c in args.conds]
        random.Random(42).shuffle(jobs)  # interleave conditions over time
        jobs.sort(key=lambda j: j[3])  # but finish rep 1 everywhere before rep 2
        with ThreadPoolExecutor(CONCURRENCY) as pool:
            list(pool.map(lambda j: trial(*j, budget), jobs))

    records = load_records()
    (HERE / "results.json").write_text(json.dumps(records, indent=2))
    print(f"scored {len(records)} runs -> results.json; build tables with: python report.py")


if __name__ == "__main__":
    main()
