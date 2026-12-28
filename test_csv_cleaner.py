import csv
import io
import unittest
from csv_cleaner import clean, export, safe_cell


class CleanerTests(unittest.TestCase):
    def test_deduplicate_and_preserve_blank_keys(self):
        headers, rows, stats = clean("ID,Name\r\n A , First \r\na,Second\r\n,Blank\r\n,Other\r\n", "ID")
        self.assertEqual(headers, ["ID", "Name"])
        self.assertEqual(rows, [["A", "First"], ["", "Blank"], ["", "Other"]])
        self.assertEqual(stats, {"kept": 3, "duplicates_removed": 1, "blank_keys_kept": 2})

    def test_multiline_and_quotes(self):
        headers, rows, _ = clean('id,text\n1,"hello, world\n""again"""\n', "id")
        self.assertEqual(rows[0][1], 'hello, world\n"again"')
        self.assertEqual(list(csv.reader(io.StringIO(export(headers, rows))))[1], rows[0])

    def test_invalid_input(self):
        for text, key in [("", "id"), ("id,id\n1,2", "id"), ("id,name\n1", "id"),
                          ("id\n1", "missing"), ('id,text\n1,"broken', "id")]:
            with self.assertRaises((ValueError, csv.Error)):
                clean(text, key)

    def test_formula_export(self):
        for value in ("=1+1", " +SUM(A1)", "@cmd", "-1", "\ttext"):
            self.assertTrue(safe_cell(value).startswith("'"))
        self.assertEqual(safe_cell("ordinary"), "ordinary")


if __name__ == "__main__":
    unittest.main()
