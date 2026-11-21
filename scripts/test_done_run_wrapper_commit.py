"""Bounded discovery entrypoint for done-run commit tests."""
from test_done_run_wrapper import _load_wrapper_test_shard


def load_tests(loader, standard_tests, pattern):
    tests = _load_wrapper_test_shard(loader, "DoneRunCommitTest")
    # The pair-carrying rolling-log guard family rides the same
    # commit-mode shard: the sibling receipt-ledger admission and
    # residue witnesses run against the extended declared staged set
    # (the rolling-log-receipt-ledger plan's Task 2 focused command).
    tests.addTests(
        _load_wrapper_test_shard(loader, "DoneRunRollingLogRefBoundCommitTest")
    )
    return tests
