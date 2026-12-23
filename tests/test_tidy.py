import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import tidy


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()

    def put(self, name, data="x", when=None):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        if when:
            os.utime(path, (when, when))
        return path

    def run_cli(self, *args):
        out = StringIO()
        with redirect_stdout(out):
            code = tidy.main([args[0], str(self.root), *args[1:]])
        return code, out.getvalue()

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_text(encoding="utf-8") for p in tidy.files_in(self.root)}


class Duplicates(Base):
    def test_only_equal_content(self):
        self.put("a.txt", "одно"); self.put("b/a.txt", "одно"); self.put("c.txt", "друг")
        same_start = "я" * 70000
        self.put("d.bin", same_start + "1"); self.put("e.bin", same_start + "2")
        groups = tidy.find_duplicates(self.root)
        self.assertEqual([{p.name for p in g} for g in groups], [{"a.txt"}])

    def test_keeps_original_not_copy(self):
        self.put("фото (1).jpg", "данные", when=100); self.put("фото.jpg", "данные", when=200); self.put("фото — копия.jpg", "данные", when=50)
        self.assertEqual(tidy.find_duplicates(self.root)[0][0].name, "фото.jpg")

    def test_empty_links_and_hidden_ignored(self):
        self.put("1", ""); self.put("2", ""); a = self.put("a", "z"); self.put(".скрытый", "z")
        try:
            os.link(a, self.root / "hard")
        except OSError:
            pass
        (self.root / "soft").symlink_to(a)
        self.assertEqual(tidy.find_duplicates(self.root), [])

    def test_plan_changes_nothing(self):
        self.put("a", "z"); self.put("b", "z")
        before = self.snapshot()
        code, out = self.run_cli("dupes")
        self.assertEqual((code, self.snapshot()), (0, before))
        self.assertFalse((self.root / tidy.SERVICE).exists())
        self.assertIn("--apply", out)

    def test_apply_and_undo(self):
        self.put("a", "z"); self.put("папка/b", "z"); self.put("папка/c", "другое")
        before = self.snapshot()
        self.run_cli("dupes", "--apply")
        self.assertEqual(len(self.snapshot()), 2)
        self.run_cli("undo")
        self.assertEqual(self.snapshot(), before)


class Sorting(Base):
    def test_sort_and_undo(self):
        self.put("a.JPG"); self.put("b.pdf"); self.put("без расширения"); self.put("внутри/c.jpg")
        before = self.snapshot()
        self.run_cli("sort", "--apply")
        self.assertEqual(set(self.snapshot()), {"Фото/a.JPG", "Документы/b.pdf", "Прочее/без расширения", "внутри/c.jpg"})
        self.run_cli("undo")
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.root / "Фото").exists())

    def test_never_overwrites(self):
        self.put("a.jpg", "новый"); self.put("Фото/a.jpg", "старый")
        self.run_cli("sort", "--apply")
        self.assertEqual(self.snapshot(), {"Фото/a.jpg": "старый", "Фото/a (2).jpg": "новый"})

    def test_undo_does_not_overwrite(self):
        self.put("a.jpg", "1")
        self.run_cli("sort", "--apply")
        self.put("a.jpg", "2")
        code, _ = self.run_cli("undo")
        self.assertEqual(code, 1)
        self.assertEqual(self.snapshot(), {"a.jpg": "2", "Фото/a.jpg": "1"})

    def test_home_is_protected(self):
        with self.assertRaises(SystemExit):
            tidy.main(["sort", str(Path.home()), "--apply"])


if __name__ == "__main__":
    unittest.main()
