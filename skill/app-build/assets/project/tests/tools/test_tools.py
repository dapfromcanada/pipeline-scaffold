"""Tests for the commit checks, new_module, setup and run_all_tests (tools/).

Run from the repo root:  python -m unittest discover -s tests/tools -v
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_commit_message  # noqa: E402
import check_copies  # noqa: E402
import check_encoding  # noqa: E402
import check_module_docs  # noqa: E402
import check_test_changes  # noqa: E402
import new_module  # noqa: E402
import run_all_tests  # noqa: E402
import shared_lock  # noqa: E402

GOOD = "Fix the thing\n\nWhy: it was broken, e.g. job 12\nTested: 4 passed, 0 failed\n"


class CommitMessage(unittest.TestCase):
    def test_good_message_passes(self) -> None:
        self.assertEqual(check_commit_message.problems(GOOD), [])

    def test_missing_lines_are_named(self) -> None:
        self.assertEqual(len(check_commit_message.problems("Fix the thing\n")), 2)
        self.assertEqual(len(check_commit_message.problems("Fix\n\nWhy: because\n")), 1)
        self.assertEqual(len(check_commit_message.problems("Fix\n\nWhy:\nTested:\n")), 2)

    def test_empty_and_comment_only_fail(self) -> None:
        self.assertTrue(check_commit_message.problems(""))
        self.assertTrue(check_commit_message.problems("# just a comment\n"))

    def test_only_a_real_merge_is_skipped(self) -> None:
        self.assertEqual(check_commit_message.problems("Merge branch 'jobs/work'", merge=True), [])
        # The words alone are not a way round: without a merge in progress they are checked.
        for subject in ("Merge branch 'jobs/work'", 'Revert "Fix the thing"', "fixup! Fix the thing",
                        "squash! Fix the thing", "Merge two checks into one\n\nnothing"):
            self.assertEqual(len(check_commit_message.problems(subject)), 2, subject)
        self.assertEqual(check_commit_message.problems('Revert "Fix the thing"\n\n' + GOOD), [])


class ModuleDocs(unittest.TestCase):
    def test_code_without_doc_is_caught(self) -> None:
        files = ["modules/jobs/src/a.py", "modules/people/MODULE.md", "tools/x.py"]
        self.assertEqual(check_module_docs.modules_touched(files), {"jobs"})

    def test_doc_alone_is_not_code(self) -> None:
        self.assertEqual(check_module_docs.modules_touched(["modules/jobs/MODULE.md"]), set())

    def test_no_doc_escape_needs_a_reason(self) -> None:
        self.assertTrue(check_module_docs.NO_DOC.search("x [no-doc: typo only]"))
        self.assertFalse(check_module_docs.NO_DOC.search("x [no-doc:]"))

    def test_tests_spec_and_rules_are_not_code(self) -> None:
        files = ["modules/jobs/tests/test_a.py", "modules/jobs/src/tests/test_b.py",
                 "modules/jobs/SPEC.md", "modules/jobs/CLAUDE.md"]
        self.assertEqual(check_module_docs.modules_touched(files), set())
        # Names that only look like them are still code.
        for path in ("modules/jobs/src/SPEC.md", "modules/jobs/testsuite/a.py",
                     "modules/jobs/latests/a.py", "modules/jobs/src/a.py"):
            self.assertEqual(check_module_docs.modules_touched([path]), {"jobs"}, path)


class TestChanges(unittest.TestCase):
    CHANGES = [("M", "modules/jobs/tests/test_a.py"), ("D", "tests/known_answer/expected.json"),
               ("R", "modules/jobs/src/tests/old.py"), ("M", "tools/test_commands.txt"),
               ("A", "modules/jobs/tests/test_new.py"), ("M", "modules/jobs/src/a.py"),
               ("M", "modules/jobs/latests/a.py")]

    def test_changed_deleted_and_renamed_tests_are_found(self) -> None:
        self.assertEqual(check_test_changes.changed_tests(self.CHANGES),
                         ["modules/jobs/src/tests/old.py", "modules/jobs/tests/test_a.py",
                          "tests/known_answer/expected.json", "tools/test_commands.txt"])

    def test_a_new_test_or_a_code_change_needs_nothing(self) -> None:
        self.assertEqual(check_test_changes.problems(GOOD, self.CHANGES[4:]), [])

    def test_the_tag_needs_a_real_reason(self) -> None:
        ok = GOOD + "[test-change: the expected total was wrong, the owner agreed]"
        self.assertEqual(check_test_changes.problems(ok, self.CHANGES), [])
        for empty in ("[test-change:]", "[test-change: ]", "[test-change: .]", "[test-change: -- ]",
                      "[test-change: ok]", "test-change: because"):
            self.assertEqual(len(check_test_changes.problems(GOOD + empty, self.CHANGES)), 4, empty)

    def test_calling_a_commit_a_merge_is_not_a_way_round(self) -> None:
        for subject in ("Merge two checks into one\n\n", 'Revert "the old answer"\n\n'):
            self.assertEqual(len(check_test_changes.problems(subject + GOOD, self.CHANGES)), 4)


class SharedLock(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_only_one_holder_and_only_the_holder_releases(self) -> None:
        mine = shared_lock.take("database", "jobs: testing", self.root)
        self.assertIsNotNone(mine)
        self.assertTrue((self.root / "mail" / "lock-database").is_file())
        self.assertIsNone(shared_lock.take("database", "people: testing", self.root))
        self.assertIn("jobs: testing", shared_lock.holder("database", self.root))
        self.assertFalse(shared_lock.release("database", self.root, "someone else's text"))
        self.assertIsNotNone(shared_lock.holder("database", self.root))
        self.assertTrue(shared_lock.release("database", self.root, mine))
        self.assertIsNone(shared_lock.holder("database", self.root))
        self.assertIsNotNone(shared_lock.take("database", "people: testing", self.root))

    def test_waiting_gives_up_when_the_time_runs_out(self) -> None:
        shared_lock.take("database", "jobs: testing", self.root)
        self.assertIsNone(shared_lock.wait_and_take("database", "people", self.root,
                                                    minutes=0.001, every=0.01))

    def test_command_line(self) -> None:
        run = lambda *a: shared_lock.main(["x", *a], self.root)  # noqa: E731
        self.assertEqual(run("take", "database", "jobs: testing"), 0)
        self.assertEqual(run("take", "database", "people: testing"), 2)
        self.assertEqual(run("show"), 0)
        self.assertEqual(run("release", "database"), 0)
        self.assertEqual(run("take", "database", "people: testing"), 0)
        for bad in (("take", "database"), ("take", "../x", "why"), ("take", "Data Base", "why"),
                    ("take", "database", " "), ("steal", "database")):
            self.assertEqual(run(*bad), 3, bad)

    def test_an_agent_copy_uses_the_main_folders_mailbox(self) -> None:
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        main = self.root / "main"
        main.mkdir()
        git = lambda *a: subprocess.run(["git", *a], cwd=main, capture_output=True, text=True)  # noqa: E731
        git("init", "-b", "main")
        git("config", "user.email", "test@example.test")
        git("config", "user.name", "Test")
        git("commit", "--allow-empty", "-m", "start")
        copy = main / ".agent-copies" / "jobs"
        self.assertEqual(git("worktree", "add", "-b", "jobs/work", str(copy), "main").returncode, 0)
        self.assertIsNotNone(shared_lock.take("database", "jobs: testing", copy))
        self.assertTrue((main / "mail" / "lock-database").is_file())
        self.assertFalse((copy / "mail").exists())
        self.assertIsNone(shared_lock.take("database", "overseer", main))


class NewModule(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(ROOT / "templates", self.root / "templates")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_makes_the_module_and_its_mailbox(self) -> None:
        self.assertEqual(new_module.main(["x", "jobs"], self.root), 0)
        for name in ("SPEC.md", "MODULE.md", "CLAUDE.md"):
            text = (self.root / "modules" / "jobs" / name).read_text(encoding="utf-8")
            self.assertIn("jobs", text)
            self.assertNotIn("<name>", text)
        self.assertTrue((self.root / "mail" / "jobs" / "done").is_dir())

    def test_never_overwrites(self) -> None:
        new_module.main(["x", "jobs"], self.root)
        doc = self.root / "modules" / "jobs" / "MODULE.md"
        doc.write_text("mine", encoding="utf-8")
        self.assertEqual(new_module.main(["x", "jobs"], self.root), 0)
        self.assertEqual(doc.read_text(encoding="utf-8"), "mine")

    def test_dry_run_makes_nothing(self) -> None:
        self.assertEqual(new_module.main(["x", "jobs", "--dry-run"], self.root), 0)
        self.assertFalse((self.root / "modules").exists())
        self.assertFalse((self.root / "mail").exists())

    def test_bad_names_fail(self) -> None:
        for bad in ("Jobs", "work-orders", "../x", "1st", "a b"):
            self.assertEqual(new_module.main(["x", bad], self.root), 2, bad)
        self.assertEqual(new_module.main(["x"], self.root), 3)


class RunAllTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.list = self.root / "list.txt"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_list(self, text: str) -> int:
        self.list.write_text(text, encoding="utf-8")
        script = (f"import sys; sys.path.insert(0, r'{ROOT / 'tools'}'); import run_all_tests, pathlib; "
                  f"sys.exit(run_all_tests.main(pathlib.Path(r'{self.root}'), pathlib.Path(r'{self.list}')))")
        return subprocess.run([sys.executable, "-c", script], capture_output=True, text=True).returncode

    def test_all_pass(self) -> None:
        self.assertEqual(self.run_list('# a comment\n\npython -c "pass"\n'), 0)

    def test_one_failure_fails_and_the_rest_still_run(self) -> None:
        marker = self.root / "ran.txt"
        text = ('python -c "import sys; sys.exit(1)"\n'
                f'python -c "open(r\'{marker}\', \'w\').write(\'x\')"\n')
        self.assertEqual(self.run_list(text), 2)
        self.assertTrue(marker.exists(), "a failure must not stop the later commands")

    def test_empty_or_missing_list_cannot_run(self) -> None:
        self.assertEqual(self.run_list("# nothing\n"), 3)
        self.assertEqual(run_all_tests.main(self.root, self.root / "nosuch.txt"), 3)

    def test_lock_line_is_taken_for_the_run_and_released_after(self) -> None:
        seen = self.root / "seen.txt"
        look = (f'python -c "import pathlib; pathlib.Path(r\'{seen}\').write_text('
                f'str(pathlib.Path(r\'{self.root / "mail" / "lock-database"}\').is_file()))"\n')
        self.assertEqual(self.run_list("lock: database\n" + look), 0)
        self.assertEqual(seen.read_text(encoding="utf-8"), "True", "the lock was not held during the run")
        self.assertFalse((self.root / "mail" / "lock-database").exists(), "the lock was not released")

    def test_a_failing_run_still_releases_the_lock(self) -> None:
        self.assertEqual(self.run_list('lock: database\npython -c "import sys; sys.exit(1)"\n'), 2)
        self.assertFalse((self.root / "mail" / "lock-database").exists())

    def test_a_lock_someone_else_holds_stops_the_run_and_is_left_alone(self) -> None:
        shared_lock.take("database", "another session", self.root)
        ran = self.root / "ran.txt"
        self.list.write_text(f'lock: database\npython -c "open(r\'{ran}\', \'w\').write(\'x\')"\n',
                             encoding="utf-8")
        script = (f"import sys; sys.path.insert(0, r'{ROOT / 'tools'}'); import run_all_tests, pathlib, shared_lock; "
                  f"shared_lock.time.sleep = lambda s: None; "
                  f"sys.exit(run_all_tests.main(pathlib.Path(r'{self.root}'), pathlib.Path(r'{self.list}'), 0))")
        out = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True)
        self.assertEqual(out.returncode, 3, out.stderr)
        self.assertFalse(ran.exists(), "the tests ran without the lock")
        self.assertIn("another session", shared_lock.holder("database", self.root))

    def test_lock_lines_are_not_commands(self) -> None:
        self.list.write_text("lock: database\nLock: device\npython -c \"pass\"\n", encoding="utf-8")
        self.assertEqual(run_all_tests.commands(self.list), ['python -c "pass"'])
        self.assertEqual(run_all_tests.locks(self.list), ["database", "device"])
        self.assertEqual(run_all_tests.locks(), [], "the template's own list must take no lock")

    def test_real_list_names_the_tool_tests(self) -> None:
        self.assertIn("python -m unittest discover -s tests/tools", run_all_tests.commands())


class CommitHook(unittest.TestCase):
    """The real thing: a Git repository with the hook on, and commits that must be refused."""

    def setUp(self) -> None:
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        for folder in ("tools", ".githooks", ".claude", "oversight", "templates"):
            shutil.copytree(ROOT / folder, self.root / folder,
                            ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "CLAUDE.md", self.root / "CLAUDE.md")
        hook = self.root / ".githooks" / "commit-msg"
        hook.chmod(0o644)  # as after a checkout that lost the runnable mark
        import setup as project_setup
        self.assertIn(project_setup.main(["x"], self.root), (0, 1))
        self.git("config", "user.email", "test@example.test")
        self.git("config", "user.name", "Test")
        self.assertEqual(new_module.main(["x", "jobs"], self.root), 0)

    def tearDown(self) -> None:
        if hasattr(self, "tmp"):
            self.tmp.cleanup()

    def git(self, *args: str) -> int:
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True).returncode

    def test_hook_refuses_bad_commits_and_lets_good_ones_through(self) -> None:
        self.git("add", "-A")
        self.assertNotEqual(self.git("commit", "-m", "no why or tested"), 0, "bad message got in")
        self.assertEqual(self.git("commit", "-m", GOOD), 0, "good first commit refused")
        (self.root / "modules" / "jobs" / "code.txt").write_text("x", encoding="utf-8")
        self.git("add", "-A")
        self.assertNotEqual(self.git("commit", "-m", GOOD), 0, "code changed without MODULE.md")
        self.assertEqual(self.git("commit", "-m", GOOD + "[no-doc: test file only]"), 0)
        (self.root / "modules" / "jobs" / "code.txt").write_text("y", encoding="utf-8")
        with (self.root / "modules" / "jobs" / "MODULE.md").open("a", encoding="utf-8") as f:
            f.write("- change\n")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0, "code with MODULE.md refused")

    def test_hook_lets_a_real_merge_through_and_refuses_a_fake_one(self) -> None:
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0)
        self.git("checkout", "-b", "jobs/work")
        (self.root / "modules" / "jobs" / "code.txt").write_text("x", encoding="utf-8")
        with (self.root / "modules" / "jobs" / "MODULE.md").open("a", encoding="utf-8") as f:
            f.write("- change\n")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0)
        self.git("checkout", "main")
        (self.root / "notes.txt").write_text("x", encoding="utf-8")
        self.git("add", "-A")
        self.assertNotEqual(self.git("commit", "-m", "Merge the notes in"), 0,
                            "a commit that only calls itself a merge got in")
        self.assertNotEqual(self.git("commit", "-m", 'Revert "the notes"'), 0)
        self.assertEqual(self.git("commit", "-m", GOOD), 0)
        self.assertEqual(self.git("merge", "--no-ff", "-m", "Merge branch 'jobs/work'", "jobs/work"), 0,
                         "a real merge was refused")
        self.assertTrue((self.root / "modules" / "jobs" / "code.txt").is_file())

    def test_hook_refuses_a_changed_test_without_a_reason(self) -> None:
        test = self.root / "modules" / "jobs" / "tests" / "test_a.txt"
        test.parent.mkdir(parents=True)
        test.write_text("expect 4\n", encoding="utf-8")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0, "a new test needs no tag and no MODULE.md")
        test.write_text("expect 5\n", encoding="utf-8")
        self.git("add", "-A")
        self.assertNotEqual(self.git("commit", "-m", GOOD), 0, "a changed test got in unmarked")
        self.assertNotEqual(self.git("commit", "-m", "Merge the new answer\n\n" + GOOD), 0,
                            "calling it a merge got a changed test in")
        self.assertNotEqual(self.git("commit", "-m", GOOD + "[test-change: .]"), 0)
        self.assertEqual(self.git("commit", "-m", GOOD + "[test-change: 4 was wrong, owner agreed]"), 0)
        test.unlink()
        self.git("add", "-A")
        self.assertNotEqual(self.git("commit", "-m", GOOD), 0, "a deleted test got in unmarked")


class BranchScope(unittest.TestCase):
    """A real repository with a module branch; the check must catch files outside the module."""

    def setUp(self) -> None:
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        for folder in ("tools", "templates", "docs"):
            shutil.copytree(ROOT / folder, self.root / folder,
                            ignore=shutil.ignore_patterns("__pycache__"))
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.test")
        self.git("config", "user.name", "Test")
        for name in ("jobs", "people"):
            self.assertEqual(new_module.main(["x", name], self.root), 0)
        self.git("add", "-A")
        self.git("commit", "-m", GOOD)
        self.git("checkout", "-b", "jobs/work")

    def tearDown(self) -> None:
        if hasattr(self, "tmp"):
            self.tmp.cleanup()

    def git(self, *args: str) -> int:
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True).returncode

    def change(self, rel: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write("changed\n")
        self.git("add", "-A")
        self.git("commit", "-m", GOOD + "[no-doc: test]")

    def check(self, *args: str) -> int:
        script = self.root / "tools" / "check_branch_scope.py"
        return subprocess.run([sys.executable, str(script), "jobs/work", *args], cwd=self.root,
                              capture_output=True, text=True).returncode

    def test_own_files_pass(self) -> None:
        self.change("modules/jobs/code.py")
        self.change("modules/jobs/MODULE.md")
        self.change("docs/DEPENDENCIES.md")
        self.assertEqual(self.check(), 0)

    def test_files_outside_are_caught(self) -> None:
        self.change("modules/jobs/code.py")
        for rel in ("modules/people/code.py", "docs/CONTRACTS.md", "modules/jobs/SPEC.md",
                    "tools/setup.py", "newfile.txt"):
            self.change(rel)
            self.assertEqual(self.check(), 2, rel)
            self.git("reset", "--hard", "HEAD~1")

    def test_overseer_can_allow_a_named_file_with_a_reason(self) -> None:
        self.change("docs/CONTRACTS.md")
        self.assertEqual(self.check(), 2)
        self.assertEqual(self.check("--allow", "docs/CONTRACTS.md"), 3, "allow without a reason")
        self.assertEqual(self.check("--allow", "docs/CONTRACTS.md", "--reason", "owner agreed"), 0)
        self.change("modules/people/code.py")
        self.assertEqual(self.check("--allow", "docs/CONTRACTS.md", "--reason", "owner agreed"), 2,
                         "allowing one file must not let another through")

    def test_unknown_module_cannot_run(self) -> None:
        self.assertEqual(self.check("--module", "nosuch"), 3)


class CheckCopies(unittest.TestCase):
    """A real repository with one agent copy; the check must notice when the copy falls behind."""

    def setUp(self) -> None:
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        for folder in ("tools", ".githooks", ".claude", "templates"):
            shutil.copytree(ROOT / folder, self.root / folder,
                            ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / ".gitignore", self.root / ".gitignore")
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.test")
        self.git("config", "user.name", "Test")
        self.git("config", "core.autocrlf", "false")
        self.assertEqual(new_module.main(["x", "jobs"], self.root), 0)
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0)
        self.copy = self.root / ".agent-copies" / "jobs"
        self.assertEqual(self.git("worktree", "add", "-b", "jobs/work", str(self.copy), "main"), 0)
        (self.copy / ".agent-module").write_text("jobs", encoding="utf-8")

    def tearDown(self) -> None:
        if hasattr(self, "tmp"):
            self.tmp.cleanup()

    def git(self, *args: str) -> int:
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True).returncode

    def run_check(self) -> int:
        script = (f"import sys, pathlib; sys.path.insert(0, r'{ROOT / 'tools'}'); import check_copies; "
                  f"sys.exit(check_copies.main(['x'], pathlib.Path(r'{self.root}')))")
        return subprocess.run([sys.executable, "-c", script], capture_output=True, text=True).returncode

    def test_a_fresh_copy_is_current(self) -> None:
        self.assertEqual(check_copies.check(self.root, self.copy), [])
        self.assertEqual(self.run_check(), 0)

    def test_an_old_guard_in_a_copy_is_found(self) -> None:
        guard = self.copy / ".claude" / "hooks" / "module_guard.py"
        guard.write_text(guard.read_text(encoding="utf-8") + "# an older version\n", encoding="utf-8")
        found = check_copies.check(self.root, self.copy)
        self.assertEqual(found, [".claude/hooks/module_guard.py is not the current one"])
        self.assertEqual(self.run_check(), 2)

    def test_a_missing_check_and_a_missing_marker_are_found(self) -> None:
        (self.copy / "tools" / "check_test_changes.py").unlink()
        (self.copy / ".agent-module").unlink()
        found = "\n".join(check_copies.check(self.root, self.copy))
        self.assertIn("tools/check_test_changes.py is missing", found)
        self.assertIn("no .agent-module", found)
        (self.copy / ".agent-module").write_text("nosuch", encoding="utf-8")
        self.assertIn("not a module", "\n".join(check_copies.check(self.root, self.copy)))

    def test_a_copy_behind_main_is_found(self) -> None:
        (self.root / "notes.txt").write_text("x", encoding="utf-8")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-m", GOOD), 0)
        self.assertEqual(check_copies.check(self.root, self.copy), ["1 commit(s) behind main"])
        self.assertEqual(self.run_check(), 2)

    def test_cannot_run_outside_the_main_folder(self) -> None:
        self.assertEqual(check_copies.main(["x"], self.copy), 3)
        self.assertEqual(check_copies.main(["x"], Path(self.tmp.name)), 3)


class CheckEncoding(unittest.TestCase):
    def test_clean_text_and_other_languages_pass(self) -> None:
        for text in ("plain", "caf\u00e9 \u00a74 \u2014 \u201cquoted\u201d", "\u65e5\u672c\u8a9e", ""):
            self.assertEqual(check_encoding.problems(text.encode("utf-8")), [], text)

    def test_byte_order_marks_are_found(self) -> None:
        self.assertIn("UTF-8 byte-order mark", check_encoding.problems(b"\xef\xbb\xbfhello")[0])
        self.assertIn("UTF-16", check_encoding.problems("hello".encode("utf-16"))[0])

    def test_not_utf8_is_found_and_other_binary_is_skipped(self) -> None:
        self.assertIn("not valid UTF-8", check_encoding.problems(b"caf\xe9 au lait")[0])
        self.assertEqual(check_encoding.problems(b"\x89PNG\r\n\x00\x00\xff\xfe"), [])

    def test_garbled_text_is_found_unless_the_line_says_ignore(self) -> None:
        for good in ("\u00a74", "caf\u00e9", "\u2014", "\u201cx", "\u2019s"):
            garbled = good.encode("utf-8").decode("cp1252")
            found = check_encoding.problems(f"fine\nsee {garbled} here\n".encode("utf-8"))
            self.assertEqual(len(found), 1, good)
            self.assertIn("line 2", found[0])
            quoted = f"the bug showed {garbled}  encoding-check: ignore\n".encode("utf-8")
            self.assertEqual(check_encoding.problems(quoted), [], good)

    def test_the_whole_folder_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "a.md").write_text("fine \u00a74\n", encoding="utf-8")
            self.assertEqual(check_encoding.main(["x"], root), 0)
            (root / "docs" / "b.sql").write_bytes(b"\xef\xbb\xbfselect 1;\n")
            self.assertEqual(check_encoding.main(["x"], root), 2)

    def test_real_list_runs_the_encoding_check(self) -> None:
        self.assertIn("python tools/check_encoding.py", run_all_tests.commands())


class GuardLiveCheck(unittest.TestCase):
    """begin writes a marker, end removes only its own marker and records the result."""

    def setUp(self) -> None:
        import guard_live_check
        self.tool = guard_live_check
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".claude" / "hooks").mkdir(parents=True)
        (self.root / ".claude" / "hooks" / "module_guard.py").write_text("x", encoding="utf-8")
        for name in ("jobs", "people"):
            (self.root / "modules" / name).mkdir(parents=True)
            (self.root / "modules" / name / "MODULE.md").write_text("x", encoding="utf-8")
        (self.root / "oversight").mkdir()
        (self.root / "oversight" / "STATUS.md").write_text("# STATUS\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def status(self) -> str:
        return (self.root / "oversight" / "STATUS.md").read_text(encoding="utf-8")

    def test_begin_then_end_blocked(self) -> None:
        self.assertEqual(self.tool.main(["x", "begin"], self.root), 0)
        self.assertEqual((self.root / ".agent-module").read_text(encoding="utf-8"), "jobs")
        self.assertEqual(self.tool.main(["x", "end", "blocked"], self.root), 0)
        self.assertFalse((self.root / ".agent-module").exists())
        self.assertFalse((self.root / ".guard-live-check").exists())
        self.assertIn("Proved on this computer", self.status())
        self.assertIn("blocked an edit outside the module", self.status())

    def test_end_not_blocked_fails_and_says_so(self) -> None:
        self.tool.main(["x", "begin"], self.root)
        self.assertEqual(self.tool.main(["x", "end", "not-blocked"], self.root), 2)
        self.assertFalse((self.root / ".agent-module").exists())
        self.assertIn("DID NOT BLOCK", self.status())

    def test_never_touches_a_marker_it_did_not_make(self) -> None:
        (self.root / ".agent-module").write_text("people", encoding="utf-8")
        self.assertEqual(self.tool.main(["x", "begin"], self.root), 3)
        self.assertEqual(self.tool.main(["x", "end", "blocked"], self.root), 3)
        self.assertEqual((self.root / ".agent-module").read_text(encoding="utf-8"), "people")

    def test_cannot_begin_without_a_guard_or_a_module(self) -> None:
        (self.root / ".claude" / "hooks" / "module_guard.py").unlink()
        self.assertEqual(self.tool.main(["x", "begin"], self.root), 3)
        self.assertFalse((self.root / ".agent-module").exists())

    def test_bad_words_change_nothing(self) -> None:
        self.tool.main(["x", "begin"], self.root)
        self.assertEqual(self.tool.main(["x", "end", "maybe"], self.root), 3)
        self.assertTrue((self.root / ".agent-module").exists())


class Setup(unittest.TestCase):
    def test_dry_run_changes_nothing_and_refuses_a_wrong_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = subprocess.run([sys.executable, str(ROOT / "tools" / "setup.py"), "--dry-run"],
                                 capture_output=True, text=True, cwd=tmp)
            self.assertIn("DRY RUN", out.stdout)
            self.assertEqual(list(Path(tmp).iterdir()), [])
        import setup as project_setup
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(project_setup.main(["x"], Path(tmp)), 3)
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
