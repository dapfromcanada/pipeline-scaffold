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
import check_module_docs  # noqa: E402
import new_module  # noqa: E402
import run_all_tests  # noqa: E402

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

    def test_merge_and_revert_are_skipped(self) -> None:
        self.assertEqual(check_commit_message.problems("Merge branch 'jobs/work'"), [])
        self.assertEqual(check_commit_message.problems('Revert "Fix the thing"'), [])


class ModuleDocs(unittest.TestCase):
    def test_code_without_doc_is_caught(self) -> None:
        files = ["modules/jobs/src/a.py", "modules/people/MODULE.md", "tools/x.py"]
        self.assertEqual(check_module_docs.modules_touched(files), {"jobs"})

    def test_doc_alone_is_not_code(self) -> None:
        self.assertEqual(check_module_docs.modules_touched(["modules/jobs/MODULE.md"]), set())

    def test_no_doc_escape_needs_a_reason(self) -> None:
        self.assertTrue(check_module_docs.NO_DOC.search("x [no-doc: typo only]"))
        self.assertFalse(check_module_docs.NO_DOC.search("x [no-doc:]"))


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
