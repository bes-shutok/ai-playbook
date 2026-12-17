---
worth: yes
reason: the required-suite runner reads test methods from source, so a file that generates its tests with setattr runs as one serial shard and its shard-safety check never sees the test bodies
where: scripts/run_required_test_suite.py (_policy, _class_method_shards_are_safe)
added: 2026-12-18
seen: 1
level: cause
---

# Backlog: runner policy and shard-safety check are blind to generated tests

## Observed versus expected

Expected: the runner splits a unittest file across workers when each test has its own fixture. The way the methods are defined does not change that. Observed: `scripts/test_land_squash.py` attaches 77 methods with `setattr` from `case_*` functions. `_policy` reads the syntax tree and finds no `test_` method in a `TestCase` class. So it picks pytest, which keeps a `TestCase` class as one shard. The file ran serially for about 220 s in the landing gate and timed out under load.

`_class_method_shards_are_safe` reads the source of each generated method. That source is the small wrapper (`fn(self.repo)`), not the `case_*` body. So the class-level safety proof cannot see a fixed path or a home write in a case body. The file-level `_scheduling_class` scan still reads the whole file text.

## Workaround in place

On 2026-12-18 the test file got a `setUp` fixture and a module `load_tests` hook, so `_policy` picks unittest. `LandSquashSchedulingTest` in `scripts/test_required_test_suite.py` pins the policy, the `isolated-fixture` class, and the class shard check. The runner did not change.

## Open

- Decide whether `_policy` should treat a `TestCase` class with generated methods as unittest. Then other generated-test files do not need the hook.
- Decide whether `_class_method_shards_are_safe` should also inspect the functions a generated method wraps.
