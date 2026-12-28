# Offline CSV Cleaner

A small Python desktop utility for cleaning UTF-8 CSV files. It trims surrounding
whitespace, removes repeated records using a column you choose, and previews the
result before saving. The first occurrence is kept. Blank keys are retained and
reported. The original file is protected from overwrite.

## Windows setup

Install Python 3 with Tkinter, then run from this folder:

```powershell
python app.py
```

Choose a CSV, select its unique ID column, preview, then save a new file.
No network connection, account or third-party package is required.

## Behavior and limitations

- Uses comma-separated UTF-8 input with a header row.
- Compares keys after trimming whitespace and case folding.
- Rejects malformed rows and repeated or empty column names.
- Prefixes potentially formula-like exported cells with an apostrophe. This can
  change how negative numbers appear in spreadsheets. Review the output before
  importing it into another system.
- The tool loads the file into memory. Use a database or streaming tool for
  very large datasets.

## Verify

```powershell
python -m unittest -v
```

The included example uses synthetic records. For a custom workflow, the key
rules, output columns and acceptance cases should be agreed before work starts.
