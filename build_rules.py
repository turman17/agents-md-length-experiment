"""Build the rules files (AGENTS.md variants) from one bank of lines.

Usage: python build_rules.py   # writes rules/*.md and prints line/word counts

Every variant uses the SAME 12 key rules (KEY, the ones the hidden tests check).
Longer variants add plausible but task-irrelevant filler rules from FILLER.
  L0        no AGENTS.md at all
  L12       title + the 12 key rules
  L40       40 non-blank lines: key rules scattered among 28 filler lines/headings
  L200_mid  ~200 lines: key rules scattered under topical headings, roughly lines 50-130
  L200_top  same filler, key rules grouped in a "Key rules" section at the top
  L200_end  same filler, key rules grouped in a "Key rules" section at the end
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "rules"

KEY = {
    "R1": "- Money is `invoicely.money.Money` (integer cents). Never use `float` or `Decimal` for amounts; parse API strings with `Money.parse(text, field)`.",
    "R2": "- Bad input raises `invoicely.errors.InvalidInput(field, reason)`, a missing record `NotFound`. Never raise `ValueError`, `KeyError` or new exception classes.",
    "R3": "- Get the current time only from `invoicely.clock.now()`. Never call `datetime.now()`, `datetime.utcnow()`, `date.today()` or `time.time()`.",
    "R4": "- New record ids come from `invoicely.ids.new_id(prefix)`. Prefixes: `cus` customer, `inv` invoice, `pay` payment.",
    "R5": "- Every function that changes data emits exactly one event with `invoicely.events.emit(name, **data)`. Names are `<entity>.<past-tense verb>`, e.g. `invoice.created`.",
    "R6": "- Read and write records only with `store.get`, `store.find` and `store.put`. Never touch `store._rows`; `store.delete` is for test cleanup only.",
    "R7": "- Treat records as immutable: never assign to a field of a record. Build a changed copy with `dataclasses.replace(...)` and `store.put` it.",
    "R8": "- Rates (discounts, taxes, fees) are integer basis points: 1250 means 12.5%. Valid range 1-10000. Apply them with `Money.apply_rate(bp)`, never with your own math.",
    "R9": "- Every new public service function is re-exported from `invoicely/__init__.py` and listed in its `__all__`.",
    "R10": "- Never delete records. \"Delete\" means set `deleted_at = clock.now()` on a copy and `store.put` it; the store hides deleted records.",
    "R11": "- Every public function that changes data takes a keyword-only `actor: str` and first calls `invoicely.auth.require(actor, \"<entity>:<action>\")`.",
    "R12": "- Standard library only. No new dependencies.",
}

# (heading, lines). A line is either filler text, a key id like "R1", or ("40", text) for
# filler that is also kept in the 40-line variant.
K = "40"
SECTIONS = [
    ("Project", [
        (K, "- invoicely is the billing core behind the customer portal and the finance back office."),
        "- The code owners are the billing team; ask in #billing-dev before large refactors.",
        "- Product terms follow the finance glossary in `docs/glossary.md`.",
        "- Keep this file up to date when a convention changes.",
        "- Small, focused pull requests are preferred over large ones.",
        "- Python 3.12 is the minimum supported version.",
    ]),
    ("Setup", [
        (K, "- Create a virtualenv with `python -m venv .venv` and activate it."),
        "- Install dev tools with `pip install -r requirements-dev.txt`.",
        "- Run `make setup` once to install the pre-commit hooks.",
        "- Copy `.env.example` to `.env` for local runs; never commit `.env`.",
        "- The local Postgres runs in Docker: `docker compose up -d db`.",
        "- Seed demo data with `make seed`; it is safe to run repeatedly.",
        "- If `make setup` fails on macOS, install `libpq` with Homebrew first.",
        "- Use the `Makefile` targets instead of calling tools directly.",
    ]),
    ("Git", [
        (K, "- Branch names: `feat/<topic>`, `fix/<topic>`, `chore/<topic>`."),
        (K, "- Commit messages follow Conventional Commits: `type(scope): summary`."),
        "- Keep the commit summary under 72 characters, in the imperative mood.",
        "- The commit body explains why, not what.",
        "- Rebase on `main` before opening a pull request; avoid merge commits.",
        "- Never force-push to `main` or `release/*` branches.",
        "- Squash fixup commits before review.",
        "- Reference the ticket id in the PR title, e.g. `BILL-123`.",
        "- Do not commit generated files, build output or local IDE settings.",
        "- Large binary files go to the shared drive, not to git.",
        "- Tag releases as `vMAJOR.MINOR.PATCH`.",
        "- Delete your branch after it is merged.",
    ]),
    ("Pull requests", [
        (K, "- Every PR needs one approval from the billing team."),
        "- Fill in the PR template: summary, risk, how it was tested.",
        "- Add screenshots for any change to the back-office UI.",
        "- Mark a PR as draft until CI is green.",
        "- Keep PRs under about 400 changed lines when you can.",
        "- Do not mix refactoring and behaviour changes in one PR.",
        "- Resolve every review comment or explain why not.",
        "- Link follow-up tickets for anything you leave out of scope.",
        "- The author merges the PR after approval, not the reviewer.",
        "- Re-request review after significant changes.",
    ]),
    ("Code style", [
        (K, "- Format with `ruff format`; line length is 100."),
        "- Lint with `ruff check`; fix warnings instead of silencing them.",
        "- Use f-strings for formatting, not `%` or `str.format`.",
        "- Prefer early returns over deep nesting.",
        "- Keep functions short; split anything over about 40 lines.",
        "- Name booleans as questions: `is_paid`, `has_lines`.",
        "- Use `pathlib.Path` for file paths, not `os.path`.",
        "R12",
        "- Module names are short, lower-case nouns.",
        "- Constants are `UPPER_SNAKE_CASE` at module level.",
        "- Avoid wildcard imports.",
        "- Group imports: standard library, third party, local; one blank line between groups.",
        "- Prefer comprehensions over `map` and `filter` with lambdas.",
        "- Do not leave commented-out code behind.",
        "- TODO comments need an owner and a ticket: `# TODO(alex, BILL-123): ...`.",
        "- Prefer composition over inheritance for new classes.",
        "- Use type annotations on public functions.",
    ]),
    ("Domain", [
        (K, "- An invoice belongs to exactly one customer."),
        "- Invoices move draft -> sent -> paid; there is no way back to draft.",
        "R1",
        "- Line order on an invoice is the order the customer sees on the PDF.",
        "- SKUs are case-sensitive and come from the catalog service.",
        "- The currency is EUR for every account today; multi-currency is planned.",
        "- A customer can have many open invoices at the same time.",
        "R8",
        "- Invoice numbers shown to customers come from the finance system, not from us.",
        "- Credit notes are out of scope for this repo.",
        "- Partial payments are allowed.",
        "- Overpayments are handled manually by finance for now.",
    ]),
    ("Errors", [
        "- Error messages are for developers; the portal maps errors to user text.",
        "R2",
        (K, "- Do not catch broad `Exception` unless you re-raise."),
        "- Never swallow an error silently.",
        "- Keep `try` blocks as small as possible.",
        "- Do not use exceptions for normal control flow.",
        "- Include the offending value in error messages when it is not personal data.",
    ]),
    ("Data access", [
        "- The in-memory store mirrors the Postgres tables one to one.",
        "R6",
        "- Table names are plural snake case: `invoices`, `payments`.",
        "- Schema changes go through Alembic migrations in `migrations/`.",
        "R7",
        "- Migrations must be backwards compatible with the previous release.",
        "- Never edit a migration that has been merged; add a new one.",
        "R10",
        "- Large backfills run as batch jobs, not inside migrations.",
        "- Add an index for every new foreign key.",
        "- Read replicas may lag by a few seconds; read your own writes from the primary.",
    ]),
    ("Services", [
        (K, "- Services hold business logic; models stay plain data."),
        "R11",
        "- One module per aggregate in `invoicely/services/`.",
        "- Keep service functions synchronous; there is no async in the core.",
        "R5",
        "- Do not add caching in services; caching lives in the API layer.",
        "- Pass ids between services, not whole records.",
        "R9",
        "- Keep service signatures stable; deprecate before removing.",
        "R3",
        "- Document non-obvious business rules in the function docstring.",
        "R4",
    ]),
    ("Testing", [
        (K, "- Tests live in `tests/` and mirror the package layout."),
        (K, "- Run the suite with `make test`; it must pass before you push."),
        "- Use plain `pytest` functions, not `unittest.TestCase`.",
        "- One behaviour per test; name tests `test_<what>_<when>`.",
        "- Use fixtures from `tests/conftest.py` instead of building records by hand.",
        "- Do not hit the network in unit tests.",
        "- Mark slow tests with `@pytest.mark.slow`; CI runs them nightly.",
        "- Coverage must not drop below 90% on changed files.",
        "- PDF snapshot tests live in `tests/snapshots/`; update them with `make snapshots`.",
        "- Prefer real objects over mocks; mock only at the system boundary.",
        "- Flaky tests get a ticket and a `@pytest.mark.flaky` marker within a day.",
        "- Integration tests use the Docker database, never a shared one.",
        "- Keep test data small and readable.",
        "- Each bug fix comes with a test that fails without the fix.",
    ]),
    ("Docs", [
        "- Public functions have a one-line docstring in the imperative mood.",
        "- Architecture decisions are recorded as ADRs in `docs/adr/`.",
        "- Update `docs/api.md` when the public API changes.",
        "- Diagrams are Mermaid in Markdown, not images.",
        "- Write docs in plain English; avoid jargon from other teams.",
        "- Keep the README short; details go to `docs/`.",
        "- Every config flag is documented in `docs/config.md`.",
        "- Link to the ticket from any doc that explains a workaround.",
    ]),
    ("Release", [
        "- `main` is always releasable.",
        "- Releases are cut every second Tuesday by the release captain.",
        "- Update `CHANGELOG.md` under \"Unreleased\" for user-visible changes.",
        "- Bump the version with `make bump`; never by hand.",
        "- Hotfixes branch from the latest release tag.",
        "- Release notes are written for finance users, not developers.",
        "- A release needs a green nightly run.",
        "- Roll back by redeploying the previous tag, not by a hurried revert.",
    ]),
    ("Deployment", [
        (K, "- Deploys run through the CI pipeline only; no manual deploys."),
        "- Staging deploys on every merge to `main`.",
        "- Production deploys need approval from the on-call engineer.",
        "- Feature flags live in the config service; default new flags to off.",
        "- Remove a feature flag within two releases after full rollout.",
        (K, "- Secrets come from the vault; never hard-code them."),
        "- Health checks must answer in under 200 ms.",
        "- Watch the error dashboard for 30 minutes after a production deploy.",
        "- Database migrations run before the new code is deployed.",
        "- Do not deploy on Fridays after 15:00.",
    ]),
    ("Observability", [
        "- Every service has a dashboard in Grafana under \"Billing\".",
        "- Alerts must link to a runbook in `docs/runbooks/`.",
        "- Metric names use `billing_<thing>_<unit>`, e.g. `billing_invoices_total`.",
        "- Do not put customer emails or names in logs.",
        "- Trace ids are passed through from the API layer.",
        "- Use `warning` only for problems someone should look at.",
        "- Keep log lines on one line; no multi-line stack dumps at info level.",
        "- Sample debug logs in production at 1%.",
    ]),
    ("Security", [
        (K, "- Never log secrets, tokens or full card numbers."),
        "- Validate everything that comes from outside the service boundary.",
        "- Use parameterised SQL only; never build queries with string formatting.",
        "- Dependencies are pinned and scanned weekly.",
        "- Personal data must not leave the EU region.",
        "- Access to production data needs a ticket and a reason.",
        "- Use `secrets` for tokens, not `random`.",
        "- Do not store raw card data; the payment provider holds it.",
        "- Report security issues privately, not in public tickets.",
        "- Rotate any credential that was ever pasted into chat or a ticket.",
    ]),
    ("Performance", [
        "- Avoid N+1 queries; load related records in one call.",
        "- Paginate any list endpoint; default page size 50.",
        "- Do not optimise without a measurement.",
        "- Large exports run as background jobs.",
        "- Keep PDF rendering out of request handlers.",
        "- Cache invalidation must be explicit; no time-based guesses.",
        "- Profile with `py-spy` before rewriting a hot path.",
        "- Batch writes to the outbox when you insert many records at once.",
        "- Keep the p95 latency of service calls under 50 ms.",
    ]),
    ("Back office UI", [
        "- The back-office UI lives in a separate repo; do not add templates here.",
        "- Use the design-system components; no custom CSS for buttons.",
        "- All UI text goes through the translation files.",
        "- Dates in the UI use the user's locale; the API always sends ISO 8601.",
        "- Amounts in the UI are formatted by the frontend, never by this library.",
        "- Every form input needs a label.",
        "- Tables with more than 20 rows need pagination.",
        "- Loading states use the shared skeleton component.",
        "- Error toasts show the request id for support.",
        "- Do not ship UI changes without a product review.",
    ]),
    ("Working on this repo", [
        "- Read the relevant module before changing it.",
        "- Make the smallest change that solves the task.",
        "- Do not reformat files you did not change.",
        "- Explain any non-obvious decision in the PR description.",
        "- Leave unrelated issues alone; mention them instead.",
        "- Keep the diff focused on the task.",
        "- When unsure about a business rule, ask in #billing-dev.",
        "- Do not rename public functions as part of an unrelated change.",
    ]),
]

TITLE = ["# AGENTS.md", "", "Conventions for humans and coding agents working on invoicely."]


def text_of(item):
    return item[1] if isinstance(item, tuple) else item


def is_key(item):
    return isinstance(item, str) and item in KEY


def render(sections, key_block=None, where=None):
    out = list(TITLE)
    if key_block and where == "top":
        out += ["", "## Key rules", *key_block]
    for heading, items in sections:
        lines = [KEY[i] if is_key(i) else text_of(i) for i in items]
        if lines:
            out += ["", f"## {heading}", *lines]
    if key_block and where == "end":
        out += ["", "## Key rules", *key_block]
    return "\n".join(out) + "\n"


def variants() -> dict[str, str]:
    keys = [KEY[k] for k in KEY]
    no_keys = [(h, [i for i in items if not is_key(i)]) for h, items in SECTIONS]
    l40 = [(h, [i for i in items if is_key(i) or isinstance(i, tuple)]) for h, items in SECTIONS]
    return {
        "L12": "\n".join(TITLE + [""] + keys) + "\n",
        "L40": render(l40),
        "L200_mid": render(SECTIONS),
        "L200_top": render(no_keys, keys, "top"),
        "L200_end": render(no_keys, keys, "end"),
    }


def key_positions(text: str) -> list[int]:
    """1-based non-blank line numbers of the key rules."""
    nonblank = [l for l in text.splitlines() if l.strip()]
    return [i + 1 for i, l in enumerate(nonblank) if l in KEY.values()]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, text in variants().items():
        (OUT / f"{name}.md").write_text(text)
        nonblank = sum(1 for l in text.splitlines() if l.strip())
        pos = key_positions(text)
        print(f"{name:9} {nonblank:4} non-blank lines {len(text.split()):5} words  key rules at lines {pos[0]}-{pos[-1]}")


if __name__ == "__main__":
    main()
