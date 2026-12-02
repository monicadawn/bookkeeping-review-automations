# Bookkeeping review automation examples

Five small command-line examples to help prepare bookkeeping information for human review. They use local sample files and do not require an account, API key, or AI service. They do not connect to QuickBooks, send messages, modify original files, reconcile accounts, or post accounting entries.

Requires Python 3.9 or later; no external packages.

## Try the examples

Run from the repository folder:

```bash
python bookkeeping.py match samples/invoices.csv samples/payments.csv
python bookkeeping.py duplicates samples/invoices.csv
python bookkeeping.py overdue samples/invoices.csv --as-of 2027-01-10
python bookkeeping.py receipts samples
python bookkeeping.py month-end --month 2027-01
python -m unittest discover -s tests -v
```

## What each tool does

- Invoice matching suggests candidates using exact positive amount only. Multiple payments may suggest the same invoice. It does not confirm a match, handle splits or batches, or check customers, dates, fees, or refunds.
- Duplicate detection finds identical normalized vendor, invoice ID, and amount combinations. Similar but nonidentical entries may be missed. It never deletes records.
- Overdue invoices lists past-due invoices excluding paid, void, and canceled statuses. The amount must represent the appropriate outstanding balance; partial payments are not calculated. It does not draft or send messages.
- Receipt inventory lists PDF and image filenames in one folder. It does not read, extract, rename, upload, or organize receipts.
- Month-end checklist prints a generic checklist. It does not verify completion.

Edit the sample files or supply CSVs with the same headers and YYYY-MM-DD dates. Run `python bookkeeping.py COMMAND --help` for inputs. Reports go to your terminal. Review results before use. Use fictional data in public repositories and keep actual financial data private. These examples are not accounting or tax advice.
