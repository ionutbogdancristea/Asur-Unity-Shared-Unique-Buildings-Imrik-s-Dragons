"""Builds asur_unity.pack from the files in src/.

    python tools/build.py        -> build/asur_unity.pack

src/db/<table>.tsv        one TSV per DB table (columns must match tools/tables.py)
src/text/*.loc.tsv        localisation: key, text, tooltip
src/script/*.lua          campaign scripts (go to script/campaign/mod/)
"""
import csv
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

from pack_writer import db_table, loc_file, write_pack  # noqa: E402
from tables import TABLES  # noqa: E402

MOD = 'asur_unity'
TABLE_FILE = '!' + MOD  # file name of every table inside the pack; '!' sorts first, so these rows win conflicts


def parse_cell(field_type, text, where):
    try:
        if field_type in ('StringU8', 'OptionalStringU8'):
            return text
        if field_type in ('I32', 'I16', 'I64'):
            return int(text)
        if field_type == 'F32':
            return float(text)
        if field_type == 'Boolean':
            if text.lower() not in ('true', 'false'):
                raise ValueError('expected true or false')
            return text.lower() == 'true'
    except ValueError as e:
        sys.exit(f'{where}: bad {field_type} value {text!r} ({e})')
    sys.exit(f'{where}: unsupported field type {field_type}')


def read_tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]


def build_table(path):
    name = os.path.basename(path)[:-len('.tsv')]
    if name not in TABLES:
        sys.exit(f'{path}: no layout for table "{name}" in tools/tables.py')
    version, fields = TABLES[name]
    header, rows = read_tsv(path)
    expected = [f for f, _ in fields]
    if header != expected:
        sys.exit(f'{path}: columns must be exactly\n  {expected}\nbut are\n  {header}')
    parsed = []
    for n, row in enumerate(rows, start=2):
        row = row + [''] * (len(fields) - len(row))  # trailing empty cells
        if len(row) != len(fields):
            sys.exit(f'{path}:{n}: expected {len(fields)} columns, got {len(row)}')
        parsed.append([parse_cell(t, c, f'{path}:{n} ({f})') for (f, t), c in zip(fields, row)])
    data = db_table(name, version, [t for _, t in fields], parsed)
    return f'db/{name}_tables/{TABLE_FILE}', data, len(parsed)


def build():
    files = {}
    for path in sorted(glob.glob(os.path.join(ROOT, 'src', 'db', '*.tsv'))):
        internal, data, count = build_table(path)
        files[internal] = data
        print(f'  {internal}: {count} rows')

    entries = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'src', 'text', '*.loc.tsv'))):
        header, rows = read_tsv(path)
        if header != ['key', 'text', 'tooltip']:
            sys.exit(f'{path}: columns must be key, text, tooltip')
        entries += [(r[0], r[1], parse_cell('Boolean', r[2], path)) for r in rows]
    if entries:
        files[f'text/db/{TABLE_FILE}.loc'] = loc_file(entries)
        print(f'  text/db/{TABLE_FILE}.loc: {len(entries)} entries')

    for path in sorted(glob.glob(os.path.join(ROOT, 'src', 'script', '*.lua'))):
        internal = 'script/campaign/mod/' + os.path.basename(path)
        with open(path, 'rb') as f:
            files[internal] = f.read().replace(b'\r\n', b'\n')
        print(f'  {internal}')

    out_dir = os.path.join(ROOT, 'build')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, MOD + '.pack')
    write_pack(out, files)
    print(f'{MOD}.pack: {len(files)} files')


if __name__ == '__main__':
    build()
