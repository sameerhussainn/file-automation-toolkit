import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from file_toolkit import apply_plan, category_for, clean_name, find_duplicates, plan_organise  # noqa: E402


class TestToolkit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "Photo One.JPG").write_bytes(b"img")
        (self.dir / "notes.md").write_text("hello")
        (self.dir / "script.py").write_text("print(1)")
        (self.dir / "copy-of-notes.md").write_text("hello")

    def tearDown(self):
        self.tmp.cleanup()

    def test_categories(self):
        self.assertEqual(category_for(Path("a.png")), "images")
        self.assertEqual(category_for(Path("a.py")), "code")
        self.assertEqual(category_for(Path("a.xyz")), "other")

    def test_clean_name(self):
        self.assertEqual(clean_name("My Report (final)!.PDF"), "my-report-final.pdf")

    def test_plan_and_apply_with_rename(self):
        plan = plan_organise(self.dir, rename=True)
        self.assertEqual(apply_plan(plan), 4)
        self.assertTrue((self.dir / "images" / "photo-one.jpg").exists())
        self.assertTrue((self.dir / "code" / "script.py").exists())

    def test_never_overwrites(self):
        (self.dir / "documents").mkdir()
        (self.dir / "documents" / "notes.md").write_text("existing")
        apply_plan(plan_organise(self.dir))
        self.assertEqual((self.dir / "documents" / "notes.md").read_text(), "existing")

    def test_find_duplicates(self):
        dupes = find_duplicates(self.dir)
        self.assertEqual(len(dupes), 1)
        names = {p.name for ps in dupes.values() for p in ps}
        self.assertEqual(names, {"notes.md", "copy-of-notes.md"})


if __name__ == "__main__":
    unittest.main()
