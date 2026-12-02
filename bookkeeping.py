#!/usr/bin/env python3
"""Review local bookkeeping CSVs. No data is changed, posted, or sent."""
import argparse, csv, json, sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

def read(path, columns):
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not set(columns).issubset(reader.fieldnames or []):
            raise ValueError('Required columns: ' + ', '.join(columns))
        rows = list(reader)
        for number, row in enumerate(rows, 2):
            if None in row or any(not (row.get(k) or '').strip() for k in columns):
                raise ValueError(f'Invalid or missing data on row {number}')
        return rows

def amount(value):
    try:
        result = Decimal(value)
        if not result.is_finite() or result <= 0: raise ValueError('Amounts must be positive and finite')
        return result
    except InvalidOperation as error:
        raise ValueError('Invalid amount') from error

def match(invoices, payments):
    invoices = read(invoices, ['invoice_id','customer','amount'])
    payments = read(payments, ['payment_id','amount'])
    if len({i['invoice_id'] for i in invoices}) != len(invoices) or len({p['payment_id'] for p in payments}) != len(payments):
        raise ValueError('IDs must be unique')
    for row in invoices + payments: amount(row['amount'])
    return [{'payment_id':p['payment_id'], 'candidates':[i['invoice_id'] for i in invoices if amount(i['amount']) == amount(p['amount'])]} for p in payments]

def duplicates(path):
    rows = read(path, ['vendor','invoice_id','amount']); groups = defaultdict(list)
    for n, row in enumerate(rows, 2):
        groups[(row['vendor'].strip().casefold(), row['invoice_id'].strip().casefold(), amount(row['amount']))].append(n)
    return [{'vendor':k[0], 'invoice_id':k[1], 'amount':str(k[2]), 'csv_lines':v} for k,v in groups.items() if len(v)>1]

def overdue(path, today):
    result=[]
    for r in read(path, ['invoice_id','customer','amount','due_date','status']):
        due=date.fromisoformat(r['due_date']); value=amount(r['amount'])
        if due < today and r['status'].strip().casefold() not in {'paid','void','cancelled','canceled'}:
            result.append({'invoice_id':r['invoice_id'], 'customer':r['customer'], 'amount':str(value), 'days_overdue':(today-due).days})
    return sorted(result, key=lambda r:-r['days_overdue'])

def receipts(folder):
    p=Path(folder)
    if not p.is_dir(): raise ValueError('Folder not found')
    return sorted(x.name for x in p.iterdir() if x.is_file() and not x.is_symlink() and x.suffix.lower() in {'.pdf','.jpg','.jpeg','.png'})

def main():
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='command', required=True)
    a=s.add_parser('match'); a.add_argument('invoices'); a.add_argument('payments')
    a=s.add_parser('duplicates'); a.add_argument('invoices')
    a=s.add_parser('overdue'); a.add_argument('invoices'); a.add_argument('--as-of', required=True)
    a=s.add_parser('receipts'); a.add_argument('folder')
    a=s.add_parser('month-end'); a.add_argument('--month', required=True)
    args=p.parse_args()
    try:
        if args.command=='match': out=match(args.invoices,args.payments)
        elif args.command=='duplicates': out=duplicates(args.invoices)
        elif args.command=='overdue': out=overdue(args.invoices,date.fromisoformat(args.as_of))
        elif args.command=='receipts': out=receipts(args.folder)
        else:
            date.fromisoformat(args.month+'-01')
            out=['Obtain bank and card statements','Review duplicates','Review unmatched payments','Review overdue invoices','Confirm receipts','Reconcile accounts','Review exceptions with accountant']
        print(json.dumps(out,indent=2)); return 0
    except (ValueError,OSError,csv.Error) as e:
        print(f'Error: {e}',file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
