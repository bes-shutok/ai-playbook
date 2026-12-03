# Python Development Guidelines

Python-specific development patterns observed across projects.
Instruction files reference numbered clauses here rather than restating full text.

Language-agnostic agent workflow lessons live in `~/Projects/.ai-playbook/agent_workflow_guidelines.md`.

## 1. Test Tabular Data Construction

When constructing CSV, TSV, or fixed-width test data for any parser or reader test:

1.1. Verify column alignment immediately by printing the parsed row as a dict:
`print(dict(zip(header, row)))`. Do this as the first debug step, not after guessing.

1.2. Copy working test rows from existing tests and modify values only; never construct
tabular rows from scratch. Hand-counting delimiters is the single biggest source of wasted
debug iterations in parser tests.

1.3. When a test row fails, print the parsed dict first. Do NOT add or remove delimiters
blindly; find out where fields actually land.

1.4. Assert column counts explicitly in test setup: `assert len(row) == expected_count`.
This catches misalignment before it manifests as a wrong-value bug.

## 2. Post-Extraction Cleanup (Python)

See `agent_workflow_guidelines.md #4` for the general rule. Python-specific commands:

2.1. Run `ruff check <source_file> --select=F401,F811` on the source module before
committing. F401 catches unused imports left behind; F811 catches redefined functions
from incomplete removal. When ruff is unavailable on the host, never skip the check
silently: run `python3 -m py_compile <source_file>` as the syntax sanity step, verify
every import line the diff adds is referenced in the module, and record the
substitution in the run output.

2.2. Search for duplicate function definitions in the source file:
`grep -n "def <function_name>" <source_file>`.

## 3. Avoid `__getattr__` Delegation in Wrapper Dataclasses

Never use `__getattr__` to delegate attribute access from a wrapper to an inner object:

```python
# ❌ WRONG: __getattr__ delegation breaks type checkers
@dataclass
class AcquisitionContext:
    acq: CryptoAcquisition
    tx_key: str
    def __getattr__(self, name: str):  # type: Any
        return getattr(self.acq, name)  # mypy/pyright cannot resolve .date, .asset, etc.
```

Type checkers (`mypy`, `pyright`) cannot resolve delegated attributes through `__getattr__`,
turning every `wrapper.date` access into an unverifiable operation. Callers also have no IDE
completion for the proxied fields.

**Fix:** Add the extra fields directly to the domain entity or to a separate named parameter.
If the domain entity is immutable and processing metadata must be attached at a different
layer, use a `NamedTuple` or a plain `@dataclass` with all fields declared explicitly: never
delegate via `__getattr__`.

```python
# ✅ GOOD: all fields explicit, type-checker verified
@dataclass(frozen=True)
class CryptoAcquisition:
    date: str
    asset: str
    tx_key: str            # processing metadata co-located with domain data
    source_row_index: int
```

## 4. Monkeypatch Module-Level Path Constants in Unit Tests

When production code uses a module-level path constant resolved at import time:

```python
# production module
_REPO_ROOT = Path(__file__).resolve().parents[3]
_DECISION_POINTS_DIR = _REPO_ROOT / "docs/config/decision_points"
```

Unit tests that exercise functions depending on that constant must monkeypatch the constant
itself, not place real files at the live path. Without patching, tests silently depend on a
real filesystem artifact; they fail with a cryptic `FileNotFoundError` on a fresh checkout
or when the file is moved, rather than with a meaningful test failure.

```python
# ✅ GOOD
def test_loads_flags(monkeypatch, tmp_path):
    (tmp_path / "2025.toml").write_text("[meta]\nfiscal_year = 2025\n[countries.PT]\nexclude_loan_repayment_gains = true\n")
    monkeypatch.setattr(config_module, "_DECISION_POINTS_DIR", tmp_path)
    result = config_module._load_decision_points_flags("PT", 2025, logger)
    assert result["exclude_loan_repayment_gains"] is True
```

This extends the `Path(__file__)` pattern in §4 to constants that are computed
once at module load: they are equally fragile and require the same monkeypatch isolation.

## 5. Resource-Release Flag Must Be Set After Successful Release Only

When a boolean flag signals that a resource was successfully released, only set it inside
the success branch: never unconditionally after a swallowed exception:

```python
# ❌ WRONG: flag set even when close() raised and was swallowed
try:
    resource.close()
except Exception as e:
    logger.error("close failed: %s", e)
released = True  # resource may still be open!

# ✅ CORRECT: flag only on confirmed release
try:
    resource.close()
    released = True
except Exception as e:
    logger.error("close failed: %s", e)
```

Setting the flag unconditionally after a swallowed close exception means downstream
`finally` blocks skip the cleanup path, creating a resource leak.

## 6. Module-Level Logger: Never Define `getLogger` Per-Call

Define the logger once at module level. Never call `logging.getLogger(__name__)` inside a
helper function body, even though the call is cached and thread-safe:

```python
# ❌ WRONG: redundant call on every invocation, especially costly in hot loops
def _process_row(row):
    logger = logging.getLogger(__name__)
    logger.warning("bad row: %s", row)

# ✅ CORRECT: module constant, defined once at import time
logger = logging.getLogger(__name__)

def _process_row(row):
    logger.warning("bad row: %s", row)
```

## 7. Encode In-Place Mutation Contracts in Function Names

When a helper's primary effect is mutating caller-owned collections (rather than returning a
value), encode that contract in the name: e.g. suffix with `_inplace`:

```python
# ❌ UNCLEAR: caller may assume the return value is the complete result
def _match_consumption_to_lots(pool, *args, **kwargs):
    ...  # also mutates pool, carryover_cost, partial_tx_keys

# ✅ CLEAR: mutation is auditable at the call site
def _consume_against_pool_inplace(pool, *args, **kwargs):
    ...  # caller knows pool is being modified
```

This prevents callers from treating the return value as the complete picture and missing
the side effects on the passed-in collections.

## 8. Dict Key Shape Must Match Between Build and Lookup Sites

When building a lookup dict with composite tuple keys, every lookup site must construct
the exact same key shape. A type annotation `dict[str | tuple[str, str], Decimal]` permits
both shapes but does not enforce consistency: a lookup using a plain `str` against a dict
built with `(str, str)` tuple keys will always miss, silently returning the default value
(e.g. zero).

```python
# ❌ BUG: dict built with (tx_key, platform) tuples, looked up with plain string
carryover = {(tx_key, platform): cost}          # build
result = carryover.get(acq.tx_key, Decimal(0))  # lookup always returns 0

# ✅ CORRECT: key shape is consistent
def _has_carryover_for_tx_key(d: dict, tx_key: str) -> bool:
    return any(isinstance(k, tuple) and k[0] == tx_key for k in d)
```

Mitigation: encapsulate key construction in a named helper so build and lookup share one
definition. Avoid union-typed keys (`dict[str | tuple, ...]`) as they create valid-looking
but semantically inconsistent lookups.

## 9. Don't Re-export Private Helpers from Package `__init__.py`

Underscore-prefixed functions are module-internal by convention. Re-exporting them from
`__init__.py` creates pseudo-public API for internals, forces callers to depend on the
package path rather than the actual module, and obscures where the code lives.

```python
# ❌ BAD: crypto_fifo/__init__.py exposes internals
from .parsing import _dedup_by_tx_key, _order_platforms_for_transfers  # private!

# ✅ CORRECT: callers import from the defining submodule directly
from myapp.submodule.parsing import _dedup_by_tx_key
```

Rule: `__init__.py` should only re-export symbols listed in `__all__`. Private helpers
must be imported directly from their defining submodule.

## 10. Pytest Test Method Names Must Start with `test_`

Pytest collects test functions and methods by name prefix only. Methods named after the
behaviour they describe (for example `finds_funding_fee_event_with_timestamp`,
`returns_empty_when_labels_missing`) without a `test_` prefix are silently skipped;
pytest reports `0 collected` and the RED phase never executes, so a GREEN implementation
can pass vacuously or a missing import can go undetected.

```python
# ❌ WRONG: pytest collects zero of these
class TestDerivativesThScanner:
    def finds_funding_fee_event_with_timestamp(self, tmp_path):
        ...

    def returns_empty_when_labels_missing(self):
        ...
```

```python
# ✅ CORRECT: every test method is prefixed
class TestDerivativesThScanner:
    def test_finds_funding_fee_event_with_timestamp(self, tmp_path):
        ...

    def test_returns_empty_when_labels_missing(self):
        ...
```

When transcribing test names from a plan or pseudocode that uses descriptive non-prefixed
names, prefix every method with `test_` at write time. After writing the first batch, run
`uv run pytest <path> --collect-only` (or just `uv run pytest <path> -v`) and confirm the
expected test count appears in the collection line before implementing.

## 11. Build Tabular Test Rows with `csv.DictWriter`, Not Hand-Aligned String Literals

When a test fixture needs a CSV with many columns (the Koinly TH export has 15+ columns),
do not write the rows as inline string literals. Long single-line CSV rows exceed line-length
linters (E501), are hard to modify when a column shifts, and invite column-count drift that
python_guidelines §1 was written to prevent.

```python
# ❌ BRITTLE: long literal, E501 violations, hard to modify
path.write_text(
    "Date,Type,Tag,Sending Wallet,Sent Amount,Sent Currency,Receiving Wallet,Received Amount,Received Currency,Description\n"
    "2025-01-24 20:00:00 UTC,crypto_withdrawal,Funding fee,ByBit,0.08838575,USDT,,,\n"
)
```

```python
# ✅ ROBUST: rows as dicts, header written once, csv handles quoting and alignment
def _write_th_csv(path, rows):
    with path.open("w", newline="") as f:
        f.write("Transaction report 2025\n\n")  # Koinly preamble
        fieldnames = ["Date", "Type", "Tag", "Sending Wallet", "Sent Amount",
                      "Sent Currency", "Receiving Wallet", "Received Amount",
                      "Received Currency", "Description"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
```

DictWriter guarantees every row matches the declared header (extra keys raise, missing
keys are written empty), eliminates alignment-by-hand, and keeps each test row readable as
a dict literal.

## 12. Verify Pipeline Stage Ordering With monkeypatch Spies, Not Full Mocks

When an integration test needs to assert that stage A runs before stage B before stage C in a multi-step pipeline (for example: validate → dedup → split), do not mock the stages themselves: that discards the real integration coverage and only proves the mocks were called in order. Instead, wrap each real stage with a thin monkeypatch spy that records the call order, then delegates to the original function.

```python
# ✅ Spy pattern: real stages run, call order is captured
def test_dedup_runs_after_validation_before_split(monkeypatch):
    call_order = []

    def _spy_validate(name, fn):
        def wrapper(*args, **kwargs):
            call_order.append(name)
            return fn(*args, **kwargs)
        return wrapper

    import tax_reporting.application.crypto_reporting as mod
    from tax_reporting.application.crypto.derivatives_dedup import apply_derivatives_dedup

    monkeypatch.setattr(
        mod, "_validate_capital_entries_have_valid_countries",
        _spy_validate("validate", mod._validate_capital_entries_have_valid_countries),
    )
    monkeypatch.setattr(
        mod, "apply_derivatives_dedup",
        _spy_validate("dedup", apply_derivatives_dedup),
    )
    monkeypatch.setattr(
        mod, "_split_ogr_index",
        _spy_validate("split", mod._split_ogr_index),
    )

    mod.load_koinly_crypto_report(...)  # real call with real fixture

    assert call_order.index("validate") < call_order.index("dedup") < call_order.index("split")
```

**Why spies, not mocks:** A mock replaces the stage with a stub that returns canned data. If a future refactor moves the dedup call to a different module or renames the stage, the mock still "passes" because it never invokes the real code. A spy wraps the real function, so the test fails loudly if the wiring moves or the real stage raises.

**When to use this pattern:**

- The pipeline has three or more stages and the ORDER is a correctness invariant (not just "does each stage run").
- You already have a fixture that exercises the full pipeline end-to-end.
- The stages are module-level functions (or methods on an injectable dependency) that `monkeypatch.setattr` can reach.

**When NOT to use it:**

- The order is enforced by the language (sequential statements in a single function): a unit test of that function already covers it.
- The stages share mutable state that a spy would perturb (spy must be pure passthrough).

**Anti-pattern:** Mocking `apply_derivatives_dedup` with `MagicMock(return_value=[])`. The test asserts the mock was called, but the real dedup never runs. A bug that makes the real dedup raise on the fixture (which would surface as a pipeline failure in production) is invisible to the test.

## 13. Pass Pervasive Configuration as a Typed Value Object, Not via `contextvars` or a Module Cache

When a value like the reporting jurisdiction, tenant, or locale must reach several functions in a single-threaded synchronous pipeline, pass it as an explicit parameter carrying a **typed value object** (a frozen dataclass whose relevant field is required and validated at load). Do not reach for `contextvars.ContextVar` or a module-level cached singleton just because the value feels "pervasive."

```python
# ✅ GOOD - explicit DI of the typed value object
@dataclass(frozen=True)
class TaxJurisdictionConfig:
    country: str          # required, no default; validated fail-fast at config load
    fiscal_year: int
    ...

def write_crypto_supplementary_sheet(
    workbook, crypto_tax_report, tax_jurisdiction: TaxJurisdictionConfig,
) -> None:
    if tax_jurisdiction.country != "PT":
        return  # omit the PT-only reference section
    ...

# single call site already holds the object in scope:
write_crypto_supplementary_sheet(workbook, report, config.tax_jurisdiction)
```

```python
# ❌ WRONG - hidden global state for a value that only threads one or two hops
import contextvars
_CURRENT_JURISDICTION: contextvars.ContextVar[TaxJurisdictionConfig | None] = (
    contextvars.ContextVar("jurisdiction", default=None)
)

def write_crypto_supplementary_sheet(workbook, crypto_tax_report) -> None:
    jurisdiction = _CURRENT_JURISDICTION.get()  # untyped-ish, implicit, None-able
    if jurisdiction is None:                     # a "default to forget" the type cannot catch
        ...
```

**Why a typed value object, not `contextvars`:** The frozen dataclass with a required `country` field makes an unset value *impossible to construct*; validation runs once, fail-fast, at config load, so the parameter TYPE is the guarantee that the value is set. There is no `None` default and no sentinel to misuse. `contextvars` is the recommended tool only for truly cross-cutting context that spans many indifferent layers AND crosses async/thread boundaries (request ID, trace context, current user). For a synchronous CLI where the value threads one or two hops to functions called from a single site, `contextvars` adds hidden global state, loses type-checker/IDE support, and forces every test to set and reset a context (leakage risk between tests) to avoid threading two parameters. ([Python `contextvars` docs](https://docs.python.org/3/library/contextvars.html); if you do use it, the `ContextVar` must be created at module top level, never inside a function.)

**Why not a module-level cache / `functools.lru_cache` accessor:** A `get_jurisdiction()` singleton is hidden mutable global state duplicated from what the `Config` object already carries. It is a testing hazard (tests must reset it) and obscures the dependency at the call site. If the value already lives on a config object loaded at startup, thread that object.

**Choosing the narrowest cohesive type:** Pass the value object the consumer actually needs, not the whole root config. `TaxJurisdictionConfig` (cohesive, carries `.country` plus the flags the consumer uses) is correct; passing the entire `Config` couples the consumer to exchange rates and security settings it does not need, and passing a bare `country: str` discards the cohesion and the type-level presence guarantee.

**When `contextvars` IS the right choice:**

- A web/async workload where the value is request-scoped and must not leak across concurrent tasks.
- The value would otherwise be threaded through many functions that do not otherwise use it (signature pollution across indifferent layers), not just one or two call sites.

**Anti-pattern 1:** Defaulting an optional `country: str | None = None` parameter and falling back to a PT/synthetic value when `None`. A caller that forgets to thread it silently produces PT output on a non-PT run. Make the value object required; let the type checker and the frozen-dataclass contract enforce presence.

**Anti-pattern 2:** Introducing `contextvars` in a batch CLI "for future flexibility" before there is a second async caller. The hidden state and per-test context boilerplate are a net loss over an explicit parameter; add `contextvars` only when the async/pervasiveness need is real.

## 14. Pair `pytest.raises` with `match=` (Ruff PT011)

`pytest.raises(ExceptionType)` with no `match=` argument passes for ANY instance of
that exception type, not just the one the test intends. Ruff's `PT011` rule flags bare
`pytest.raises(...)` for this reason: a test that asserts only the type can stay GREEN
when a completely different code path raises the same exception type, masking the
behaviour the test was supposed to pin.

**Principle:** Family A (Equivalence-class coverage). The bare-type assertion pins only
one cell of the equivalence class "any `ExceptionType` raised anywhere in the body".
The test must pin the specific cell, the message substring unique to the intended
raise site.

Always pair `pytest.raises` with a `match=<regex>` argument whose substring is
produced by the intended raise site (the unknown value passed to the constructor,
the field name in the validation error, the configuration key, etc.):

```python
# WRONG - PT011; passes for any ValueError from anywhere in the body
with pytest.raises(ValueError):
    Treatment("nonsense")

# CORRECT - match pins the constructor call site (the literal value appears
# in Python's default enum error message)
with pytest.raises(ValueError, match="nonsense"):
    Treatment("nonsense")
```

When the raise site produces a domain-specific message (configuration error, validation
error, file processing error), prefer a substring of THAT message over the input value
itself; that anchors the assertion to the intended raise site even when Python's
default error text changes.

Applies to every Python test that uses `pytest.raises`. Add the `match=` argument at
RED time; never defer it as "polish" after GREEN.

## 15. Patch ALL Lookups in a Short-Circuit Disjunction When Asserting "None Fired"

When a test asserts that a code path "does not call" a set of helper lookups, and the
production predicate that selects those lookups is a short-circuit `or` (or `and`) over
two or more of them: for example `is_known = asset in popular_tokens() or
contains_popular_token(asset)`, where the test wants to assert NEITHER fires: you MUST
monkeypatch EVERY lookup in the disjunction, not just the first. Patching only the first
lookup leaves the second (and third, etc.) UNPINNED: the test's "none fired" assertion
can pass only because the first spy short-circuited the `or` before reaching the real
second call, so a future refactor that moves the unpatched lookup to fire unconditionally
(or before the short-circuit) would keep the test GREEN while breaking the avoidance
invariant the test was written to pin.

**Principle:** Family H (Verify the real thing, not the abstraction). The "none of the
lookups fired" assertion is only as strong as the set of lookups the spy actually covers.
An unpatched lookup is a hole in the coverage the assertion cannot see. Compounded by
Family G (Data-loss observability): the regression is silent: no exception, no warning,
just a lookup that runs and a test that still says "0 calls."

```python
# WRONG - only the first lookup is spied; the short-circuit or hides whether
# _contains_popular_token would have fired on the real call path
monkeypatch.setattr(cr, "_get_popular_crypto_tokens", spy_popular)
# _contains_popular_token is UNPATCHED - a future refactor that moves it above
# the short-circuit runs the REAL function and the test still sees popular=0

# CORRECT - patch ALL lookups in the disjunction (plus any sibling predicate
# the code path also consults, e.g. contains_non_latin_characters for is_suspicious)
monkeypatch.setattr(cr, "_get_popular_crypto_tokens", spy_popular)
monkeypatch.setattr(cr, "_contains_popular_token", spy_contains_popular)
monkeypatch.setattr(cr, "contains_non_latin_characters", spy_non_latin)
assert call_counts == {"popular": 0, "contains_popular": 0, "non_latin": 0}
```

**How to enumerate the full set:** Read the production predicate literally and list
every function call on its RHS. A short-circuit `a or b or c` has three; a
`is_known_token` defined as `asset in popular() or contains_popular(asset)` has two.
If the guarded block ALSO calls an independent predicate (for example a separate
`is_suspicious = contains_non_latin_characters(asset)` consulted in the same block),
patch that too when the invariant is "this whole block did not run."

**Distinguishing from rule #12 (pipeline-stage ordering spies):** #12 patches real
stages to assert ORDERING (A before B before C) while still running them; the spies
wrap and delegate so the real stages execute. This rule patches lookups to assert
NON-INVOCATION (zero calls each); the spies replace and do NOT delegate, because the
invariant is "the avoidance path fired, so the lookups were never reached." #12 is for
"did the right stages run in the right order"; this rule is for "did the short-circuit
prevent the lookups from running at all."

Applies to any "lookup avoidance" or "short-circuit gate" test where the production
predicate is a compound boolean over multiple helper calls.

## 16. In a Script's `--selftest`, Patch `sys.modules[__name__]`, Not `import <module>`

When a Python file runs both as a program and as its own test suite (a `--selftest`
mode invoked as `python3 my_tool.py --selftest`), the module under test is registered
under the key `__main__`, NOT under its filename. A test inside that file that wants to
monkeypatch a module-level function or attribute the production code looks up by name
must patch the live module via `sys.modules[__name__]`. Patching `import my_tool as
self_mod` and then `self_mod.<attr> = ...` creates a SECOND module instance (`my_tool`
distinct from `__main__`); the production code reads the attribute off `__main__` while
the test wrote it onto `my_tool`, so the patch is invisible and the test asserts against
unpatched behavior.

```python
# my_tool.py run as: python3 my_tool.py --selftest

def on_disk_generation(path):           # the function production code calls by name
    ...

def publish_with_recheck(path):
    g = on_disk_generation(path)        # looked up on the live module (__main__)
    ...

# WRONG when run as a script: `import my_tool` loads my_tool a SECOND time;
# patching my_tool.on_disk_generation does not affect publish_with_recheck,
# which resolves on_disk_generation on __main__ at call time
import my_tool as self_mod              # second instance - patch is invisible
self_mod.on_disk_generation = lambda p: 99
assert publish_with_recheck(path) == 99 # FAILS or passes for the wrong reason

# CORRECT: patch the live module the script actually runs as
import sys
sys.modules[__name__].on_disk_generation = lambda p: 99
assert publish_with_recheck(path) == 99
```

**Principle:** Family H (Verify the real thing, not the abstraction). The test must
mutate the exact module object the production code resolves names against, or it is
testing a different module than the one that will run.

**Trigger shape:** the file has an `if __name__ == "__main__":` dispatch with a
`--selftest` flag, AND a self-test function needs to monkeypatch a module-level name
that the same file's production code calls by its bare name. This is common in
single-file CLI tools, scripts with registry-based self-tests, and any module that is
both importable and directly executable.

**When `import <module>` IS correct:** when the test and production code are in
different files (the test imports the module under test normally), there is only one
instance and a plain `import` patch works. The double-instance trap is specific to
self-tests defined inside the file under test and executed as `__main__`.

## 17. A Defaulted Dataclass Field Must Come After Every Non-Defaulted Field

Python's `@dataclass` generates `__init__` from the declared field order, and Python
itself forbids a parameter with a default from preceding a parameter without one. So
a field declared `field: T = default` MUST appear after every field declared
`field: T` (no default), or class definition raises
`TypeError: non-default argument(s) follow default argument(s)` at import time.

```python
from dataclasses import dataclass

@dataclass
class Key:
    tx_id: str | None = None      # defaulted
    composite: bytes              # NON-defaulted - placed AFTER a defaulted field
    # -> TypeError: non-default argument(s) follow default argument(s)

# CORRECT: defaulted fields last, in dependency order
@dataclass
class Key:
    composite: bytes              # required fields first
    tx_id: str | None = None      # defaulted fields last
    event_id: str | None = None   # additional defaulted fields keep coming last
```

**Principle:** Family C (Representation / mechanical contract enforced by the
language), reinforced by Family H (the import-time `TypeError` is the real signal,
not a per-call runtime error). Adding an optional defaulted field to an existing
dataclass whose later fields are required is the load-bearing case: the new field
cannot be inserted in "logical" position mid-class; it must be appended after the
last required field.

**Trigger shape:** a task adds an optional field (`... : T | None = None`) to a
`@dataclass` that already has at least one non-defaulted field, and the natural
placement (grouping it with related fields) would put it before a required field.
Append defaulted fields at the end of the class; if related fields must stay
adjacent, group them via comments, not by reordering past a required field.

**Field ordering does not affect keyword call sites.** When every construction site
passes arguments by keyword (`Key(composite=..., tx_id=...)`), appending a defaulted
field at the end is source- and behavior-compatible: no call site needs editing. The
ordering constraint is therefore also the lowest-impact amendment.

## 18. Avoid RST Pluralization Escapes in Docstrings; Rephrase Instead

In a docstring, do not write a backslash-space RST pluralization escape such as
`:attr:`leg`\ s` to pluralize an inline `literal`/`attr`/`class` role target. The
trailing `\ s` is an inline markup ambiguity workaround that CPython's docstring
parser flags as a `SyntaxWarning` under Python 3.14 (and may warn on later
versions). The warning fires at import time and pollutes test output.

```python
# WRONG - emits SyntaxWarning under Python 3.14
"""Each event holds one or more :attr:`leg`\ s (token movements)."""

# CORRECT - rephrased as plain prose, no markup ambiguity
"""Each event holds one or more legs (token movements).

Each leg is one token movement within the parent transaction.
"""
```

**Principle:** Family C (Representation / mechanical contract), reinforced by
Family H (the import-time `SyntaxWarning` is the real signal). When an inline
RST role cannot be pluralized without an escape, drop the role and use plain
prose for the pluralized noun; keep the role for the singular cross-reference
only. If a docstring truly needs pluralized inline literals, use a raw string
(`r"""..."""`) or rephrase.

**Trigger shape:** a docstring references a code object inline with an RST role
(`:attr:`, `:class:`, `:meth:`, `` `x` ``) and the surrounding prose needs the
plural form of that noun. Do not append `\ s`; rephrase the sentence so the
plural noun is plain text.

## 19. Ruff PLR0913 Counts Defaulted Parameters in max-args

Ruff's `PLR0913` (too many arguments) counts every parameter in the signature,
including ones with default values. When a reviewer (or your own estimate)
claims that removing or swapping one parameter "drops the count below the
threshold", verify arithmetically with defaults included, or empirically with
`ruff check --select PLR0913 <file>`, before restructuring the code.

**Principle:** Family C (Representation / mechanical contract). The lint rule's
counting rule is part of its contract; reasoning about it as if defaults were
free produces wrong refactor plans.

**Trigger shape:** a refactor is justified by a parameter-count claim ("this
swap gets us to N args"). Recount with defaults included before acting; if the
literal claim is wrong, satisfy the intent (fewer params, no new `noqa`) by
another route, such as splitting the function.

## 20. Render Decimal in User-Facing Text With `:f`, Never Bare Interpolation

When a `Decimal` value reaches text a human reads (report cell, CSV field,
markdown table, log line), format it with an explicit `:f` spec (or quantize
first). Bare f-string interpolation passes an empty format spec, which falls
back to `str()`, and `str()` switches to scientific notation once the adjusted
exponent drops below -6: `str(Decimal("0.00000001"))` returns `"1E-8"`. Small
tolerances, rates, and per-unit fees are exactly the values that trip it.

```python
# WRONG - renders "tolerance 1E-8"
f"tolerance {tolerance}"
# CORRECT - renders "tolerance 0.00000001"
f"tolerance {tolerance:f}"
```

**Principle:** Family C (Representation / mechanical contract). The value is
arithmetically correct but representationally wrong, and the failure is silent:
nothing raises, and value-comparing tests still pass because they compare the
Decimal, not the rendered cell.

**Trigger shape:** an f-string interpolating a raw `Decimal` into any
user-facing string, most often a tolerance or rate with more than six decimal
places.

## 21. Every Unbounded Python Loop Needs a Hard Ceiling; Every Test Run Needs a Timeout

An unbounded `while True` in batch/pagination code is a machine-killer waiting for the refactor that removes its implicit bound. Real incident (2026-08, tax-reporting, lesson #138): switching a pagination drain from positional slicing to identity-based dedup silently removed the `max_rows` termination guarantee; test fixtures whose rows lacked identity fields collapsed every row to one key, the drain looped forever, and each iteration emitted a `WARNING` that pytest's log capture accumulated until the process exceeded 20 GB and the host rebooted. Updating the Python version would not have helped; the failure was algorithmic.

Rules:

- Production: every `while True` / cursor-based loop must carry an explicit hard ceiling (max iterations or max accumulated items) AND a no-progress guard (zero new items on an iteration -> log at warning+ naming the potential data loss and stop). A refactor that changes the loop's dedup/advance strategy must re-verify the termination proof, not just the happy path (the old bound often does not carry over).
- Tests: enable a per-test wall-clock timeout (`pytest-timeout`, `timeout = <generous multiple of suite runtime>` in `pyproject.toml`) so a runaway test dies in seconds instead of eating the host. A timeout failure is a bug in the loop, never something to raise, disable, or override.
- Fixtures: synthetic rows standing in for external API/report data must carry the fields the production code branches on (identity fields, status/error flags, pagination keys), not just the fields the test asserts on; skinny fixtures make "safe" strategies collapse exactly when tested.
- On macOS, `ulimit -v` is not enforced, so there is no shell-level memory cap; the timeout plus the loop ceilings ARE the memory guard. (Optional extra belt: a watchdog wrapper that polls the test process RSS and SIGKILLs above a cap.) A polled RSS guard can miss an above-cap window shorter than one poll interval, so a memory-boundedness witness must carry its own in-process peak assertion (for example `tracemalloc`), never relying on the guard kill as the discriminator (2026-11-30: a 1.17 GiB peak completed un-killed under a 1 s poll).

## 22. Monkeypatched module attributes are invisible to from-import consumers

When a test monkeypatches a module-level object (`monkeypatch.setattr(module, "NAME", replacement)`),
only code that reads the attribute THROUGH the module (`import module; module.NAME`) sees the patch.
A consumer that imported the name at load time (`from module import NAME`) keeps the original
object bound in its own namespace. This bites dict/vocabulary seams: a builder iterating a patched
vocabulary dict must read it via the owning module, and tests that inject colliding fixtures must
patch the OWNING module (patching the consumer's from-import has no effect). Symptom: a test
monkeypatch "works" in one consumer and silently no-ops in another.

## 23. str.strip/lstrip/rstrip take a character set, not a substring

`s.strip("at ")` does not remove the suffix `"at "`; it removes any trailing
characters that appear in the set `{a, t, space}`, so `"reset"` becomes
`"rese"`. For suffix/prefix removal use slicing (`s[:-len(suf)]`) or
`str.removesuffix(suf)` / `str.removeprefix(suf)` (3.9+). Treat any
`strip`-family call whose argument has more than one distinct character, or
whose argument visually resembles a word, as a probable set-vs-substring bug.

## 24. Replace hand-rolled stderr capture with `contextlib.redirect_stderr`

When a test or selftest needs to capture what a function writes to stderr,
write `with contextlib.redirect_stderr(buf):` and read `buf.getvalue()` after
the block. Do not hand-roll the `StringIO` + save/assign/try/finally restore
dance: it is 4-6 lines per site, easy to get wrong under early exits, and
multiplied across a dozen capture sites it hides the actual assertion in
boilerplate. Same for stdout via `contextlib.redirect_stdout`. When the same
module has many capture sites, hoist `import contextlib` and `import io` to
module level instead of function-local imports, and drop alias imports
(`import io as _io`) that only one style of the old pattern needed. Gate to
check: grep for `sys.stderr =` assignments in test code; each one is a site
waiting to become `redirect_stderr`.

## 25. Selftest guards must raise explicitly and reject whitespace-only parts

A selftest guard written as a bare `assert` is stripped under `python -O`,
so the exact invariant it protects silently stops being checked in optimized
runs. Write invariant guards as explicit `if not <invariant>: raise
AssertionError(<context suffix>)` instead of `assert <invariant>, <suffix>`.
Pair this with content checks: a "non-empty" check like
`all(parts)` admits whitespace-only parts and then passes vacuously; use
`all(p.strip() for p in parts)` when emptiness means "no meaningful content".
Gate to check: grep test and selftest code for bare `assert` used as a
data-invariant guard (not a simple expected-value check); each hit is a guard
that dies under `-O`.

## 26. Sentinel-file checks must use `Path.is_file()`, not `Path.exists()`

A filesystem marker whose presence means "this state was reached" (a fired
marker, a throttle latch, a run-once flag) must be tested with
`Path.is_file()` (or `os.path.isfile`), not `Path.exists()`. `exists()` is
also satisfied by a directory at the marker path, so a fixture that plants a
directory where the marker would be written (to make a best-effort marker
write fail) is misread as "marker already present", and the guard silently
skips the action the marker exists to throttle. Rule: for any sentinel whose
semantics are "a file was created here", test regular-file-ness; `exists()`
is correct only when ANY filesystem entry at the path carries the same
meaning. Gate to check: grep marker/sentinel reads for `.exists()`; each hit
on a create-a-file latch is a latent directory-at-path false positive.

## 27. Git-history tests must prove the setup changed history, not just run the command

A test fixture that prepares state via a history-mutating git command (rebase,
amend, cherry-pick, filter-branch) can silently no-op: rebasing a branch onto
the commit it was already based on rewrites nothing, so a later assertion on
the "new" commit identity compares the branch against itself. Build fixtures
against a base that actually differs (rebase onto a NEWER base commit, amend
after a content change), and where cheap, assert the mutation itself (old
identity is no longer HEAD) so a no-op setup fails loudly at arrange time,
not as a confusing assertion mismatch at act time. Gate to check: grep test
fixtures for `git rebase`/`git commit --amend` and confirm each targets a
base or pre-state distinct from the current one.

## 28. Fixture repos driven by subprocess git must disable host git config

A test fixture that runs `git` as a subprocess inside a freshly `git init`-ed
temp repo still inherits the HOST's global and system config: a developer's
`commit.gpgsign`, `core.hooksPath`, or a global init template can make every
fixture commit fail (no signing key in CI) or execute arbitrary host hooks,
and the failure reproduces only on that one machine. Build the subprocess
environment explicitly per fixture: start from `dict(os.environ)`, then set
`GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_SYSTEM=/dev/null` (repo-local
`git config` calls in the fixture supply identity and any needed settings),
and pass it as `env=` to EVERY git subprocess call in setup and helpers.
Gate to check: grep test fixtures for `subprocess...git` and confirm each
call site passes an env that nulls both config sources.

## 29. Fenced Python examples in docs must be syntactically valid

IDE and linter inspections run over Python code fences in Markdown, so a
snippet that is "obviously illustrative" still surfaces as real diagnostics
(`Formal parameter name expected`, `return` outside function) on every file
open. Keep every fence compilable:

- For elided parameter lists use `*args, **kwargs`, never a bare `...` in
  the signature (a `...` body/expression is fine).
- Wrap statement fragments that use `return`/`continue` in a minimal
  enclosing `def`/`for` so the control-flow keywords are in legal positions.
- Prefer `Optional[X]` over `X | None` in annotations when the repo or its
  editors may run a Python before 3.10, even with
  `from __future__ import annotations`.

Gate to check: compile each ```python fence of the touched Markdown
(`compile(block, path, "exec")`) before committing doc edits.

## 30. Live-Mutation Probes Must Defeat the Bytecode Cache

When a verification step mutates Python source on disk (scripted string
replacement of a guard, rerun, expect a named test to fail), a stale
`__pycache__` entry can execute in place of the mutated file: the cache
validates against source size and mtime, and a same-size in-place
replacement can leave both matching, so the interpreter silently runs the
old bytecode and the probe "passes" with the mutation never executed.

- Run every probe interpreter with `PYTHONDONTWRITEBYTECODE=1` (or
  `python3 -B`) and delete the mutated module's `__pycache__` before each
  probe run.
- Treat a surprising pass as suspect: clear the cache and re-run before
  crediting or dismissing the mutation. A probe that passed under an
  unverified cache is not evidence.

Witness: during a review-address round's mutation probes on a runtime
script, an earlier probe cycle reported a false pass; after clearing the
package's `__pycache__` and re-running with `PYTHONDONTWRITEBYTECODE=1`,
every probe reproduced its expected failure cleanly.

## 31. Filtering build_opener's Handlers List Never Disables urllib Redirects

When a probe or client must NOT follow redirects (credential-bearing requests,
SSRF guards), do not remove `HTTPRedirectHandler` from a `build_opener()`
result's `.handlers` list: `OpenerDirector.add_handler` copies each handler's
`<protocol>_open` / `http_error_<code>` bound methods into per-directive
registries at construction time, and the dispatcher walks those registries,
not the `.handlers` list. The filtered opener still follows redirects,
silently.

- Primary idiom: pass an `HTTPRedirectHandler` subclass whose
  `redirect_request` returns `None` to `build_opener()`; `build_opener`
  drops its default redirect handler in favor of the subclass
  automatically, so any 3xx raises `HTTPError` instead of being followed,
  and the caller decides how to fail.
- Alternative (only when the handler set must be controlled directly):
  assemble the opener explicitly from the default handler set minus the
  redirect handler. That assembly MUST include `ProxyHandler()` (the
  no-argument form carries the ambient proxy configuration); omitting it
  silently bypasses host proxies and the client fails open to unknown in
  proxied environments. At minimum carry `HTTPErrorProcessor`,
  `HTTPSHandler` when available, `HTTPDefaultErrorHandler`, and
  `ProxyHandler()`; any 3xx then raises `HTTPError` instead of being
  followed.
- Pin the behavior with a loopback test: a local server answers 302, and the
  test asserts the redirect target received zero requests and the call
  surfaced the 3xx (or its documented fail-open equivalent) rather than the
  followed response.

Witness: during a review round on an authenticated quota probe, a proposed
fix filtered the handlers list of a `build_opener()` result; design
inspection caught that redirect methods stay registered in the directive
registries. The r1 fix landed handler-by-handler explicit assembly
(7b0cc48f) with the loopback-302 test asserting the redirect target was
never contacted; the r2 simplification fold then swapped the assembly for
the subclass idiom, `build_opener(_NoRedirectHandler())` (9191cb17), which
is the shipped form and the reason explicit assembly is documented here as
the alternative, not the primary.

## 32. Pin Ambient Proxy Config Via getproxies For Transport Tests

When a transport test must be hermetic against the host's proxy environment
(a loopback witness, a no-redirect opener, a direct-connection assertion),
pinning environment variables per invocation (`no_proxy="*"`, cleared
`http_proxy`) does not control the actual input: `ProxyHandler` calls
`getproxies()` once at opener construction and caches the resulting mapping,
so a proxy discovered while the environment was unpinned (for example a
module-level opener built at import) survives any later env pin.

- Patch the configuration source, not the environment:
  `mock.patch.object(urllib.request, "getproxies", lambda: {})`, and
  construct the object under test inside the patch scope (a nested `with`
  that rebuilds the opener while `getproxies` is patched). A module-level
  opener must be rebuilt under the patch; the import-time instance already
  snapshotted the ambient mapping.
- `mock.patch.object` evaluates its value argument before the patch is
  entered, so a factory call passed as an argument still runs under the
  ambient environment. Call the factory inside the `with` block instead.
- Run the witness once under a hostile env (`http_proxy=http://127.0.0.1:9`
  with `no_proxy` cleared) to prove the pin holds, not just under a clean
  env.

Witness: the loopback-302 redirect witness from #31 initially inherited the
ambient proxy mapping on hosts with a configured proxy; the review fold
pinned `getproxies` and rebuilt the no-redirect opener inside the patch,
verified green under a hostile proxy env.

## 33. Witness Response Closure With ResourceWarning Escalation

When a transport test must pin that an HTTP response object (an `HTTPError`
body, an `urlopen` response) is closed on every path, a return-value assert
cannot see closure: closing produces no observable result on the call's
normal channel. Escalate the warning channel and record unraisables. Wrap the
client call in `warnings.catch_warnings()`, call `warnings.simplefilter("error",
ResourceWarning)` inside the context, and run `gc.collect()` inside the same
context before leaving it. The escalation alone is vacuous when the warning is
raised inside a destructor: a warning-as-error raised during `__del__`
finalization becomes an unraisable that never propagates to the `gc.collect()`
call site, so the witness passes while the bug survives (mutation-verified on
CPython 3.14, where an unclosed `HTTPError` body is tempfile-backed and the
warning surfaces as "Implicitly cleaning up <HTTPError ...>" through the
tempfile closer's `__del__`). So also capture `sys.unraisablehook` before the
context, set a list-appending recorder inside it across BOTH the client call
and the forced collect, restore the original hook in one `finally`, and after
the context assert no recorded unraisable has `exc_type is ResourceWarning`.

- CPython usually closes a response when its last reference drops, but
  reference cycles defer finalization to the collector; the forced collect
  inside the context pulls that finalization into the escalation window.
- Keep the escalation and the recorder scoped to the wrapped call plus
  collect, not module-wide, so unrelated `ResourceWarning`s elsewhere in the
  suite stay unaffected.
- Name the witness test in a comment at the `close()` site it pins; a prose
  claim like "the suite witnesses this" is unverifiable at the code site.

Witness: an r4 review of a no-redirect quota probe flagged the transport's
bare `exc.close()` comment ("witnessed by the suite") as unverifiable; the
redirect test escalated `ResourceWarning` to error around the probe call with
a forced collect, and the `close()` site now names that test. A later
mutation check deleted that `close()` on CPython 3.14 and the
escalation-only witness stayed green (the warning died as an unraisable);
adding the unraisablehook recorder made the same mutation fail with the
recorded "Implicitly cleaning up" unraisable.

## 34. Expand Module Default Paths at Import Because pathlib Never Expands a Tilde

A `pathlib.Path` constructed from a string starting with `~` is a RELATIVE
path whose first component is a directory literally named `~`; nothing in
pathlib expands it. A module-level default such as
`DEFAULT_DIR = Path("~/.cache/app")` therefore makes every consumer that
omits an explicit path create and read `./~/.cache/app` under the process
cwd.

- Call `os.path.expanduser()` (or `Path.expanduser()`) at the single
  definition site (module import) so every consumer inherits an absolute
  path; do not scatter expansion across call sites.
- Pin the defaults with a unit test asserting `is_absolute()`; a string
  check for a leading `~` misses defaults that are relative without a
  tilde.
- The same blind spot applies to `$VAR`: pathlib does not expand
  environment variables either; use `os.path.expandvars()` when that is
  intended.

Witness: a runtime watcher module defaulted its scheduler job directory to
a literal `~` path. A smoke test that omitted the fixture directory fell
through to the default, wrote the job file under `./~/...` inside the repo,
and exposed that a real default-path arm on a host would have failed the
same way. The fix expands the defaults at import and a test pins them
absolute.

## 35. A `.get` Default Rescues Only an Absent Key, Never a Present Null

`d.get(key, default)` returns the stored value whenever the key exists, so
an optional document field explicitly set to `null` yields `None`, not the
default. Code that relies on the fallback to normalize a container
(`doc.get("items", {})`) then crashes far from the load site
(`AttributeError: 'NoneType' object has no attribute ...`) when a document
carries the key with a null value.

- Treat "absent" and "present but null" as different inputs: absent is
  legal, present non-mapping is refused at load time with a named error
  (`if "items" in doc and not isinstance(doc["items"], dict): raise
  ValueError(...)`).
- Validate the shape where the document is loaded, so the failure surfaces
  at the boundary instead of deep inside a consumer iterating `.items()`.
- The same blind spot covers `setdefault` and `value or {}` chains that
  paper over falsy values; neither distinguishes null from absent.

Witness: a plan-runtime manifest loader validated only two top-level keys
and consumed an optional mapping later via `.get(name, {}).items()` in an
archive gate; a manifest carrying the key with a `null` value passed
loading and crashed the gate with `AttributeError` on `None.items()`. The
fix added an explicit mapping check at load time while keeping the absent
key legal, preserving the `.get` consumer idiom.

## 36. Register a Spec-Loaded Module in `sys.modules` Before `exec_module`

Loading a script by path (`importlib.util.spec_from_file_location` +
`module_from_spec` + `exec_module`) fails at import time on modern Python
(3.14 observed) when the loaded module defines `@dataclass` classes:
dataclass introspection resolves the class's module via
`sys.modules[cls.__module__]`, which is `None` for a module that was never
registered, raising `AttributeError: 'NoneType' object has no attribute
'__dict__'` from inside `dataclasses.py`.

- Register the module object under the spec's name BEFORE executing:
  `mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] =
  mod; spec.loader.exec_module(mod)`.
- `importlib.reload()` does not work on such modules either ("spec not
  found"): to re-execute changed source, load a FRESH module under a new
  spec/name instead of reloading the old object.
- The same registration is what makes `pickle`, dataclass forward
  references, and introspection helpers work for path-loaded modules; a
  probe that patches a file and re-executes it needs the fresh-load shape,
  not a reload.

Witness: an authoring-time probe loaded a validator script by path; the
first `exec_module` raised the `dataclasses` `AttributeError` until the
module was registered in `sys.modules`, and a mid-probe source patch
crashed again on `importlib.reload` until replaced by a fresh spec load.

## 37. Redirect-Based CLI Capture Does Not Intercept SystemExit; Catch It When Asserting Argparse Exits
A test helper that wraps a CLI entry point in `contextlib.redirect_stdout`/`redirect_stderr` captures the streams but lets exceptions propagate: `argparse` signals usage errors (`parser.error`, unknown arguments) by raising `SystemExit(2)`, which tears straight through the helper and crashes the calling test instead of yielding a return code to assert. A fixture arm that expects a clean rc comparison then dies with an unhandled `SystemExit` and the suite reports a crash, not a failed assertion.
- Wrap invocations whose exit status is asserted in `try: rc = main(argv) / except SystemExit as exc: rc = exc.code` (a small local helper per test family is enough; keep stream redirection inside it).
- The same applies to `raise SystemExit(...)`-style entry points generally: any `main()` that ends with `raise SystemExit(main())` returns fine for rc 0 but raises for non-zero paths.
- Assert on the captured code AND the redirected stderr text; the code alone cannot distinguish "argparse refused the arguments" from "the command ran and failed".

Witness: a selftest arm drove `main(["--pre-round", plan])` through a redirect-only capture helper; today's argparse rejected the unknown option by raising `SystemExit(2)` through the helper, so the planned RED expectation ("four cleanly failing arm checks") was unreachable and a literal implementation would have crashed the selftest; the fold prescribed the SystemExit-capturing wrapper before the mode existed.

## 38. A `load_tests` Hook Must Build Its Suite Explicitly, Not Re-Enter the Loader

- **Trigger:** a module-level `load_tests(loader, tests, pattern)` hook in a unittest file that wants different selections for discovery (pattern set) versus the default run (pattern unset).
- **Rule:** in each branch, load the wanted test cases explicitly (`loader.loadTestsFromTestCase(X)` composed into a `unittest.TestSuite`) or derive from the `tests` argument as given. Never call `loader.loadTestsFromModule(sys.modules[__name__])` inside the hook: `loadTestsFromModule` re-invokes the module's `load_tests` hook, and the re-entrant call runs with `pattern` unset, so a pattern-aware branch silently collapses to the default selection (the exact flip the hook exists to prevent) or recurses.
- **Why:** the hook is invoked BY the loader for the module; re-entering the loader for the same module re-runs the hook rather than enumerating test cases directly, so the branch's own condition is what changes, not the test set.
- **Witness:** a two-arm suite (a fixture arm plus a real-tree arm) needed "discovery loads both arms, default run loads fixture only." The first implementation's pattern branch called `loadTestsFromModule`, and discovery reported 14 (the fixture arm) instead of 15: the re-entrant call re-ran the hook with `pattern=None`, returning the fixture-only suite. Rewriting both branches as explicit per-case loads fixed it in one pass.

## 39. Do Not Shadow unittest's Internal TestCase Attribute Names

- **Trigger:** naming a helper or attribute inside a `unittest.TestCase` subclass; generic names like `_outcome`, `_result`, or `_errors` are the collisions.
- **Rule:** `unittest.TestCase` reserves internal attributes (`_outcome`, `_outcomeForcedErrors`, and siblings), and their types change across Python versions (3.11+ wraps the teardown state in a private class). Assigning over one of them fails far from the cause (`TypeError: '_Outcome' object is not callable`). Give test helpers distinctive names (`_outcome_line`, not `_outcome`).
- **Witness:** a selftest helper named `_outcome` (asserting a script's final `OUTCOME:` line) collided with the internal attribute on Python 3.11 and broke the suite with the `'_Outcome' object is not callable` error; renaming the helper to `_outcome_line` fixed it with no unittest API change.

## 40. Repo-Local Scripts Run Without `python3 -I`

- **Trigger:** running a repo-local script that imports sibling modules while an environment directive says to run Python that reads untrusted files with `-I`.
- **Rule:** `-I` also removes the script's own directory from `sys.path`, so a trusted repo-local script doing plain sibling imports fails with `ModuleNotFoundError` before its own code runs. Apply `-I` only to untrusted content; run the repository's own trusted scripts with plain `python3` (`-E -s` when only environment and user-site isolation is wanted).
- **Why:** isolated mode bundles env-ignore, user-site-ignore, and the safe-path strip of the script directory; that entry is the load mechanism for flat sibling-import layouts, so stripping it is the feature, not a quirk.
- **Witness:** `python3 -I scripts/execute_plan_runtime.py` failed with `ModuleNotFoundError: No module named 'runtime_capabilities'` (a sibling of the script's directory); re-running without `-I` worked unchanged in the same shell.

## 41. Validate Numeric Values Against Their Target Representation

This adds the missing Python-specific home for numeric representability: existing clauses cover library and test idioms, but none checks whether a value fits the operation that consumes it.

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

Python numeric types and `math.isfinite()` do not prove a value is safe for downstream arithmetic or conversion. An oversized integer can overflow during float conversion, and a finite epoch can exceed the platform's datetime range. Before using external or persisted numbers in comparisons, ordering, arithmetic, or datetime conversion, validate the value against the actual operation's supported range and catch its conversion errors. For epoch values, exercise the real platform conversion (such as `datetime.fromtimestamp`) before using them for freshness or ordering decisions.

## 42. Preserve Timezone Transitions for Future Local Occurrences

Existing #41 covers numeric representability, and lesson #255 covers reading time-varying values at use time; neither preserves transition rules for future local occurrences.

When computing a future local calendar occurrence, use a transition-aware `ZoneInfo` loaded from the system's IANA timezone data. Do not treat the `tzinfo` returned by `datetime.now().astimezone()` or `datetime.fromtimestamp(...).astimezone()` as the zone rule: Python may return a fixed-offset timezone for that instant, which cannot distinguish repeated daylight-saving minutes or model a future offset change. Use the same transition-aware zone to construct candidates and verify the next occurrence. If the system timezone rules cannot be loaded, fail closed when uniqueness depends on them.

## 43. Decode Free-Form Subprocess Output with `errors="replace"`

A `subprocess.run(..., text=True)` on output you do not control (commit subjects, log lines, user-authored file content surfaced by a VCS command) uses strict UTF-8 decoding and raises `UnicodeDecodeError` (a `ValueError` most error handlers do not catch) on any non-UTF-8 byte. Capture `bytes` and decode explicitly with `errors="replace"` when the text is advisory input to checks, warnings, or logs, so a malformed byte degrades one line instead of crashing the caller. Reserve strict decoding for output whose byte-identity is load-bearing.

## 44. Compare Module Versions in Separate Processes, Not Re-Imports

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

The import cache is keyed on the module name, not the file: re-importing under the same name returns the cached `sys.modules` entry even after `sys.path` surgery. A probe that imports a module, swaps the file or path, and imports again silently compares the first version against itself and reports the versions identical. Run each version in its own subprocess (a fresh interpreter per version), or reason from the diff directly.

**Why:** witnessed 2026-11-26 (a verification pass over a behavioral rewrite): an in-process comparison of the old and new module's parse behavior returned the cached first import; the worker caught the cached result and completed the comparison with per-version subprocesses instead.

## 45. Classify stdlib Modules by Three Provenance Legs, Not the Name Set Alone

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

A tool that classifies imported modules as stdlib versus third-party to gate a probe, allowlist, or scan (import probes, dependency audits, module enumeration, import-linter configuration) treats a module as stdlib only when at least one of three legs holds: its name is in `sys.stdlib_module_names`, its name is in `sys.builtin_module_names`, or its resolved `__file__` lies beneath the running interpreter's stdlib directory (`dirname(realpath(os.__file__))`). Never ship the name-set legs alone: distribution builds of CPython ship real stdlib-directory modules that `sys.stdlib_module_names` omits, so a name-set-only classifier misfiles genuine stdlib modules as third-party on exactly those machines. Before trusting a green probe, preview it in a clean environment on every interpreter the tool supports, not only the authoring virtualenv.

**Why:** witnessed 2026-10-21 (a deployment verifier's import probe): under a Homebrew CPython 3.15 distribution build, `unittest` imports a genuine stdlib-directory module absent from `sys.stdlib_module_names`; the name-set-only assertion produced 10 probe failures on a clean home until the directory-provenance leg was added.

## 46. Context-Manager `__del__` Guards Are Non-Aborting; Force Finalization Inside the Hook Window

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25) cross Family B (error-policy propagation).

Python evaluates a context-manager factory call before `__enter__`, so no `with`-compatible factory can raise synchronously on a bare call (`fn(...)` without `with`). A `__del__` guard on an un-entered wrapper raises through `sys.unraisablehook` at collection time: it prints to stderr, cannot abort execution, leaves exit status unchanged, and lets writes outside the `with`-block run unprotected. Document that stderr-only contract honestly (never claim fail-closed or "no write happened"), or accept a callable so the guard executes the body synchronously.

When testing that an entered or failed-enter wrapper does not trigger the `__del__` error, keeping the object bound in a local variable delays `__del__` past `monkeypatch` teardown and makes the test pass even if the guard flag is deleted. Pre-flush with `gc.collect()` before installing the `sys.unraisablehook` spy, take `ref = weakref.ref(obj)`, explicitly `del obj`, run `gc.collect()`, assert `ref() is None`, and check signature-filtered captures inside the window.

**Why:** witnessed 2026-12-02 (review r1 of a lock context-manager guard): the initial error message claimed no write happened while an empirical repro exited 0 after an unlocked write, and the negative discard test stayed green with the entered flag deleted until `weakref.ref` plus `del` and `gc.collect()` bound finalization inside the hook window.

## 47. Keep a Wrapper Context Manager Bound Across Post-`with` Release Assertions

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

When a test verifies that a wrapper context manager's `__exit__` delegates cleanup to an inner `@contextmanager` generator or resource, passing the factory call as an unnamed temporary (`with make_wrapper(...):`) masks a broken `__exit__`. At `with`-exit, CPython immediately drops the temporary's refcount to zero and runs `gen.close()` and its `finally:` block even when `__exit__` returns `None` or `False` without calling `self._inner.__exit__`. Bind `manager = make_wrapper(...)` before `with manager:` and keep `manager` strongly referenced past the post-`with` release and re-acquisition assertions (for example `assert manager is not None` at the end) so only `__exit__` delegation can release the resource before those checks run.

**Why:** witnessed 2026-12-02 (review r2 mutation probe on a lock context-manager wrapper): mutating `__exit__` to `return None` or `return False` left all 16 tests passing because both release tests used an unnamed temporary; binding `manager` across the assertions made the mutant fail immediately on held lock state and re-acquisition timeout.

## 48. Subclass `AbstractContextManager` (or Use a `Protocol`) When Annotating a Context-Manager Factory

**Principle:** Family C (representation and mechanical contract; see `coding_guidelines.md` #20).

`contextlib.AbstractContextManager` is a nominal ABC, not a structural `Protocol`. When narrowing a public factory's return annotation from a private wrapper class to `AbstractContextManager[T]`, declare `class _Wrapper(AbstractContextManager[T]):` (or annotate with a structural `Protocol`); returning a non-subclass wrapper passes runtime `with`-protocol tests while failing strict static type checkers on a return-type mismatch.

**Why:** witnessed 2026-12-02 (review r2 after an r1 return-annotation fold): changing a lock factory's return type from its private wrapper class to `AbstractContextManager[Path]` without subclassing it introduced a nominal-ABC mismatch invisible to runtime tests.

## 49. Pin Non-Repo Subprocess Git Fixtures With a Child Cwd and Resolved Strict-Ancestor Ceiling

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

`GIT_CEILING_DIRECTORIES` stops Git's upward `.git` discovery only at strict ancestors of `cwd` (never at `cwd` itself) and compares canonical paths (symlinked temp roots like `/var` -> `/private/var` can miss unresolved strings). A test that sets `GIT_CEILING_DIRECTORIES=str(tmp_path)` while running with `cwd=str(tmp_path)` still climbs into an enclosing repository when pytest runs with `--basetemp` or `TMPDIR` inside a git work tree. Run the non-repo subprocess from a child directory (`non_repo = tmp_path / "non-repo"`) with `GIT_CEILING_DIRECTORIES=str(tmp_path.resolve())`, alongside stripping `GIT_*`/`XDG_*` and nulling `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` to `os.devnull` (see `#28`). Verify empirically with `--basetemp` inside a git repository before trusting the hermeticity claim.

**Why:** witnessed 2026-12-02 (review fold on a no-arg repo-anchor test): an empirical probe showed `GIT_CEILING_DIRECTORIES=str(tmp_path)` with `cwd=str(tmp_path)` still exited 0 and escaped into a parent repo, while `cwd=str(tmp_path / "non-repo")` with `ceiling=tmp_path.resolve()` failed closed (exit 128) both when `tmp_path` was a repo root and when it sat inside one.

## 50. Probe a Module's CLI Entry Before Treating Its Exit 0 as a Pass

**Principle:** Family H (verify the real thing, not the abstraction: an exit code certifies only the code path that ran; a module without a `__main__` dispatch has no code path at all, so plain `python3 scripts/<mod>.py <args>` imports the module, runs nothing, and exits 0).

**Rule:** before reading a check module's exit status as a verdict, confirm the invocation actually dispatches: `python3 scripts/<mod>.py` without `if __name__ == "__main__":` exits 0 having done nothing, and a library module whose CLI moved into a hub (subcommand dispatch like `hub.py <subcommand>`) keeps that behavior forever after. Treat "exit 0 but no output" over a validation command as a setup error, not a pass, and re-derive the documented entry form (hub dispatch, explicit `main()` call, or `python3 -m pkg.mod` where the package wires it) before re-running.

**Why:** witnessed 2026-12-03 (playbook repo, plan-authoring baseline check): a plan's gate baseline read `python3 scripts/lessons_index.py <corpus>` as green; the module had no main dispatch (its CLI moved into the `lessons.py` hub), so the command imported and exited 0 while the real hub form `python3 scripts/lessons.py index <corpus>` measured 125 violations (exit 1). The hub selftest order lacked the corpus module too, so `selftest --all` could not cover the gap. The plan's criterion was rewritten from gate-green to violation-set equivalence, and the baseline re-recorded through the hub form.

## 51. Route a Test Helper's Verdict Through the Suite's Failure Accumulator

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

**Rule:** an assertion helper inside a hand-rolled selftest must record pass/fail through the same accumulator the direct checks use (the wrapper that folds each verdict into the run's all-ok state), never by calling the underlying recorder and discarding its boolean return. A helper that computes-and-discards turns its covered assertions into no-ops: the covered regressions can print FAIL lines while the suite still exits 0. When introducing or refactoring such a helper, prove the wiring with a mutation: break one helper-covered code path on a scratch copy and require the suite to exit non-zero before trusting a green run.

**Why:** witnessed 2026-12-03 (playbook repo, loader-module selftest review): a new `expect_error` helper called the raw PASS/FAIL recorder and dropped its return value, so four legacy loud-failure checks could fail while `selftest --all` still exited 0; replacing the three raw calls with the accumulator wrapper closed it, confirmed by a scratch-copy mutation (a silent-return mutant then failed the suite, exit 1).

## 52. Pair a Presence-Based Layout Selector With a Loud Content Guard

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

**Rule:** a reader that picks its layout from a marker's mere presence (a directory exists, a sidecar file exists) must pair the selector with a content-consistency guard: when the content contradicts the selected layout (old-format records under the new-layout selector, or new-format records without the marker), raise a named error instead of parsing the wrong grammar into a silently empty result. The dangerous states are operational, not theoretical: interrupted writes and recovery recipes that remove a directory's contents but keep the directory produce exactly this mismatch. Cover the guard with fixtures for each mismatch arm (empty marker, marker plus old-layout content, old content plus partial new content).

**Why:** witnessed 2026-12-03 (playbook repo, anchor design review on a corpus loader): sharded mode was selected by the lessons directory existing, so an empty directory over a populated single-file corpus made the index read return an empty dict and the full read an empty list; next-number derivation would restart at 1 and gates would report zero violations over 592 real lessons. The fix raises a named error on any old-format heading in the corpus file while the directory exists, pinned by fixtures for the empty-directory and mid-write arms.

## 53. Pin an Output-Shape Check to Exact Lines Derived From the Artifact on Disk

**Principle:** Family H (verify the real thing, not the abstraction; see `coding_guidelines.md` #25).

**Rule:** a selftest that pins a formatted report (measured record, verdict rows, per-file lines) must assert the exact expected lines, with counts and sizes derived independently from the artifact on disk rather than quoted from the code's own dataclasses, and never via bare substring probes: `"OK" in report` stays green when every per-file verdict field is deleted, and one loose fragment matching a header line stays green when every shard row hardcodes the wrong verdict. Derive each expected line from what you can read back (file byte sizes, loader-parsed lesson counts), require whole-line containment, and close the loop with a mutation: hardcode one verdict in a scratch copy and require the suite to fail.

**Why:** witnessed 2026-12-03 (playbook repo, migration-runner selftest review, round-1 blocking): the report checks matched `"OK"` anywhere and a bare `"OVER"` that also occurs in the Before header, so deleting the per-file verdict fields or hardcoding them left the suite green; the fix derives every expected line from on-disk sizes plus loader counts, and a verdict-hardcoding mutation then fails the oversized-lesson check.


