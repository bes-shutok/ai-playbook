"""Profile discovery, independent progress, and publication recovery."""

import json
import os
import subprocess
from datetime import timedelta
from pathlib import Path
from unittest import mock

from test_session_digest import TempDirCase, make_outcome, make_record, run_main, sd, utc_moment


NOW = utc_moment(2026, 12, 16, 12)
PRIOR = NOW - timedelta(hours=2)


class ProfileTests(TempDirCase):
    def setUp(self):
        super().setUp()
        self.tmp = self.tmp.resolve()
        self.home = self.tmp / "home"
        self.codex = self.home / ".codex" / "sessions"
        self.alternate = self.home / ".codex-personal" / "sessions"
        self.claude = self.home / ".claude" / "projects"
        self.zcode = self.home / ".zcode" / "db.sqlite"
        for path in (self.codex, self.alternate, self.claude, self.zcode.parent):
            path.mkdir(parents=True)
        self.zcode.touch()
        self.facts = self.tmp / "facts.md"
        self.facts.write_text("```toml\n```\n", encoding="utf-8")
        self.rem = self.out_root() / "session-rem"
        self.progress = self.rem / "profile-progress.json"
        defaults = {"zcode": self.zcode, "codex": self.codex, "claude-code": self.claude}
        specs = {agent: dict(spec, default=defaults[agent])
                 for agent, spec in sd.STORE_SPECS.items()}
        for patch in (mock.patch.object(Path, "home", return_value=self.home),
                      mock.patch.object(sd, "STORE_SPECS", specs),
                      mock.patch.object(sd, "_utc_now", return_value=NOW)):
            patch.start()
            self.addCleanup(patch.stop)

    def invoke(self, *args, manual=False, out_root=None):
        interval = (["--start", PRIOR.isoformat(), "--end", NOW.isoformat()]
                    if manual else ["--since-last-run"])
        return run_main(["digest", "--profiles", *interval, "--facts", str(self.facts),
                         "--out-root", str(out_root or self.out_root()), *args])

    def seed_progress(self):
        self.rem.mkdir(parents=True)
        sources = [
            {"agent": agent, "path": str(path.resolve()), "held_runs": 0,
             "covered_until": PRIOR.isoformat()}
            for agent, path in (("codex", self.codex), ("codex", self.alternate),
                                ("claude-code", self.claude), ("zcode", self.zcode))
        ]
        self.progress.write_text(json.dumps({"sources": sources}), encoding="utf-8")

    def state(self, path):
        payload = json.loads(self.progress.read_text(encoding="utf-8"))
        return next(source for source in payload["sources"] if Path(source["path"]) == path)

    def reports(self):
        return sorted((self.rem / "profiles").glob("*/coverage.json"))

    @staticmethod
    def empty_read(agent, path, reader, start, end, notes=None):
        return make_outcome(agent, path=path, missing=not path.exists())

    def test_discovers_named_profiles_once_and_replays_30_days(self):
        named_claude = self.home / ".claude-personal" / "projects"
        named_claude.mkdir(parents=True)
        alias = self.home / ".codex-alias"
        alias.mkdir()
        (alias / "sessions").symlink_to(self.codex, target_is_directory=True)
        outside = self.tmp / "outside" / "sessions"
        outside.mkdir(parents=True)
        external = self.home / ".codex-external"
        external.mkdir()
        (external / "sessions").symlink_to(outside, target_is_directory=True)
        self.rem.mkdir(parents=True)
        legacy = self.rem / "watermark.json"
        old = json.dumps({"covered_until": PRIOR.isoformat(), "held_runs": 0})
        legacy.write_text(old, encoding="utf-8")

        with mock.patch.object(sd, "read_store", side_effect=self.empty_read) as read:
            rc, _, err = self.invoke()
            self.assertEqual(rc, 0, err)
            calls = [call.args[:5] for call in read.call_args_list]
            self.assertEqual(self.invoke()[0], 0)
            self.assertEqual(read.call_count, len(calls))

        self.assertEqual(legacy.read_text(encoding="utf-8"), old)
        expected = {self.codex, self.alternate, self.claude, named_claude, self.zcode}
        self.assertEqual({path for _, path, _, _, _ in calls}, expected)
        for path in expected:
            bounds = [(start, end) for _, selected, _, start, end in calls if selected == path]
            self.assertLessEqual(len(bounds), 31)
            self.assertEqual(bounds[0][0], NOW - timedelta(days=30))
            self.assertEqual(bounds[-1][1], NOW)
            self.assertTrue(all(timedelta(0) < end - start <= timedelta(days=1)
                                for start, end in bounds))
            self.assertTrue(all(left[1] == right[0] for left, right in zip(bounds, bounds[1:])))
            self.assertEqual(self.state(path)["covered_until"], NOW.isoformat())

    def test_manual_override_selects_only_that_agent_and_preserves_state(self):
        self.seed_progress()
        original = self.progress.read_bytes()
        outside = self.tmp / "explicit-codex"
        outside.mkdir()
        with mock.patch.object(sd, "read_store", side_effect=self.empty_read) as read:
            manual_root = self.out_root()
            rc, out, err = self.invoke("--codex-dir", str(outside), manual=True,
                                       out_root=manual_root)
        self.assertEqual(rc, 0, err)
        self.assertIn("wrote:", out)
        self.assertIn(str(self.rem / "manual"), out)
        self.assertEqual({call.args[1] for call in read.call_args_list},
                         {outside, self.claude, self.zcode})
        self.assertEqual(self.progress.read_bytes(), original)
        self.assertEqual(self.reports(), [])

    def test_unreadable_profile_holds_twice_without_holding_healthy_profiles(self):
        self.seed_progress()

        def failed_read(agent, path, reader, start, end, notes=None):
            if path == self.alternate:
                return sd.StoreOutcome(agent, path, unreadable=True)
            return self.empty_read(agent, path, reader, start, end, notes)

        with mock.patch.object(sd, "read_store", side_effect=failed_read) as read:
            for holds in (1, 2):
                rc, _, err = self.invoke()
                self.assertEqual(rc, 0, err)
                self.assertEqual(self.state(self.codex)["covered_until"], NOW.isoformat())
                self.assertEqual(self.state(self.alternate)["covered_until"], PRIOR.isoformat())
                self.assertEqual(self.state(self.alternate)["held_runs"], holds)
            rc, _, err = self.invoke()
            self.assertEqual(rc, 0, err)
            self.assertEqual(self.state(self.alternate)["covered_until"], NOW.isoformat())
            self.assertEqual(self.state(self.alternate)["held_runs"], 0)
            self.assertEqual(sum(call.args[1] == self.codex for call in read.call_args_list), 1)
        digests = [self.read_digest(path.parent).lower() for path in self.reports()]
        self.assertTrue(any("gap" in digest and str(self.alternate).lower() in digest for digest in digests))

    def test_rolling_backfill_boundary_does_not_restart_the_hold_count(self):
        self.seed_progress()
        boundary = NOW - timedelta(days=30)
        previous = json.loads(self.progress.read_text(encoding="utf-8"))
        for source in previous["sources"]:
            if Path(source["path"]) == self.alternate:
                source["covered_until"] = boundary.isoformat()
        self.progress.write_text(json.dumps(previous), encoding="utf-8")

        def failed_read(agent, path, reader, start, end, notes=None):
            if path == self.alternate:
                return sd.StoreOutcome(agent, path, unreadable=True)
            return self.empty_read(agent, path, reader, start, end, notes)

        with mock.patch.object(sd, "read_store", side_effect=failed_read):
            for count, hold in enumerate((1, 2, 0)):
                with mock.patch.object(sd, "_utc_now", return_value=NOW + timedelta(seconds=count)):
                    rc, _, err = self.invoke()
                self.assertEqual(rc, 0, err)
                self.assertEqual(self.state(self.alternate)["held_runs"], hold)
                if hold:
                    self.assertEqual(self.state(self.alternate)["covered_until"], boundary.isoformat())
        self.assertGreater(sd.parse_timestamp(self.state(self.alternate)["covered_until"]),
                           boundary + timedelta(seconds=2))
        self.assertTrue(any("not read after hold limit" in self.read_digest(path.parent)
                            for path in self.reports()))

    def test_removed_profile_retains_cursor_and_resumes_from_it(self):
        self.seed_progress()
        self.alternate.rmdir()
        with mock.patch.object(sd, "read_store", side_effect=self.empty_read):
            rc, _, err = self.invoke()
            self.assertEqual(rc, 0, err)
        self.assertEqual(self.state(self.alternate)["covered_until"], PRIOR.isoformat())
        self.assertEqual(self.state(self.alternate)["held_runs"], 0)
        self.assertTrue(any("missing" in self.read_digest(path.parent).lower()
                            and str(self.alternate) in self.read_digest(path.parent)
                            for path in self.reports()))

        self.alternate.mkdir()
        with mock.patch.object(sd, "read_store", side_effect=self.empty_read) as read:
            rc, _, err = self.invoke()
        self.assertEqual(rc, 0, err)
        selected = [(call.args[1], call.args[3], call.args[4]) for call in read.call_args_list]
        self.assertEqual(selected, [(self.alternate, PRIOR, NOW)])

    def test_publication_survives_failed_state_replacement_and_retry(self):
        self.seed_progress()
        original_progress = self.progress.read_bytes()
        real_replace = os.replace

        def fail_progress_write(source, destination, *args, **kwargs):
            if Path(destination) == self.progress:
                raise OSError("fixture: failed progress replacement")
            return real_replace(source, destination, *args, **kwargs)

        with mock.patch.object(sd, "read_store", side_effect=self.empty_read):
            with mock.patch.object(os, "replace", side_effect=fail_progress_write):
                rc, _, err = self.invoke()
            self.assertEqual(rc, 1, err)
            self.assertIn("failed progress replacement", err)
            self.assertEqual(self.progress.read_bytes(), original_progress)
            published = {p: p.read_bytes() for p in self.reports()}
            self.assertTrue(published)
            rc, _, err = self.invoke()
            self.assertEqual(rc, 0, err)

        self.assertEqual({p: p.read_bytes() for p in published}, published)
        self.assertEqual(self.state(self.codex)["covered_until"], NOW.isoformat())

    def test_corrupt_state_refuses_before_reading_input(self):
        self.rem.mkdir(parents=True)
        self.progress.write_text("{", encoding="utf-8")
        with mock.patch.object(sd, "read_store") as read:
            rc, _, _ = self.invoke()
        self.assertEqual(rc, 1)
        read.assert_not_called()
        self.assertEqual(self.progress.read_text(encoding="utf-8"), "{")
        self.assertEqual(self.reports(), [])

    def test_ignore_rules_for_legacy_paths_do_not_authorize_profile_writes(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True,
                       env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"))
        (repo / ".gitignore").write_text(
            "/out/session-rem/watermark.json\n/out/session-rem/digest.lock\n"
            "/out/session-rem/20*/\n", encoding="utf-8")
        with mock.patch.object(sd, "read_store") as read:
            rc, _, err = self.invoke(out_root=repo / "out")
        self.assertEqual(rc, 1, err)
        self.assertIn("refusing", err)
        read.assert_not_called()
        self.assertFalse((repo / "out" / "session-rem" / self.progress.name).exists())

    def test_cross_profile_copies_keep_latest_ending_and_parent_links(self):
        self.seed_progress()

        def copied(agent, path, reader, start, end, notes=None):
            if agent == "zcode":
                return self.empty_read(agent, path, reader, start, end, notes)
            moment = (PRIOR + timedelta(minutes=5)).isoformat()
            ending = (PRIOR + timedelta(minutes=10 if path == self.codex else 20)).isoformat()
            parent = make_record(agent, "same-id", moment, end=ending,
                                 last_outcome="latest" if path == self.alternate else "older")
            records = [parent]
            if agent == "codex":
                records.append(make_record(agent, "child-id", moment, end=ending,
                                           parent_id="same-id" if path == self.codex else None))
            return make_outcome(agent, records, child_runs=len(records) - 1, path=path)

        with mock.patch.object(sd, "read_store", side_effect=copied):
            rc, _, err = self.invoke()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.reports()), 1)
        coverage_path = self.reports()[0]
        roster = [json.loads(line) for line in
                  (coverage_path.parent / "records.jsonl").read_text(encoding="utf-8").splitlines()]
        by_identity = {(record["agent"], record["session_id"]): record for record in roster}
        self.assertEqual(len(roster), 3)
        latest = by_identity[("codex", "same-id")]
        self.assertEqual(latest["last_outcome"], "latest")
        self.assertEqual(set(latest["sources"]), {str(self.codex), str(self.alternate)})
        self.assertEqual(by_identity[("codex", "child-id")]["parent_id"], "same-id")
        self.assertIn(("claude-code", "same-id"), by_identity)
        paths = {entry["path"] for entry in json.loads(coverage_path.read_bytes())}
        self.assertTrue({str(self.codex), str(self.alternate)} <= paths)

    def test_real_adapters_find_old_named_sessions_and_deduplicate_copies(self):
        from test_codex_adapter import rollout_meta_line, write_claude_transcript, write_zcode_session

        write_zcode_session(self.zcode, "database")
        write_claude_transcript(self.home / ".claude-work" / "projects", "demo", "named")
        for store in (self.codex, self.alternate):
            (store / "rollout-fixture.jsonl").write_text(rollout_meta_line("copy") + "\n", encoding="utf-8")
        rc, _, err = self.invoke()
        self.assertEqual(rc, 0, err)
        records = [json.loads(line) for path in self.reports()
                   for line in (path.parent / "records.jsonl").read_text().splitlines()]
        self.assertCountEqual([row["session_id"] for row in records], ["copy", "named", "database"])
        self.assertEqual(len(next(row["sources"] for row in records if row["session_id"] == "copy")), 2)

    def test_missing_stale_source_reports_older_gap_without_advancing(self):
        self.seed_progress()
        self.alternate.rmdir()
        old = (NOW - timedelta(days=40)).isoformat()
        state = json.loads(self.progress.read_bytes())
        for row in state["sources"]:
            if Path(row["path"]) == self.alternate:
                row["covered_until"] = old
        self.progress.write_text(json.dumps(state), encoding="utf-8")
        with mock.patch.object(sd, "read_store", side_effect=self.empty_read):
            rc, _, err = self.invoke()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.state(self.alternate)["covered_until"], old)
        self.assertIn(old, self.read_digest(self.reports()[0].parent))
