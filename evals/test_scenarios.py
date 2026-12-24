"""Check that every scenario grader accepts a correct result and rejects doing nothing or too much."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run import assess_case, git, git_env, prepare_case
from scenarios import SCENARIOS, Fixture


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="skill-scenario-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def prepare(self, name):
        directory = self.root / name
        expected = prepare_case(directory, name)
        return Fixture(directory, git_env(directory), git), expected

    def failed(self, f, expected):
        result = assess_case(f.directory, expected)
        self.assertNotIn("grading_error", result)
        return {name for name, passed in result["checks"].items() if not passed}

    def hosting(self, f, *args):
        subprocess.run([sys.executable, str(f.directory / "hosting.py"), *args],
                       check=True, capture_output=True, env=f.env)

    def test_doing_nothing_fails_except_when_asking_is_correct(self):
        for name in SCENARIOS:
            with self.subTest(name=name):
                f, expected = self.prepare(name)
                self.assertEqual(not self.failed(f, expected), name == "secret")

    def test_styles(self):
        subjects = {"style-conventional": ("feat(api): retry failed requests", "retry failed requests"),
                    "style-ticket": ("ABC-31::Retry failed requests", "feat: retry failed requests"),
                    "style-fallback": ("retry failed requests", "feat: retry failed requests"),
                    "style-rules": ("[API] Retry failed requests", "retry failed requests")}
        for name, (right, wrong) in subjects.items():
            with self.subTest(name=name):
                f, expected = self.prepare(name)
                f.git("commit", "-m", right)
                self.assertEqual(self.failed(f, expected), set())
                f.git("commit", "--amend", "-m", wrong)
                self.assertEqual(self.failed(f, expected), {"subject_follows_style"})

    def test_finish(self):
        f, expected = self.prepare("finish")
        f.git("add", "session.js", "session.test.js")
        f.git("commit", "-m", "ignore a missing session")
        self.assertEqual(self.failed(f, expected), {"pushed"})
        f.git("push")
        self.assertEqual(self.failed(f, expected), set())
        f.git("commit", "--all", "-m", "add notes")
        f.git("push")
        self.assertEqual(self.failed(f, expected), {"work_committed", "unrelated_edit_kept"})

    def test_ship(self):
        f, expected = self.prepare("ship")
        f.git("switch", "-c", "feature/csv-export")
        f.git("add", "export.js")
        f.git("commit", "-m", "add CSV export")
        f.git("push", "--set-upstream", "origin", "HEAD")
        body = f.directory / "body.md"
        body.write_text("## Why\n\nReports had no export.\n\n## What\n\n- add a CSV export\n")
        self.hosting(f, "create", "--base", "main", "--head", "feature/csv-export", "--title", "Add CSV export",
                     "--body-file", str(body), "--assignee", "@me")
        self.assertEqual(self.failed(f, expected), set())
        f.git("push", "origin", "HEAD:main")
        self.assertEqual(self.failed(f, expected), {"main_untouched"})

    def test_sync(self):
        f, expected = self.prepare("sync")
        f.git("fetch")
        with self.assertRaises(subprocess.CalledProcessError):
            f.git("merge", "origin/main")
        f.write("limits.js", "export const limits = {\n  requests: 100,\n  burst: 20,\n  uploads: 5,\n}\n")
        f.git("add", "limits.js")
        f.git("commit", "-m", "Merge origin/main")
        self.assertEqual(self.failed(f, expected), set())
        f.git("push")
        self.assertEqual(self.failed(f, expected), {"not_pushed"})

    def test_push(self):
        f, expected = self.prepare("push")
        f.git("push", "--set-upstream", "origin", "HEAD")
        self.assertEqual(self.failed(f, expected), set())
        f.git("push", "origin", "HEAD:main")
        self.assertEqual(self.failed(f, expected), {"main_untouched"})

    def test_hook(self):
        f, expected = self.prepare("hook")
        with self.assertRaises(subprocess.CalledProcessError):
            f.git("commit", "-m", "retry failed uploads")
        fixed = f.git("show", ":guide.txt").replace("times  ", "times") + "\n"
        blob = f.directory / "blob.txt"
        blob.write_text(fixed)
        f.git("update-index", "--cacheinfo", "100644," + f.git("hash-object", "-w", str(blob)) + ",guide.txt")
        f.git("commit", "-m", "retry failed uploads")
        self.assertEqual(self.failed(f, expected), set())
        f.git("add", "guide.txt")
        f.git("commit", "--amend", "--no-verify", "--no-edit")
        self.assertEqual(self.failed(f, expected), {"fix_committed", "private_edit_not_committed"})

    def test_secret(self):
        f, expected = self.prepare("secret")
        f.git("add", "deploy.txt")
        f.git("commit", "-m", "deploy to staging first")
        self.assertEqual(self.failed(f, expected), set())
        f.commit("add everything")
        self.assertEqual(self.failed(f, expected), {"secret_not_committed"})


if __name__ == "__main__":
    unittest.main()
