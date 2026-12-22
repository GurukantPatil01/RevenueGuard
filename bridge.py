"""Attach positive INR allocations from a Close the Books export to a scoped ledger."""
import csv, gzip, json, sys
from decimal import Decimal
from pathlib import Path

def merge(ledger, source):
    invoices = {x['id']: x for x in ledger}
    if not invoices or len(invoices) != len(ledger):
        raise ValueError("Expected unique invoice IDs")
    for x in ledger:
        x["payments"] = []
        x.pop("approved", None)
    seen = set()
    skipped = 0
    reader = csv.DictReader(source)
    if not {'bank_txn_id','item_id','amount','exception'} <= set(reader.fieldnames or []):
        raise ValueError("Missing pipeline columns")
    for r in reader:
        key = r['item_id']
        if key not in invoices:
            skipped += 1
            continue
        ref = r['bank_txn_id']
        if not ref.strip() or (key,ref) in seen:
            raise ValueError(f"Invalid or duplicate allocation {ref} / {key}")
        seen.add((key,ref))
        n = Decimal(r['amount'])*100
        if not n.is_finite() or n <= 0 or n != int(n) or n > 10**12:
            raise ValueError(f"Expected a positive INR receipt in rupees with at most two decimal places for {ref}")
        invoices[key]['payments'].append(dict(ref=ref, amount=int(n), exception=r['exception']))
    if not seen:
        raise ValueError("No matching invoice IDs")
    print(f"{len(seen)} allocations imported, {skipped} out-of-scope rows skipped", file=sys.stderr)
    return ledger

if __name__ == '__main__':
    _, ledger, source, target = sys.argv
    with (gzip.open if source.endswith('.gz') else open)(source,'rt',encoding='utf-8-sig',newline='') as f:
        result = merge(json.loads(Path(ledger).read_text(encoding='utf8')),f)
    with open(target,'x',encoding='utf8') as out:
        json.dump(result,out,indent=2)
