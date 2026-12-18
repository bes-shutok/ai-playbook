## runner-policy-blind-to-generated-tests

Added: 2026-12-18

Terms: Seen counts recent records that name the same file. It does not count failures of this kind. A generated test is a test method that a module attaches to a `TestCase` class with `setattr`. It has no `def test_` line in the source.

Work-type verdict: plan-worthy. The recurrence trigger T1 excludes this item from the maintenance Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-18-runner-policy-blind-to-generated-tests.md`

Roster: single origin. Other open runner rows (load flakes, worker cleanup, test venv) concern host load or cleanup, not runner policy detection.

Cause check:
1. Seen: seen: 21. Most matches are plans and rows that touch other parts of `scripts/run_required_test_suite.py`. Only this row names the policy detection.
2. Why chain: `_policy` and `_class_method_shards_are_safe` read source text, not the loaded class. Both came in one landing (b5f409892). At that time no test file generated its methods, so source text was enough.
3. Level: cause. The detection reads a representation that a generated test does not have.
4. Self-made: yes. The runner and the generated test file are both in this repository.
5. Delete option: removing the `load_tests` workaround from `scripts/test_land_squash.py` brings back the serial shard of about 220 s. Keep it until the runner handles the case.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: scripts/run_required_test_suite.py:825, scripts/run_required_test_suite.py:373 and b5f409892.

Lean claim: no machinery; the change stays inside the two existing functions and their pin test.

Prompt: Author a plan for the following scoped change. Today `scripts/test_land_squash.py` is the only test file with generated tests. Its `load_tests` hook works around the gap. Make the runner choose unittest for a `TestCase` class whose methods are generated, without the hook. Make the class shard check also read the function that a generated method wraps. A fixed path or a home write in that function then blocks class sharding. Keep the file-level scheduling scan unchanged.

Verification: A fixture file with a generated `TestCase` and no `load_tests` hook gets the unittest policy and splits across workers. A fixture whose wrapped body writes a fixed path is refused class sharding. `LandSquashSchedulingTest` in `scripts/test_required_test_suite.py` still passes. After that, removing the hook from `scripts/test_land_squash.py` keeps its shard count.

Rejected alternatives:
- Keep the workaround and change nothing. The next generated-test file runs serially without a warning and adds minutes to every gate run. Evidence: docs/history/backlog/2026-12-18-runner-policy-blind-to-generated-tests.md
- Import every test module to inspect the loaded classes. Import side effects run in the coordinator, and source reading avoids them. Evidence: b5f409892
- Add a lint that forbids generated tests. No witnessed incident shows that generated tests are harmful; the defect is the detection. Evidence: scripts/test_land_squash.py
- Add a gate run warning when one shard runs longer than a limit. No witnessed incident beyond this one row, and it adds machinery. Evidence: docs/history/backlog/2026-12-18-runner-policy-blind-to-generated-tests.md
