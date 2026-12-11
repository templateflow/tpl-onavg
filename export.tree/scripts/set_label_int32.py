"""Copy a label GIFTI file with its label data stored as NIFTI_TYPE_INT32.

The GIFTI 1.0 format (section 13.3, "Label File") stores the values of DataArrays with Intent
NIFTI_INTENT_LABEL as NIFTI_TYPE_INT32. This script rewrites, in each such DataArray stored as
NIFTI_TYPE_UINT8, the DataType attribute and the data (the same values as int32, with the same
encoding and byte order). Every other byte of the file is kept: the metadata, the label table,
the other attributes and the layout of the XML. The script stops on a DataArray whose values
it cannot read (external files, ASCII encoding, floating-point labels).

Usage: python set_label_int32.py IN_FILE OUT_FILE
"""

import base64
import re
import sys
import zlib

import numpy as np

ARRAY = re.compile(r'(<DataArray\b[^>]*>)(.*?)(</DataArray>)', re.S)
DATA = re.compile(r'(<Data>)(.*?)(</Data>)', re.S)


def attr(tag, name):
    found = re.findall(rf'\b{name}="([^"]*)"', tag)
    if len(found) != 1:
        raise SystemExit(f'{src}: DataArray has {len(found)} {name} attributes')
    return found[0]


def recode(match):
    tag, body, end = match.groups()
    if attr(tag, 'Intent') != 'NIFTI_INTENT_LABEL':
        return match.group(0)
    dtype = attr(tag, 'DataType')
    if dtype == 'NIFTI_TYPE_INT32':
        return match.group(0)
    if dtype != 'NIFTI_TYPE_UINT8':
        raise SystemExit(f'{src}: label DataArray stored as {dtype}')
    encoding = attr(tag, 'Encoding')
    if encoding not in ('GZipBase64Binary', 'Base64Binary') or attr(tag, 'ExternalFileName'):
        raise SystemExit(f'{src}: label DataArray with encoding {encoding} or an external file')
    order = {'LittleEndian': '<', 'BigEndian': '>'}[attr(tag, 'Endian')]
    data = DATA.findall(body)
    if len(data) != 1:
        raise SystemExit(f'{src}: DataArray with {len(data)} Data elements')
    raw = base64.b64decode(data[0][1])
    if encoding == 'GZipBase64Binary':
        raw = zlib.decompress(raw)
    count = 1
    for d in range(int(attr(tag, 'Dimensionality'))):
        count *= int(attr(tag, f'Dim{d}'))
    values = np.frombuffer(raw, dtype='u1')
    if values.size != count:
        raise SystemExit(f'{src}: {values.size} values for {count} elements')
    new = values.astype(order + 'i4').tobytes()
    if encoding == 'GZipBase64Binary':
        new = zlib.compress(new)
    payload = base64.b64encode(new).decode('ascii')
    tag = re.sub(r'\bDataType="NIFTI_TYPE_UINT8"', 'DataType="NIFTI_TYPE_INT32"', tag)
    body = DATA.sub(lambda m: m.group(1) + payload + m.group(3), body)
    return tag + body + end


src, out = sys.argv[1:3]
with open(src, 'rb') as f:
    text = f.read().decode('utf-8')
if not ARRAY.search(text):
    raise SystemExit(f'{src}: no DataArray')
result = ARRAY.sub(recode, text)
with open(out, 'wb') as f:
    f.write(result.encode('utf-8'))
