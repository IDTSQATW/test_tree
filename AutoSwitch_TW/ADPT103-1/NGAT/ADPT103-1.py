import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ADPT103-1.txt, command body, original frame)
SEQ = {
    "02-01": ("02-01", "02 01 0A 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 04 0A 9C 01 00 81 5E"),
    "02-40": ("02-40", "02 40 0A 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 04 0A 9C 01 00 0C 3B"),
    "CLT 02-01": ("CLT 02-01", "02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 0C E0"),
    "CLT 02-40": ("CLT 02-40", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 00 C4"),
    "Set Configuration Global On (NEO2)": ("Set Configuration Global On (NEO2)", "04 00 DF EE 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 01 00 00"),
    "Set Configuration Global Off (NEO2)": ("Set Configuration Global Off (NEO2)", "04 00 DF EE 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 00 00 00"),
    "3": ("3", "2C 03 60", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 01 60 F6 8C"),
    "02-40 (w/ FFEE08)": ("02-40 (w/ FFEE08)", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 43 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00 FB D7"),
    "02-40 w/ tag DFEC20": ("02-40 w/ tag DFEC20", "02 40 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 58 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00 3A 47"),
    "02-01 w/ tag DFEC20": ("02-01 w/ tag DFEC20", "02 01 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 58 05 9C 01 00 9F 02 06 00 00 00 00 00 00 DF EF 37 01 02 FF EE 06 23 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF ED 57 0B C8 01 00 00 00 00 79 00 00 00 00 DF EF 7A 01 01 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00 00 00"),
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "PT on": ("PT on (2)", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Poll for token": ("Poll for token", "2C 02 0F 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0F 00 11 4E"),
    "2c-03  AID (virtual card)": ("2c-03 AID (virtual card)", "2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 F2 14 20 00 00 00 00 00 14 F4"),
    "2c-03 (physical card)": ("2c-03 (physical card)", "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0C 00 A4 04 00 07 D2 76 00 00 85 01 00 D8 CC"),
    "2c-03 GetVersion 1": ("2c-03 GetVersion 1", "2C 03 90 60 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 60 00 00 00 A3 DD"),
    "Step 4. GetVersion 2": ("Step 4. GetVersion 2", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "Step 5. GetVersion 3": ("Step 5. GetVersion 3", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "PT off": ("PT off", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "2c-07 Read Block #2": ("2c-07 Read Block #2", "2C 07 41 02", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 02 63 C7"),
    "2c-08 Write Block #2": ("2c-08 Write Block #2", "2C 08 41 02 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 02 11 11 11 11 13 E9"),
    "2C-02": ("2C-02", "2C 02 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 01 00 6D 1E"),
    "2C-03 AID": ("2C-03 AID", "2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 20 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 20 00 00 00 00 00 00 7B 9C"),
    "2C-03 2": ("2C-03 2", "2C 03 90 AA 00 00 01 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 07 90 AA 00 00 01 00 00 D2 59"),
    "2C-03 3": ("2C-03 3", "2C 03 90 AF 00 00 20 E6 58 3D 70 0F 8B 54 3A B4 54 96 DC 0C 41 4C CC 14 76 C5 D3 6C A0 C7 64 76 B7 89 D2 64 D7 B3 EA 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 26 90 AF 00 00 20 E6 58 3D 70 0F 8B 54 3A B4 54 96 DC 0C 41 4C CC 14 76 C5 D3 6C A0 C7 64 76 B7 89 D2 64 D7 B3 EA 00 EE 5D"),
    "2C-03 4": ("2C-03 4", "2C 03 90 3D 00 00 13 08 00 00 00 0C 00 00 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 19 90 3D 00 00 13 08 00 00 00 0C 00 00 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 00 12 01"),
    "2C-03 5": ("2C-03 5", "2C 03 90 BD 00 00 07 08 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0D 90 BD 00 00 07 08 00 00 00 00 00 00 00 F4 5A"),
    "2C-03 6": ("2C-03 6", "2C 03 90 3D 00 00 35 09 00 00 00 2E 00 00 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 3B 90 3D 00 00 35 09 00 00 00 2E 00 00 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 00 61 27"),
    "2C-03 7": ("2C-03 7", "2C 03 90 C7 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 C7 00 00 00 18 86"),
    "2C-03 8": ("2C-03 8", "2C 03 90 BD 00 00 07 09 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0D 90 BD 00 00 07 09 00 00 00 00 00 00 00 B3 89"),
    "2C-03 9": ("2C-03 9", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "2C-03 10": ("2C-03 10", "2C 03 90 60 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 60 00 00 00 A3 DD"),
    "2C-03 11": ("2C-03 11", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "2C-03 12": ("2C-03 12", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "2C-0D w/ A8 = DESELECT": ("2C-0D w/ A8 = DESELECT", "2C 0D A8", "56 69 56 4F 74 65 63 68 32 00 2C 0D 00 01 A8 76 E8"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00 A8 73",
    "2c-03  AID (virtual card) resp_iphone11": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00 CB EA",
    "Tag DFEC0F = 03": "DF EC 0F 17 03 6F 12 85 10 00 00 00 01 00 00 00 70 36 81 00 00 65 13 87 CF 90 00",
    "Tag DFEC0F = 03_iphone11": "DF EC 0F 17 03 6F 12 85 10 00 00 00 00 00 02 02 08 95 91 00 00 6A FA 71 49 90 00",
    "02-01 RX": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 RX (NEO1)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 RX (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "2C-02": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 01 08 8E B1 7B F9 F9",
    "2C-03 AID": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00 44 96",
    "2C-03 2": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 E3 59 55 F4 49 E2 EB 1C 48 14 B5 58 E5 B7 82 2C 91 AF 9C F8",
    "2C-03 3": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 EA A1 92 3B 99 5D E9 91 4A 63 C4 E8 ED E5 4C FA 91 00 33 03",
    "2C-03 4": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0A 0C 3B B4 82 DB 67 F4 A2 91 00 45 4B",
    "2C-03 5": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 1F 1F FF FF F0 03 F0 04 2E 57 6F 70 49 D7 8D B4 92 60 DF 1B 91 00 AA 47",
    "2C-03 6": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0A AA 49 14 BD 3A 91 98 D4 91 00 93 FF",
    "2C-03 7": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0A 3C 0F 0D E9 2C EF D8 E7 91 00 6D 7D",
    "2C-03 8": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 32 FF FF FF FF 11 10 38 02 AD 04 C0 2E 45 B3 F9 9B 77 FF FF FF F0 4D 20 4D 3B 91 6C FE 66 DD FF FF FF FC 13 48 13 4C 00 00 00 00 00 00 00 00 E0 5F 91 AF D4 B1",
    "2C-03 9": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 DF 54 D4 E8 34 4D 91 00 1F 2D",
    "2C-03 10": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 04 A1 00 F2 00 1A 05 91 AF 65 70",
    "2C-03 11": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 04 A1 00 02 00 1A 05 91 AF F4 CC",
    "2C-03 12": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 18 11 22 33 44 55 66 77 00 00 00 00 00 28 17 1F FD E8 29 8A E2 56 74 91 00 70 B1",
    "2C 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
RX_ORDER = ["04 00", "pt resp", "poll token resp", "2c cmd 00 resp", "2c-03  AID (virtual card) resp", "2c-03  AID (virtual card) resp_iphone11", "Tag DFEC0F = 03", "Tag DFEC0F = 03_iphone11", "02-01 RX", "02-40 RX (NEO1)", "02-40 RX (NEO2)", "02 50 (NEO4)", "2C-02", "2C-03 AID", "2C-03 2", "2C-03 3", "2C-03 4", "2C-03 5", "2C-03 6", "2C-03 7", "2C-03 8", "2C-03 9", "2C-03 10", "2C-03 11", "2C-03 12", "2C 0A"]

# =====================================================================
#  Docklight -> NGAT helper functions (auto generated, do not edit)
# =====================================================================
class _EmptyT(object):
    def __str__(self): return ""
    def __repr__(self): return "Empty"
    def __nonzero__(self): return False
    def __bool__(self): return False
    def __int__(self): return 0
    def __float__(self): return 0.0
EMPTY = _EmptyT()

def vb_isempty(x): return x is EMPTY

def vb_num(x):
    if x is EMPTY or x is None or x == "": return 0
    if x is True: return -1
    if x is False: return 0
    if isinstance(x, (int, long, float)): return x
    s = str(x).strip()
    try:
        if s.lower().startswith("&h"): return int(s[2:], 16)
        if "." in s: return float(s)
        return int(s)
    except Exception:
        return x

def _isnum(x):
    if isinstance(x, bool): return True
    if isinstance(x, (int, long, float)): return True
    return False

def _cmpv(a, b):
    if a is EMPTY: a = 0 if _isnum(b) else ""
    if b is EMPTY: b = 0 if _isnum(a) else ""
    if _isnum(a) and not _isnum(b):
        try: b = float(str(b))
        except Exception: a = str(a)
    elif _isnum(b) and not _isnum(a):
        try: a = float(str(a))
        except Exception: b = str(b)
    if a is True: a = -1
    if b is True: b = -1
    if a is False: a = 0
    if b is False: b = 0
    return a, b

def vb_eq(a, b): a, b = _cmpv(a, b); return a == b
def vb_ne(a, b): a, b = _cmpv(a, b); return a != b
def vb_lt(a, b): a, b = _cmpv(a, b); return a < b
def vb_gt(a, b): a, b = _cmpv(a, b); return a > b
def vb_le(a, b): a, b = _cmpv(a, b); return a <= b
def vb_ge(a, b): a, b = _cmpv(a, b); return a >= b

def truthy(x):
    if x is EMPTY or x is None: return False
    if isinstance(x, basestring):
        n = vb_num(x)
        if isinstance(n, basestring): return len(n) > 0
        return n != 0
    return bool(x)

def vb_and(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) and truthy(b)
    try: return int(vb_num(a)) & int(vb_num(b))
    except Exception: return truthy(a) and truthy(b)

def vb_or(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) or truthy(b)
    try: return int(vb_num(a)) | int(vb_num(b))
    except Exception: return truthy(a) or truthy(b)

def vb_add(a, b):
    if isinstance(a, basestring) and isinstance(b, basestring): return a + b
    return vb_num(a) + vb_num(b)

def vb_sub(a, b): return vb_num(a) - vb_num(b)

def vb_str(x):
    if x is True: return "True"
    if x is False: return "False"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return str(x)

def cat(*a): return "".join(vb_str(x) for x in a)
def vb_int(x): return int(vb_num(x))
def vb_fix(x): return int(vb_num(x))
def vb_float(x): return float(vb_num(x))
def vb_asc(x): return ord(str(x)[0])
def vb_len(x): return len(vb_str(x))
def vb_left(s, n): return vb_str(s)[:int(vb_num(n))]
def vb_right(s, n):
    n = int(vb_num(n)); s = vb_str(s)
    return s[-n:] if n > 0 else ""
def vb_mid(s, st, n=None):
    s = vb_str(s); st = int(vb_num(st)) - 1
    return s[st:] if n is None else s[st:st + int(vb_num(n))]
def vb_hex(x): return "%X" % int(vb_num(x))
def vb_trim(x): return vb_str(x).strip()
def vb_ltrim(x): return vb_str(x).lstrip()
def vb_rtrim(x): return vb_str(x).rstrip()
def vb_ucase(x): return vb_str(x).upper()
def vb_lcase(x): return vb_str(x).lower()
def vb_instr(a, b, c=None):
    if c is None: return vb_str(a).find(vb_str(b)) + 1
    return vb_str(b).find(vb_str(c), int(vb_num(a)) - 1) + 1
def vb_replace(s, a, b): return vb_str(s).replace(vb_str(a), vb_str(b))
def vb_split(s, d=" "): return vb_str(s).split(vb_str(d))
def vb_join(a, d=" "): return vb_str(d).join(vb_str(x) for x in a)
def vb_isnumeric(x): return not isinstance(vb_num(x), basestring)
def vb_rnd(*a):
    import random
    return random.random()
def vb_noop(*a): return None
def vb_timer():
    t = time.localtime()
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec + (time.time() % 1)
def vb_array(*a): return list(a)
def vb_ubound(a): return len(a) - 1
def vb_lbound(a): return 0
def vb_space(n): return " " * int(vb_num(n))
def vb_now(): return time.strftime("%Y/%m/%d %H:%M:%S")
def vb_sqr(x): return vb_num(x) ** 0.5
def vb_strreverse(x): return vb_str(x)[::-1]
def vb_dim(*n):
    if not n: return []
    if len(n) == 1: return [EMPTY] * (int(vb_num(n[0])) + 1)
    return [vb_dim(*n[1:]) for i in range(int(vb_num(n[0])) + 1)]
def vb_quit(*a): raise SystemExit()
def vb_unsupported(txt):
    warn("Docklight statement not converted: " + txt)
    return 0

# ---------------- log / dialogs ----------------
def log(*a):
    txt = "".join(vb_str(x) for x in a)
    for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Black", ln)

def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + vb_str(msg))

def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + vb_str(msg))

def pause(ms=0):
    time.sleep(vb_num(ms) / 1000.0)

def msgbox(text, flags=0, title=""):
    flags = int(vb_num(flags)) & 7
    text = vb_str(text)
    if flags in (3, 4):
        text = text + "\r\n\r\n(OK = Yes, Cancel = No)"
    r = DL.ShowMessageBox(vb_str(title), text, 0)
    ok = (r == 1)
    if flags == 0: return 1
    if flags == 1: return 1 if ok else 2
    if flags in (3, 4): return 6 if ok else 7
    if flags == 5: return 4 if ok else 2
    return 1 if ok else 2

def inputbox(prompt, title="", default=""):
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(vb_str(prompt), vb_str(title), vb_str(default), -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + vb_str(default))
        return default

def StepPrompt(txt):
    log(txt)
    msgbox(txt, 0, "Test Step")

def MyDebug(txt):
    log(txt, " = ", result)

def ReverseResult(x):
    global result
    if vb_eq(x, 1): result = 0
    elif vb_eq(x, 0): result = 1

_step = [0]
def PrintMyResult(x):
    _step[0] = _step[0] + 1
    if (not truthy(x)) or vb_ne(errCnt, 0):
        fail("Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- Docklight send / receive emulation ----------------
_last = {"tid": None, "name": "", "rsp": [], "tx": [], "rxname": "", "rx": [], "ms": None}

try:
    import clr
    from System.Diagnostics import Stopwatch as _SW
    _sw = _SW.StartNew()
    def _now_ms(): return _sw.Elapsed.TotalMilliseconds
except Exception:
    def _now_ms(): return time.time() * 1000.0

def _norm(name):
    return " ".join(vb_str(name).split()).lower()

def _find_seq(name):
    name = vb_str(name)
    if name in SEQ: return name
    n = _norm(name)
    for k in SEQ:
        if _norm(k) == n: return k
    return None

def _find_rx(name):
    name = vb_str(name)
    if name in RX: return name
    n = _norm(name)
    for k in RX:
        if _norm(k) == n: return k
    return None

def _param_bytes(param, fmt):
    fmt = vb_str(fmt).upper() if fmt is not None else "A"
    p = vb_str(param)
    if fmt == "D":
        return ["%02X" % (int(x) & 0xFF) for x in p.split()]
    if fmt == "H":
        return [x.upper().zfill(2) for x in p.split()]
    return ["%02X" % ord(c) for c in p]

def _resp_list():
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            break
        out.append(" ".join(vb_str(r).upper().split()))
    return out

def _bytes(r):
    h = "".join(vb_str(r).split())
    return [h[i:i + 2] for i in range(0, len(h), 2)]

def _match(resp, pat):
    import re
    rx = ""
    for tk in pat.split():
        if tk == "??": rx += "[0-9A-F]{2} ?"
        elif tk == "**": rx += "(?:[0-9A-F]{2} ?)?"
        else: rx += re.escape(tk) + " ?"
    return re.search(rx, resp + " ") is not None

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = None
    if (name is None or vb_str(name).strip() == "") and param is not None:
        key = "RAW " + " ".join(vb_str(param).upper().split())
        if key not in SEQ: key = None
    else:
        key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, tmpl, frame = SEQ[key]
    body = tmpl
    if "??" in tmpl and key[:4] != "RAW ":
        pb = _param_bytes(param, fmt) if param is not None else []
        out = []
        for b in tmpl.split():
            if b == "??":
                out.append(pb.pop(0) if pb else "00")
            else:
                out.append(b)
        body = " ".join(out)
    hdr = "56 69 56 4F 74 65 63 68 32 00".split()
    bb = body.split()
    ln = len(bb) - 2
    _last["tx"] = hdr + bb[:2] + ["%02X" % (ln >> 8), "%02X" % (ln & 0xFF)] + bb[2:] + ["00", "00"]
    _last["txname"] = key
    if "DL_OnSend" in globals():
        try: DL_OnSend()
        except Exception as e: warn("DL_OnSend: " + str(e))
    t0 = _now_ms()
    if body != tmpl:
        ok = DL.SendCommand_ReplaceCommand(tid, body)
    elif tmo is not None:
        ok = DL.SendCommand(tid, max(int(vb_num(tmo)), MIN_TIMEOUT))
    else:
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, ms=ms)
    if "DL_OnReceive" in globals():
        for r in rsp:
            nm = ""
            for k in RX_ORDER:
                if _match(r, RX[k]):
                    nm = k
                    break
            if nm:
                _last["rxname"] = nm
                _last["rx"] = _bytes(r)
                try: DL_OnReceive()
                except Exception as e: warn("DL_OnReceive: " + str(e))
    return ok

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: checks the responses of the last sent TID"""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    if _last["tid"] is None:
        DL.SetWindowText("Orange", "No command sent before waiting for [" + key + "]")
        return 0
    rsp = _last["rsp"]
    hit = [i for i, r in enumerate(rsp) if _match(r, pat)]
    idx = hit[0] if hit else 0
    ok = DL.Check_RXResponse(idx, pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        ms = _last.get("ms")
        if tmo is not None and ms is not None:
            lim = vb_num(tmo)
            if ms > lim:
                DL.SetWindowText("Red", "[" + key + "] received in %d ms, limit %d ms => too slow" % (int(ms), int(lim)))
                return 0
            DL.SetWindowText("Green", "[" + key + "] received in %d ms (limit %d ms)" % (int(ms), int(lim)))
            return 1
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

def reset(*a):
    return None

def rx_peek(pos, fmt=None):
    b = _last.get("rx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0

def rx_name(): return _last.get("rxname", "")
def rx_data(fmt=None): return " ".join(_last.get("rx", []))
def tx_peek(pos, fmt=None):
    b = _last.get("tx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0
def tx_name(): return _last.get("txname", "")
def tx_data(fmt=None): return " ".join(_last.get("tx", []))
def rx_count(*a): return len(_last.get("rsp", []))

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?\r\nOK = Yes, Cancel = No", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nOK = GR, Cancel = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from ADPT103-1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ADPT103-1"
i = EMPTY
readercheck = EMPTY
vbyesonly = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT103-1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Is this NEO4 project?", 4)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off")
        pause(800)
    send("Set Configuration Global On (NEO2)", tmo=2000)
    result = wait("04 00", 1, 2000)
    if vb_ne(result, 0):
        msgbox("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iPhone 11, PRESTO card)", vbyesonly)
        reset()
        log("\r\n")
        log("--- 02-40 w/ tag DFEC20")
        send("02-40 w/ tag DFEC20", tmo=4000)
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("02-40 RX (NEO1)", 1, 4000)
            if vb_eq(readerType, "NEO2"):
                result = wait("02-40 RX (NEO2)", 1, 4000)
        elif vb_eq(readercheck, 6):
            result = wait("02 50 (NEO4)", 1, 4000)
        if vb_ne(result, 0):
            result = wait("Tag DFEC0F = 03", 1, 4000)
        if vb_eq(result, 0):
            result = wait("Tag DFEC0F = 03_iphone11", 1, 4000)
    if vb_ne(result, 0):
        i = 1
        _t1_end = vb_num(2)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            if vb_ne(result, 0):
                pause(500)
                reset()
                log("\r\n")
                log("--- 2c-03  AID (virtual card)")
                send("2c-03  AID (virtual card)", tmo=3000)
                result = wait("2c-03  AID (virtual card) resp", 1, 3000)
                if vb_eq(result, 0):
                    result = wait("2c-03  AID (virtual card) resp_iphone11", 1, 3000)
                pause(300)
            i = vb_num(i) + _t1_step
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-0D w/ A8 = DESELECT !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        send("2C-0D w/ A8 = DESELECT", tmo=2000)
        result = wait("2c cmd 00 resp", 1, 2000)
        pause(300)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- 2c-03  AID (virtual card)")
        send("2c-03  AID (virtual card)", tmo=3000)
        result = wait("2C 0A", 1, 3000)
        pause(300)
        msgbox("Remove card", vbyesonly)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off", tmo=3000)
        result = wait("pt resp", 1, 3000)
    if vb_ne(result, 0):
        msgbox("Click OK --> Place Mifare DESFire virtual card (iPhone 12 mini/ iphone 11, PRESTO card)", vbyesonly)
        reset()
        log("\r\n")
        log("--- 02-40 w/ tag DFEC20")
        send("02-40 w/ tag DFEC20", tmo=4000)
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("02-40 RX (NEO1)", 1, 4000)
            if vb_eq(readerType, "NEO2"):
                result = wait("02-40 RX (NEO2)", 1, 4000)
        elif vb_eq(readercheck, 6):
            result = wait("02 50 (NEO4)", 1, 4000)
        if vb_ne(result, 0):
            result = wait("Tag DFEC0F = 03", 1, 4000)
        if vb_eq(result, 0):
            result = wait("Tag DFEC0F = 03_iphone11", 1, 4000)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- 2c-03  AID (virtual card)")
        send("2c-03  AID (virtual card)", tmo=3000)
        result = wait("2c-03  AID (virtual card) resp", 1, 3000)
        if vb_eq(result, 0):
            result = wait("2c-03  AID (virtual card) resp_iphone11", 1, 3000)
        pause(300)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off", tmo=3000)
        result = wait("pt resp", 1, 3000)
    if vb_eq(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off")
        pause(1000)
    send("Set Configuration Global Off (NEO2)")
    pause(1000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
