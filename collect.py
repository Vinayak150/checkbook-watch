"""Publish only sorted fingerprints of a public open-checkbook snapshot."""
import csv
import hashlib
import io
import json
import time
from collections import defaultdict
from decimal import Decimal
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

START = 1797626750
DAY = 86400
FIELDS = 'vendor_name,invoice_number,invoice_date,check_date,source_doc_type,source_document,line_number,line_item_amount,invoice_status,payment_status'
URL = 'https://data.brla.gov/resource/7qhq-wwsg.csv?' + urlencode({
    '$select': FIELDS, '$order': ':id', '$limit': 200000,
    '$where': 'invoice_date >= "2026-01-01" AND invoice_date < "2026-12-19"'})


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def extract(raw):
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    if next(reader) != FIELDS.split(','):
        raise ValueError('schema changed')
    groups = defaultdict(list)
    count = 0
    for row in reader:
        count += 1
        if len(row) != 10 or row[8] not in ('P', 'V'):
            raise ValueError('unexpected row')
        if row[0].strip() and row[1].strip():
            groups[fingerprint(row[:2])].append(row)
    if not 60000 <= count < 200000:
        raise ValueError('check source coverage')
    result = []
    for key, rows in groups.items():
        if len({(r[2], r[8]) for r in rows}) != 1 or len({r[6] for r in rows}) != len(rows):
            continue
        items = sorted((r[2], r[4], r[5], r[6], str(Decimal(r[7]).normalize())) for r in rows)
        result.append(fingerprint([key, fingerprint(items), rows[0][8]]))
    return sorted(result)


def main():
    day, offset = divmod(int(time.time()) - START, DAY)
    if not 0 <= day <= 30 or (day and offset > 21600):
        return
    path = Path('observations') / f'{day:02}.txt'
    if path.exists():
        return
    with urlopen(URL, timeout=120) as response:
        modified = int(parsedate_to_datetime(response.headers['Last-Modified']).timestamp())
        if response.headers.get('X-SODA2-Data-Out-Of-Date','').lower() != 'false':
            raise ValueError('out of date')
        raw = response.read(40000001)
    now = int(time.time())
    if len(raw)>40000000 or not -300 <= now-modified <= 259200:
        raise ValueError('size or age')
    if day and not 0 <= now-START-day*DAY <= 21600:
        raise ValueError('outside observation window')
    hashes = extract(raw)
    meta = dict(day=day, at=now, modified=modified, source=hashlib.sha256(raw).hexdigest(),
                records=len(hashes))
    path.parent.mkdir(exist_ok=True)
    with path.open('x') as f:
        f.write(json.dumps(meta)+'\n'+'\n'.join(hashes)+'\n')
    print(day, len(hashes))


if __name__ == '__main__':
    main()
