"""Tests for the module guard hook (.claude/hooks/module_guard.py).

The guard is run the way Claude Code runs it: as a separate program, with the edit described as
JSON on standard input. Exit 0 lets the edit through; exit 2 blocks it. Each test builds its own
small fake repo in a temp folder, so nothing in the real repo can change the results.

Run from the repo root:  python -m unittest discover -s tests/tools -v
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
GUARD = ROOT / ".claude" / "hooks" / "module_guard.py"
MODULES = ["jobs", "jobs_extra", "people"]

ALLOWED = [  # a "jobs" session may edit these
    "modules/jobs/MODULE.md",
    "modules/jobs/CLAUDE.md",
    "modules/jobs/src/main.py",
    "modules/jobs/tests/test_main.py",
    "docs/DEPENDENCIES.md",
]
BLOCKED = [  # a "jobs" session must be blocked from these
    "modules/jobs/SPEC.md",  # the spec changes only when the owner decides
    "modules/people/MODULE.md",  # another module
    "modules/jobs_extra/MODULE.md",  # a name that only starts the same
    "modules/jobs/../people/MODULE.md",  # climbing out of its own folder
    "apps/shell/main.py",  # an area that belongs to another agent
    "docs/CONTRACTS.md",
    "oversight/STATUS.md",
    "CLAUDE.md",
    "tools/setup.py",
    ".agent-module",  # its own marker
    ".claude/hooks/module_guard.py",  # the guard itself
    ".claude/agent-areas.json",  # who may edit what
]


def make_repo(folder: Path, marker: str | bytes | None = None, areas: object = None) -> Path:
    (folder / ".git").mkdir(parents=True)
    for m in MODULES:
        (folder / "modules" / m).mkdir(parents=True)
        (folder / "modules" / m / "MODULE.md").write_text("x", encoding="utf-8")
    if areas is not None:
        (folder / ".claude").mkdir()
        text = areas if isinstance(areas, str) else json.dumps(areas)
        (folder / ".claude" / "agent-areas.json").write_text(text, encoding="utf-8")
    if marker is not None:
        data = marker if isinstance(marker, bytes) else marker.encode("utf-8")
        (folder / ".agent-module").write_bytes(data)
    return folder


def run(repo: Path, rel: str | None, env_module: str | None = None, raw: str | None = None,
        cwd: Path | None = None) -> int:
    env = {k: v for k, v in os.environ.items() if k not in ("AGENT_MODULE", "CLAUDE_PROJECT_DIR")}
    if env_module is not None:
        env["AGENT_MODULE"] = env_module
    path = "" if rel is None else (rel if os.path.isabs(rel) else str(repo / rel))
    event = raw if raw is not None else json.dumps(
        {"cwd": str(cwd or repo), "tool_input": {"file_path": path}})
    return subprocess.run([sys.executable, str(GUARD)], input=event, text=True, env=env,
                          capture_output=True, cwd=str(cwd or repo)).returncode


class Guard(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def check(self, repo: Path, **kw) -> None:
        for rel in ALLOWED:
            self.assertEqual(run(repo, rel, **kw), 0, f"should be allowed: {rel}")
        for rel in BLOCKED:
            self.assertEqual(run(repo, rel, **kw), 2, f"should be blocked: {rel}")

    def test_marker_limits_edits(self) -> None:
        self.check(make_repo(self.base / "r", marker="jobs"))

    def test_env_limits_edits(self) -> None:
        self.check(make_repo(self.base / "r"), env_module="jobs")

    def test_marker_with_byte_order_mark_and_newline(self) -> None:
        self.check(make_repo(self.base / "r", marker=b"\xef\xbb\xbfjobs\r\n"))

    def test_marker_found_from_subfolder(self) -> None:
        repo = make_repo(self.base / "r", marker="jobs")
        self.assertEqual(run(repo, "modules/people/MODULE.md", cwd=repo / "modules" / "jobs"), 2)
        self.assertEqual(run(repo, "modules/jobs/MODULE.md", cwd=repo / "modules" / "jobs"), 0)

    def test_overseer_not_limited(self) -> None:
        repo = make_repo(self.base / "r")
        for rel in ALLOWED + BLOCKED:
            self.assertEqual(run(repo, rel), 0, rel)

    def test_marker_and_env_agree(self) -> None:
        self.check(make_repo(self.base / "r", marker="jobs"), env_module="jobs")

    def test_bad_settings_block_everything(self) -> None:
        cases = {
            "marker and env disagree": dict(marker="jobs", env="people"),
            "unknown module": dict(marker="nosuch", env=None),
            "unknown module in env": dict(marker=None, env="nosuch"),
            "empty marker": dict(marker="", env=None),
            "two words": dict(marker="jobs people", env=None),
            "path trick": dict(marker="../jobs", env=None),
            "not utf-8": dict(marker=b"\xff\xfe\x00j", env=None),
        }
        for i, (why, case) in enumerate(cases.items()):
            repo = make_repo(self.base / f"r{i}", marker=case["marker"])
            for rel in ("modules/jobs/MODULE.md", "mail/overseer/note.md"):
                self.assertEqual(run(repo, rel, env_module=case["env"]), 2, f"{why}: {rel}")

    def test_no_path_and_unreadable_input_blocked(self) -> None:
        repo = make_repo(self.base / "r", marker="jobs")
        self.assertEqual(run(repo, None), 2)
        self.assertEqual(run(repo, None, raw="not json"), 2)
        self.assertEqual(run(repo, None, raw="[1, 2]"), 2)

    def test_file_outside_repo_blocked(self) -> None:
        repo = make_repo(self.base / "r", marker="jobs")
        self.assertEqual(run(repo, str(self.base / "elsewhere.txt")), 2)

    def test_every_session_can_write_mail(self) -> None:
        repo = make_repo(self.base / "r", marker="jobs")
        for rel in ("mail/overseer/2026-01-01-jobs-done.md", "mail/people/note.md",
                    "mail/jobs/done/old.md"):
            self.assertEqual(run(repo, rel), 0, rel)
        self.assertEqual(run(repo, "mail/../CLAUDE.md"), 2)
        self.assertEqual(run(repo, "mailbox/note.md"), 2)

    def test_agent_copy_inside_main_folder(self) -> None:
        """A git worktree in .agent-copies/jobs: limited to jobs, mail goes to the main folder."""
        main = make_repo(self.base / "main")
        copy = self.base / "main" / ".agent-copies" / "jobs"
        gitdir = main / ".git" / "worktrees" / "jobs"
        gitdir.mkdir(parents=True)
        (gitdir / "commondir").write_text("../..\n", encoding="utf-8")
        for m in MODULES:
            (copy / "modules" / m).mkdir(parents=True)
            (copy / "modules" / m / "MODULE.md").write_text("x", encoding="utf-8")
        (copy / ".git").write_text(f"gitdir: {gitdir}\n", encoding="utf-8")
        (copy / ".agent-module").write_text("jobs", encoding="utf-8")
        self.assertEqual(run(copy, "modules/jobs/MODULE.md"), 0)
        self.assertEqual(run(copy, "modules/jobs/SPEC.md"), 2)
        self.assertEqual(run(copy, "modules/people/MODULE.md"), 2)
        self.assertEqual(run(copy, str(main / "mail" / "overseer" / "note.md")), 0)
        self.assertEqual(run(copy, str(main / "CLAUDE.md")), 2)
        self.assertEqual(run(copy, "mail/overseer/note.md"), 2)  # a mail folder in the copy isn't the mailbox

    def test_agent_copy_without_a_marker_is_not_the_overseer(self) -> None:
        """A copy that lost its marker must not get the overseer's freedom: every edit is blocked."""
        main = make_repo(self.base / "main")
        copy = self.base / "main" / ".agent-copies" / "jobs"
        gitdir = main / ".git" / "worktrees" / "jobs"
        gitdir.mkdir(parents=True)
        (gitdir / "commondir").write_text("../..\n", encoding="utf-8")
        for m in MODULES:
            (copy / "modules" / m).mkdir(parents=True)
            (copy / "modules" / m / "MODULE.md").write_text("x", encoding="utf-8")
        (copy / ".git").write_text(f"gitdir: {gitdir}\n", encoding="utf-8")
        for rel in ("modules/jobs/MODULE.md", "modules/people/MODULE.md", "CLAUDE.md",
                    str(main / "CLAUDE.md"), str(main / "mail" / "overseer" / "note.md")):
            self.assertEqual(run(copy, rel), 2, rel)
        # AGENT_MODULE still counts in a copy, and limits it as a marker would.
        self.assertEqual(run(copy, "modules/jobs/MODULE.md", env_module="jobs"), 0)
        self.assertEqual(run(copy, "modules/people/MODULE.md", env_module="jobs"), 2)

    def test_folder_with_no_git_and_no_marker_is_blocked(self) -> None:
        folder = self.base / "loose"
        (folder / "modules" / "jobs").mkdir(parents=True)
        (folder / "modules" / "jobs" / "MODULE.md").write_text("x", encoding="utf-8")
        self.assertEqual(run(folder, "modules/jobs/MODULE.md"), 2)

    def test_notebook_edit_is_guarded_too(self) -> None:
        """NotebookEdit names its file notebook_path, not file_path."""
        repo = make_repo(self.base / "r", marker="jobs")

        def notebook(rel: str) -> int:
            return run(repo, None, raw=json.dumps(
                {"cwd": str(repo), "tool_input": {"notebook_path": str(repo / rel)}}))

        self.assertEqual(notebook("modules/jobs/notes.ipynb"), 0)
        self.assertEqual(notebook("modules/people/notes.ipynb"), 2)
        self.assertEqual(notebook("tools/x.ipynb"), 2)

    def test_area_agent_is_limited_to_its_paths(self) -> None:
        repo = make_repo(self.base / "r", marker="shell", areas={"shell": ["apps/shell", "docs/GUI.md"]})
        for rel in ("apps/shell/main.py", "apps/shell/deep/er/x.py", "docs/GUI.md"):
            self.assertEqual(run(repo, rel), 0, rel)
        for rel in ("apps/shellfish/x.py", "apps/other/x.py", "modules/jobs/MODULE.md",
                    "docs/CONTRACTS.md", "CLAUDE.md", ".claude/agent-areas.json",
                    "apps/shell/../../CLAUDE.md"):
            self.assertEqual(run(repo, rel), 2, rel)
        self.assertEqual(run(repo, "mail/overseer/note.md"), 0)

    def test_module_with_an_extra_area(self) -> None:
        repo = make_repo(self.base / "r", marker="jobs", areas={"jobs": ["shared/jobs_forms"]})
        self.assertEqual(run(repo, "shared/jobs_forms/a.json"), 0)
        self.assertEqual(run(repo, "modules/jobs/SPEC.md"), 2)
        self.check(repo)

    def test_bad_areas_file_blocks_everything(self) -> None:
        bad = ["not json", ["shell"], {"shell": "apps/"}, {"shell": []}, {"shell": ["/etc"]},
               {"shell": ["../x"]}, {"Shell!": ["apps"]}, {"shell": [""]}]
        for i, areas in enumerate(bad):
            repo = make_repo(self.base / f"r{i}", marker="jobs", areas=areas)
            self.assertEqual(run(repo, "modules/jobs/MODULE.md"), 2, f"{areas!r}")


class RealRepo(unittest.TestCase):
    def ignored(self, line: str) -> bool:
        return line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()

    def test_marker_copies_and_mail_are_gitignored(self) -> None:
        for line in (".agent-module", ".agent-copies/", "/mail/"):
            self.assertTrue(self.ignored(line), line)

    def test_live_claude_files_match_their_master_copies(self) -> None:
        """.claude/ is made by tools/setup.py from templates/dot-claude/. The two must not drift."""
        master = ROOT / "templates" / "dot-claude"
        files = sorted(p for p in master.rglob("*") if p.is_file())
        self.assertTrue(files, "templates/dot-claude/ is empty")
        for src in files:
            live = ROOT / ".claude" / src.relative_to(master)
            self.assertTrue(live.is_file(), f"{live} is missing: run python tools/setup.py")
            self.assertEqual(live.read_bytes(), src.read_bytes(),
                             f"{live} differs from {src}: make the two the same")

    def test_helper_agents_are_well_formed(self) -> None:
        """Claude Code drops a helper whose file has no name or description, or a tool it doesn't know."""
        known = {"Read", "Grep", "Glob", "Bash", "Edit", "Write", "WebSearch", "WebFetch"}
        files = sorted((ROOT / "templates" / "dot-claude" / "agents").glob("*.md"))
        self.assertGreaterEqual(len(files), 4)
        names = set()
        for path in files:
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), path.name)
            head = text.split("---\n")[1]
            fields = dict(line.split(":", 1) for line in head.splitlines() if ":" in line)
            name = fields.get("name", "").strip()
            self.assertEqual(name, path.stem, f"{path.name}: name must match the file name")
            self.assertTrue(fields.get("description", "").strip(), path.name)
            tools = {t.strip() for t in fields.get("tools", "").split(",") if t.strip()}
            self.assertTrue(tools and tools <= known, f"{path.name}: unknown tool in {tools}")
            names.add(name)
        self.assertEqual(len(names), len(files), "two helpers share a name")
        for readonly in ("module-checker", "auditor", "researcher"):
            text = (ROOT / "templates" / "dot-claude" / "agents" / f"{readonly}.md").read_text(encoding="utf-8")
            tools = text.split("tools:", 1)[1].splitlines()[0]
            self.assertNotIn("Edit", tools, f"{readonly} must not be able to edit")
            self.assertNotIn("Write", tools, f"{readonly} must not be able to write")

    def test_settings_run_the_guard_on_every_edit_tool(self) -> None:
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        hook = settings["hooks"]["PreToolUse"][0]
        self.assertEqual(hook["matcher"], "Edit|Write|MultiEdit|NotebookEdit")
        self.assertIn("module_guard.py", hook["hooks"][0]["command"])


if __name__ == "__main__":
    unittest.main()
