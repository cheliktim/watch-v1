import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import watch

class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        mock = patch.multiple(watch, BASE=base, REPORT=base/"out.txt",
                              STATE=base/"state.json")
        mock.start()
        self.addCleanup(mock.stop)
        self.folder = base / "Входящие"
        self.folder.mkdir()

    def run_ok(self):
        self.assertEqual(watch.main("Входящие"), 0)
        return watch.REPORT.read_text(encoding="utf-8")

    def test_first(self):
        (self.folder/"a.txt").touch()
        (self.folder/".hidden").touch()
        (self.folder/"sub").mkdir()
        self.assertIn("Первая проверка. Файлов в папке: 1.", self.run_ok())

    def test_change(self):
        (self.folder/"a.txt").touch()
        first = self.run_ok()
        (self.folder/"a.txt").rename(self.folder/"b.txt")
        text = self.run_ok()
        self.assertTrue(text.startswith(first))
        self.assertIn("Появились: b.txt", text)
        self.assertIn("Исчезли: a.txt", text)

    def test_same(self):
        self.run_ok()
        self.assertIn("Ничего не изменилось.", self.run_ok())

    def test_missing(self):
        self.assertEqual(watch.main("НетПапки"), 3)
        self.assertIn("Папка не найдена", watch.REPORT.read_text(encoding="utf-8"))
