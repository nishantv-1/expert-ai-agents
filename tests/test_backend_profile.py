"""Offline instruction-contract checks; no model calls or claim of expertise."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "profiles/backend.md"


class BackendProfileTests(unittest.TestCase):
    def setUp(self):
        self.text = PROFILE.read_text(encoding="utf-8")
        self.sections = {}
        for section in self.text.split("\n## ")[1:]:
            title, _, body = section.partition("\n")
            self.sections[title] = body

    def test_concise_profile_covers_requested_backend_scope(self):
        self.assertLessEqual(len(self.text.split()), 1000)
        for topic in ("NestJS", "TypeScript", "PostgreSQL", "Prisma", "SOLID",
                      "API design", "security", "Debugging"):
            with self.subTest(topic=topic):
                self.assertIn(topic, self.text)
        self.assertIn("not evidence of proven expertise", self.text)
        self.assertIn("does not change Phase 1 authorization", self.text)

    def test_knowledge_links_resolve_inside_this_repository(self):
        selection = self.sections["File-based knowledge selection"]
        links = re.findall(r"\]\(([^)]+)\)", selection)
        self.assertGreaterEqual(len(links), 1)
        for link in links:
            target = (PROFILE.parent / link).resolve()
            with self.subTest(link=link):
                self.assertTrue(target.is_relative_to(ROOT))
                self.assertTrue(target.is_file())
        for source in ("AGENTS.md", "package.json", "prisma/schema.prisma", "tests"):
            self.assertIn(source, selection)

    def test_readiness_and_completion_require_evidence(self):
        ready = self.sections["Definition of Ready"]
        for required in ("authorized repository", "branch/base", "acceptance criteria", "stop implementation"):
            self.assertIn(required, ready)
        done = self.sections["Engineering Definition of Done"]
        for check in ("build", "typecheck", "lint", "Prettier", "unit", "integration", "API",
                      "NOT RUN", "BLOCKED", "Self-review", "git diff --check", "commit SHA"):
            with self.subTest(check=check):
                self.assertIn(check, done)
        self.assertIn("do not claim full DoD success", done)

    def test_incident_capture_requires_root_cause_fix_evidence_and_status(self):
        capture = self.sections["Mandatory resolved-incident capture"]
        for field in ("Root cause", "Failed attempts", "Fix", "evidence", "Verification commands/results",
                      "VERIFIED", "PARTIAL", "NOT VERIFIED", "rather than duplicating"):
            with self.subTest(field=field):
                self.assertIn(field, capture)
        self.assertIn("Do not invent an incident", capture)


if __name__ == "__main__":
    unittest.main()
