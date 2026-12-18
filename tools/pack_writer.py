"""Minimal writer for Total War: WARHAMMER III mod packs (PFH5): DB tables, loc files, scripts.

Output is deterministic: the same inputs always give a byte-identical pack, so rebuilds
don't show up as changes in git.
"""
import struct
import uuid


def _str_u8(s):  # u16 length + UTF-8 bytes
    b = s.encode('utf-8')
    return struct.pack('<H', len(b)) + b


def _opt_str_u8(s):  # bool flag + StringU8
    return b'\x00' if s == '' else b'\x01' + _str_u8(s)


def _encode(field_type, value):
    if field_type == 'StringU8':
        return _str_u8(value)
    if field_type == 'OptionalStringU8':
        return _opt_str_u8(value)
    if field_type == 'I32':
        return struct.pack('<i', value)
    if field_type == 'F32':
        return struct.pack('<f', value)
    if field_type == 'Boolean':
        return b'\x01' if value else b'\x00'
    raise ValueError(f'unsupported field type {field_type}')


def db_table(name, version, field_types, rows):
    """Binary DB table. `name` only seeds the table GUID (kept stable between builds)."""
    out = bytearray(b'\xFD\xFE\xFC\xFF')
    guid = str(uuid.uuid5(uuid.NAMESPACE_URL, 'asur_unity/' + name))
    out += struct.pack('<H', len(guid)) + guid.encode('utf-16-le')
    if version > 0:
        out += b'\xFC\xFD\xFE\xFF' + struct.pack('<i', version)
    out += b'\x01' + struct.pack('<I', len(rows))
    for row in rows:
        assert len(row) == len(field_types), (name, row)
        for field_type, value in zip(field_types, row):
            out += _encode(field_type, value)
    return bytes(out)


def loc_file(entries):
    """Binary .loc file from (key, text, tooltip) entries."""
    def u16(t):
        return struct.pack('<H', len(t)) + t.encode('utf-16-le')
    body = b''.join(u16(k) + u16(v) + (b'\x01' if tip else b'\x00') for k, v, tip in entries)
    return b'\xff\xfeLOC\x00' + struct.pack('<iI', 1, len(entries)) + body


def write_pack(path, files):
    """files: {internal/path: bytes}. Writes an uncompressed PFH5 pack of type Mod, no timestamps."""
    items = sorted(((p.replace('/', '\\'), d) for p, d in files.items()), key=lambda x: x[0].lower())
    index = b''.join(struct.pack('<I', len(d)) + b'\x00' + p.encode('utf-8') + b'\x00' for p, d in items)
    header = b'PFH5' + struct.pack('<IIIIII', 3, 0, 0, len(items), len(index), 0)
    with open(path, 'wb') as f:
        f.write(header + index + b''.join(d for _, d in items))
