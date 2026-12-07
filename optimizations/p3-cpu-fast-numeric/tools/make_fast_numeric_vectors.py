import os
import random
import struct
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
ROOT = Path(os.environ.get('COURSE_ROOT', PROJECT / 'sources')).resolve()
sys.path[:0] = [str(ROOT / 'shared/python')]
from soc_ai_labs.rtl_oracle import int32_scale_to_q5_11, q22_requantize_int8

random.seed(20261207)
out = Path(os.environ.get('P3_RTL_WORK', Path(tempfile.gettempdir()) / 'p3-fast-numeric'))
out.mkdir(parents=True, exist_ok=True)

scales = [2**-16, 2**-12, 2**-6, 2**-1, 1.0, 2.0, 2**6, 2**16]
for _ in range(200):
    scales.append(2 ** random.uniform(-16, 16))
scales = [struct.unpack('<f', struct.pack('<f', s))[0] for s in scales
          if 2**-16 <= s <= 2**16]

q5_lines = []
values = [0, 1, -1, 32767, -32768, 2**31 - 1, -2**31, 12345, -12345]
values += [random.randint(-2**31, 2**31 - 1) for _ in range(20000)]
for v in values:
    s = random.choice(scales)
    try:
        expected = int32_scale_to_q5_11(v, s)
    except ValueError:
        continue
    q5_lines.append(
        f'{v & 0xffffffff:08x} '
        f'{struct.unpack("<I", struct.pack("<f", s))[0]:08x} {expected & 0xffff:04x}')

q22_lines = []
values22 = [0, 1, -1, 127, -128, 2**31 - 1, -2**31, 2**47 - 1, -2**47,
            123456789, -123456789]
values22 += [random.randint(-2**47, 2**47 - 1) for _ in range(20000)]
for v in values22:
    s = random.choice(scales)
    try:
        expected = q22_requantize_int8(v, s)
    except ValueError:
        continue
    q22_lines.append(
        f'{v & ((1 << 48) - 1):012x} '
        f'{struct.unpack("<I", struct.pack("<f", s))[0]:08x} {expected & 0xff:02x}')

(out / 'q5_vectors.txt').write_text('\n'.join(q5_lines) + '\n')
(out / 'q22_vectors.txt').write_text('\n'.join(q22_lines) + '\n')
print('q5', len(q5_lines), 'q22', len(q22_lines))
