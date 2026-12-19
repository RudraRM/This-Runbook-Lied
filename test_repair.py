import unittest
import tempfile
from repair import Path, diagnose, parse

ticket = "Incident INC-73\nHTTP 404\nPath: /help.html"


class Repairs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "backup" / "help.html"
        self.source.parent.mkdir()
        self.source.write_bytes(b"hello")
        self.plan = diagnose(ticket, self.root, self.source)

    def test_restore(self):
        self.assertFalse(self.plan.target.exists())
        self.plan.apply()
        self.assertEqual(self.plan.target.read_bytes(), b"hello")
        self.assertRaises(ValueError, self.plan.apply)

    def test_changed_backup(self):
        self.source.write_bytes(b"changed")
        self.assertRaises(ValueError, self.plan.apply)

    def test_directory(self):
        p = diagnose("Ticket 12\nMissing directory\nPath: reports", self.root)
        p.apply()
        self.assertTrue(p.target.is_dir())

    def test_invalid(self):
        for path in ("../secret", "//host/file", "C:/file", ".ssh/key", "NUL", "x\nPath: y"):
            self.assertRaises(ValueError, parse, ticket.replace("/help.html", path))
        self.assertRaises(ValueError, parse, ticket.replace("404", "500"))

    def test_index(self):
        self.assertEqual(parse("INC-1 404 GET /docs/")[0], Path("docs/index.html"))
