import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestFspAudit(unittest.TestCase):
    def test_valid_room_hub_passes_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "AGENTS.md").write_text(
                "---\nupdated: 2026-12-20\n---\n\n# Demo\n\n## Workspaces\n"
                "docs/ (read-only)\n\n## Routing Table\nSee `docs/` and `work/`.\n\n"
                "## Naming Conventions\n- kebab-case\n",
                encoding="utf-8",
            )
            (p / "docs").mkdir()
            (p / "docs" / "CONTEXT.md").write_text("# Docs\n\n## What to Avoid\n- Drift\n", encoding="utf-8")
            (p / "work").mkdir()
            (p / "work" / "CONTEXT.md").write_text("# Work\n", encoding="utf-8")

            r = run_script("fsp_audit.py", str(p), "--json", "--strict")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            data = json.loads(r.stdout)
            self.assertTrue(data["passed"])
            self.assertEqual(data["form"], "room-hub")
            self.assertEqual(data["errors"], [])

    def test_missing_entry_and_broken_link_fail_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "README.md").write_text("# Demo\nSee [missing](does-not-exist.md).\n", encoding="utf-8")
            r = run_script("fsp_audit.py", str(p), "--json", "--strict")
            self.assertEqual(r.returncode, 1)
            data = json.loads(r.stdout)
            self.assertFalse(data["passed"])
            self.assertEqual(len(data["broken_links"]), 1)

    def test_oversized_entry_fails_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            lines = ["---\nupdated: 2026-12-20\n---"] + [f"line {i}" for i in range(65)]
            (p / "AGENTS.md").write_text("\n".join(lines), encoding="utf-8")
            r = run_script("fsp_audit.py", str(p), "--strict")
            self.assertEqual(r.returncode, 1)


class TestFspValidate(unittest.TestCase):
    def test_valid_pipeline_handoffs_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for name in ("01_research", "02_draft"):
                (p / name / "output").mkdir(parents=True)
            (p / "01_research" / "CONTEXT.md").write_text(
                "# Stage 01\n\n## Inputs\n| File | Source | Layer |\n|---|---|---|\n| brief.md | _config/ | 3 |\n\n"
                "## Process\n1. Research\n\n## Outputs\n| File | Destination |\n|---|---|\n| research.md | output/ |\n",
                encoding="utf-8",
            )
            (p / "02_draft" / "CONTEXT.md").write_text(
                "# Stage 02\n\n## Inputs\n| File | Source | Layer |\n|---|---|---|\n"
                "| research.md | 01_research/output/ | 4 |\n\n"
                "## Process\n1. Draft\n\n## Outputs\n| File | Destination |\n|---|---|\n| draft.md | output/ |\n",
                encoding="utf-8",
            )
            (p / "01_research" / "output" / "check.md").write_text("pass\n", encoding="utf-8")

            r = run_script("fsp_validate.py", str(p), "--json", "--strict")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            data = json.loads(r.stdout)
            self.assertTrue(data["passed"])
            self.assertEqual(data["handoffs"][0]["status"], "pass")

    def test_broken_handoff_and_failed_check_fail_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for name in ("01_research", "02_draft"):
                (p / name / "output").mkdir(parents=True)
            (p / "01_research" / "CONTEXT.md").write_text(
                "# Stage 01\n\n## Inputs\n- brief\n\n## Process\n1. Go\n\n"
                "## Outputs\n| File | Destination |\n|---|---|\n| research_notes.md | output/ |\n",
                encoding="utf-8",
            )
            (p / "02_draft" / "CONTEXT.md").write_text(
                "# Stage 02\n\n## Inputs\n| File | Source | Layer |\n|---|---|---|\n"
                "| research-notes.md | 01_research/output/ | 4 |\n\n"
                "## Process\n1. Draft\n\n## Outputs\n| File | Destination |\n|---|---|\n| draft.md | output/ |\n",
                encoding="utf-8",
            )
            (p / "01_research" / "output" / "check.md").write_text("fail: missing citations\n", encoding="utf-8")

            r = run_script("fsp_validate.py", str(p), "--json", "--strict")
            self.assertEqual(r.returncode, 1)
            data = json.loads(r.stdout)
            self.assertEqual(data["handoffs"][0]["status"], "fail")
            self.assertTrue(any("check.md" in e for e in data["errors"]))


class TestFspIndex(unittest.TestCase):
    def test_generate_and_check_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "alpha.md").write_text(
                "---\ntitle: Alpha Note\ndescription: First note\nstatus: active\n---\n\n# Ignored\n",
                encoding="utf-8",
            )
            (p / "beta.md").write_text("# Beta Heading\n\nBody.\n", encoding="utf-8")

            r1 = run_script("fsp_index.py", str(p))
            self.assertEqual(r1.returncode, 0)
            idx = (p / "_index.md").read_text(encoding="utf-8")
            self.assertIn("[Alpha Note](alpha.md) -- First note (active)", idx)
            self.assertIn("[Beta Heading](beta.md)", idx)

            r2 = run_script("fsp_index.py", str(p), "--check")
            self.assertEqual(r2.returncode, 0)

    def test_refuses_to_overwrite_hand_authored_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            hand = "# Custom Org Chart\n\nHand-written prose.\n"
            (p / "_index.md").write_text(hand, encoding="utf-8")
            (p / "note.md").write_text("# Note\n", encoding="utf-8")

            r1 = run_script("fsp_index.py", str(p))
            self.assertEqual(r1.returncode, 1)
            self.assertEqual((p / "_index.md").read_text(encoding="utf-8"), hand)

            r2 = run_script("fsp_index.py", str(p), "--force")
            self.assertEqual(r2.returncode, 0)
            self.assertIn("<!-- generated by fsp_index.py", (p / "_index.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
