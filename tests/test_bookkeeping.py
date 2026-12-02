import tempfile, unittest
from datetime import date
from pathlib import Path
import bookkeeping as b

class Tests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(b.match('samples/invoices.csv','samples/payments.csv')[0]['candidates'], ['INV-001'])
    def test_overdue(self):
        self.assertEqual(b.overdue('samples/invoices.csv',date(2027,1,10))[0]['days_overdue'],9)
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.csv'; p.write_text('vendor,invoice_id,amount\nA,123,5.00\na,123,5.0\n')
            self.assertEqual(b.duplicates(p)[0]['csv_lines'],[2,3])
    def test_bad_amount(self):
        with self.assertRaises(ValueError): b.amount('NaN')
    def test_receipts(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'receipt.pdf').touch(); (Path(d)/'other.txt').touch()
            self.assertEqual(b.receipts(d),['receipt.pdf'])

if __name__=='__main__': unittest.main()
