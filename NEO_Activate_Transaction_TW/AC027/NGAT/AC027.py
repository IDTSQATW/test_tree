import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in AC027.txt, command body, original frame)
SEQ = {
    "04-09": ("04-09", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst Off": ("Burst Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Off (NEO2)": ("Burst Off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Activate Transaction (02-40)": ("Activate Transaction (02-40)", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02 00 00"),
    "Set group B0 (customer)": ("Set group B0 (customer)", "04 03 DF EE 2D 01 B0 5F 2A 02 08 40 5F 36 01 02 9A 03 00 00 01 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 01 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 21 03 00 01 00 9F 33 03 60 08 08 9F 35 01 25 9F 40 05 F0 00 00 00 00 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E 9F 53 01 00 9F 66 04 30 80 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 DF 81 22 05 FC E0 9C F8 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 99 99 99 99 DF 81 25 06 00 00 99 99 99 99 DF 81 26 06 00 00 99 99 99 99 DF EC 22 01 01 DF EC 23 01 01 DF EC 2A 2A 56 57 5F 20 5F 34 82 84 95 9A 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9B 9F 41 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 DF ED 11 01 00 DF ED 18 01 01 DF EE 0F 01 01 DF EE 10 02 65 6E DF EE 11 01 01 DF EE 1C 01 03 DF EE 1D 05 06 04 2A 0C 31 DF EE 28 03 00 08 E8 DF EE 29 03 00 80 E8 DF EE 34 06 00 00 99 99 99 99 DF EE 35 03 00 06 01 DF EE 36 06 00 00 99 99 99 99 DF EE 37 01 03 DF EE 38 01 00 DF EE 3E 01 00 DF EE 44 02 09 CF DF EE 5C 04 01 50 00 00 DF EE 6B 08 54 65 72 6D 69 6E 61 6C DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 59 99 DF EE 74 01 48 DF EE 7E 01 00 DF EF 29 01 00 DF EF 46 18 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21 5F 2A 9F 34 5F 2A 9F 12 9F 21 9F 1E DF EF 4B 03 7F 00 00 DF EF 5A 4F 4F 50 57 5A 82 84 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 40 9F 41 9F 42 9F 53 5F 20 5F 28 5F 2D DF EF 62 01 00 DF EF 7A 01 00 DF EF 7D 01 03 DF EF 7E 06 50 01 50 05 50 25", "56 69 56 4F 74 65 63 68 32 00 04 03 02 81 DF EE 2D 01 B0 5F 2A 02 08 40 5F 36 01 02 9A 03 00 00 01 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 01 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 21 03 00 01 00 9F 33 03 60 08 08 9F 35 01 25 9F 40 05 F0 00 00 00 00 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E 9F 53 01 00 9F 66 04 30 80 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 DF 81 22 05 FC E0 9C F8 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 99 99 99 99 DF 81 25 06 00 00 99 99 99 99 DF 81 26 06 00 00 99 99 99 99 DF EC 22 01 01 DF EC 23 01 01 DF EC 2A 2A 56 57 5F 20 5F 34 82 84 95 9A 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9B 9F 41 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 DF ED 11 01 00 DF ED 18 01 01 DF EE 0F 01 01 DF EE 10 02 65 6E DF EE 11 01 01 DF EE 1C 01 03 DF EE 1D 05 06 04 2A 0C 31 DF EE 28 03 00 08 E8 DF EE 29 03 00 80 E8 DF EE 34 06 00 00 99 99 99 99 DF EE 35 03 00 06 01 DF EE 36 06 00 00 99 99 99 99 DF EE 37 01 03 DF EE 38 01 00 DF EE 3E 01 00 DF EE 44 02 09 CF DF EE 5C 04 01 50 00 00 DF EE 6B 08 54 65 72 6D 69 6E 61 6C DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 59 99 DF EE 74 01 48 DF EE 7E 01 00 DF EF 29 01 00 DF EF 46 18 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21 5F 2A 9F 34 5F 2A 9F 12 9F 21 9F 1E DF EF 4B 03 7F 00 00 DF EF 5A 4F 4F 50 57 5A 82 84 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 40 9F 41 9F 42 9F 53 5F 20 5F 28 5F 2D DF EF 62 01 00 DF EF 7A 01 00 DF EF 7D 01 03 DF EF 7E 06 50 01 50 05 50 25 00 00"),
    "Set group B0 (Tag DFEC2A)": ("Set group B0 (Tag DFEC2A)", "04 03 DF EE 2D 01 B0 5F 2A 02 08 40 5F 36 01 02 9A 03 00 00 01 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 01 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 21 03 00 01 00 9F 33 03 60 08 08 9F 35 01 25 9F 40 05 F0 00 00 00 00 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E 9F 53 01 00 9F 66 04 30 80 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 DF 81 22 05 FC E0 9C F8 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 99 99 99 99 DF 81 25 06 00 00 99 99 99 99 DF 81 26 06 00 00 99 99 99 99 DF EC 22 01 01 DF EC 23 01 01 DF EC 2A 36 56 57 5F 20 5F 34 82 84 95 9A 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9B 9F 41 9F 12 5F 2A 9F 1E 9F 21 9F 34 9F 39 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 DF ED 11 01 00 DF ED 18 01 01 DF EE 0F 01 01 DF EE 10 02 65 6E DF EE 11 01 01 DF EE 1C 01 03 DF EE 1D 05 06 04 2A 0C 31 DF EE 28 03 00 08 E8 DF EE 29 03 00 80 E8 DF EE 34 06 00 00 99 99 99 99 DF EE 35 03 00 06 01 DF EE 36 06 00 00 99 99 99 99 DF EE 37 01 03 DF EE 38 01 00 DF EE 3E 01 00 DF EE 44 02 09 CF DF EE 5C 04 01 50 00 00 DF EE 6B 08 54 65 72 6D 69 6E 61 6C DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 59 99 DF EE 74 01 48 DF EE 7E 01 00 DF EF 29 01 00 DF EF 46 18 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21 5F 2A 9F 34 5F 2A 9F 12 9F 21 9F 1E DF EF 4B 03 7F 00 00 DF EF 5A 4F 4F 50 57 5A 82 84 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 40 9F 41 9F 42 9F 53 5F 20 5F 28 5F 2D DF EF 62 01 00 DF EF 7A 01 00 DF EF 7D 01 03 DF EF 7E 06 50 01 50 05 50 25", "56 69 56 4F 74 65 63 68 32 00 04 03 02 8D DF EE 2D 01 B0 5F 2A 02 08 40 5F 36 01 02 9A 03 00 00 01 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 01 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 21 03 00 01 00 9F 33 03 60 08 08 9F 35 01 25 9F 40 05 F0 00 00 00 00 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E 9F 53 01 00 9F 66 04 30 80 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 DF 81 22 05 FC E0 9C F8 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 99 99 99 99 DF 81 25 06 00 00 99 99 99 99 DF 81 26 06 00 00 99 99 99 99 DF EC 22 01 01 DF EC 23 01 01 DF EC 2A 36 56 57 5F 20 5F 34 82 84 95 9A 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9B 9F 41 9F 12 5F 2A 9F 1E 9F 21 9F 34 9F 39 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 DF ED 11 01 00 DF ED 18 01 01 DF EE 0F 01 01 DF EE 10 02 65 6E DF EE 11 01 01 DF EE 1C 01 03 DF EE 1D 05 06 04 2A 0C 31 DF EE 28 03 00 08 E8 DF EE 29 03 00 80 E8 DF EE 34 06 00 00 99 99 99 99 DF EE 35 03 00 06 01 DF EE 36 06 00 00 99 99 99 99 DF EE 37 01 03 DF EE 38 01 00 DF EE 3E 01 00 DF EE 44 02 09 CF DF EE 5C 04 01 50 00 00 DF EE 6B 08 54 65 72 6D 69 6E 61 6C DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 59 99 DF EE 74 01 48 DF EE 7E 01 00 DF EF 29 01 00 DF EF 46 18 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21 5F 2A 9F 34 5F 2A 9F 12 9F 21 9F 1E DF EF 4B 03 7F 00 00 DF EF 5A 4F 4F 50 57 5A 82 84 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 39 9F 40 9F 41 9F 42 9F 53 5F 20 5F 28 5F 2D DF EF 62 01 00 DF EF 7A 01 00 DF EF 7D 01 03 DF EF 7E 06 50 01 50 05 50 25 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Burst Mode Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "9F12": "9F 12",
    "5F2A": "5F 2A",
    "9F1E": "9F 1E",
    "9F21": "9F 21",
    "9F34": "9F 34",
    "9F39": "9F 39",
}
RX_ORDER = ["Burst Mode Response", "Parameter Change Response", "Poll Response", "02 23", "9F12", "5F2A", "9F1E", "9F21", "9F34", "9F39"]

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
#  Converted from AC027.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "AC027"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC027")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        reset()
        log("--- 04-09")
        send("04-09", tmo=10000)
        result = wait("Burst Mode Response", 1, 10000)
        pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- Burst Off *** ", readerType))
        if vb_ne(readerType, "NEO2"):
            send("Burst Off", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (NEO2)", tmo=10000)
        result = wait("Burst Mode Response", 1, 10000)
        pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set group B0 (Tag DFEC2A)")
        send("Set group B0 (Tag DFEC2A)", tmo=10000)
        result = wait("Parameter Change Response", 1, 10000)
        pause(500)
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap UL Test Card 16 Discover")
        reset()
        log("\r\n")
        log("--- Activate Transaction (02-40)")
        send("Activate Transaction (02-40)", tmo=5000)
        result = wait("02 23", 1, 5000)
        pause(500)
        if vb_ne(result, 0):
            result = wait("9F12", 1, 1000)
        if vb_ne(result, 0):
            result = wait("5F2A", 1, 1000)
        if vb_ne(result, 0):
            result = wait("9F1E", 1, 1000)
        if vb_ne(result, 0):
            result = wait("9F21", 1, 1000)
        if vb_ne(result, 0):
            result = wait("9F34", 1, 1000)
        if vb_ne(result, 0):
            result = wait("9F39", 1, 1000)
    log("\r\n")
    send("04-09")
    pause(2000)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
