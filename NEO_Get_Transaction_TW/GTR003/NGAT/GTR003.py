import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in GTR003.txt, command body, original frame)
SEQ = {
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Burst Mode Off": ("Burst Mode Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Mode Off (NEO2)": ("Burst Mode Off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "set 9f66_20": ("set 9f66_20", "04 00 9F 66 04 20 00 40 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 20 00 40 00 EC D0"),
    "set 9f66_20 (VP3300)": ("set 9f66_20 (VP3300)", "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 C0 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00 3A 24"),
    "set 9f66_20 (NEO2)": ("set 9f66_20 (NEO2)", "04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 20 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AA DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 20 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 00 00"),
    "set 9f66_80": ("set 9f66_80", "04 00 9F 66 04 80 00 40 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 80 00 40 00 9A 3A"),
    "set 9f66_80 (VP3300)": ("set 9f66_80 (VP3300)", "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 80 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 C0 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 80 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00 00 00"),
    "set 9f66_80 (NEO2)": ("set 9f66_80 (NEO2)", "04 03 DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 80 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 AA DF EE 2D 01 90 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 25 9F 66 04 80 00 40 00 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 F8 50 AC F8 00 DF 81 26 06 00 00 00 00 80 00 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 01 00 01 DF EE 67 03 02 00 00 FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00 00 00"),
    "Get Transaction Result (03-40)": ("Get Transaction Result (03-40)", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Card data_20": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 20 00 40 00 82 02 ?? ?? 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 9A 03 ?? ?? ?? ** ** ** ** 9C 01 00 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 07 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Card data_20 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 21 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "Card data_80": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 11 FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1 ?? 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 ?? ?? 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 ?? ?? ?? 9C 01 00 57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F 5F 24 03 ?? ?? ?? 5F 34 01 01 ** ** ** ** 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 ** ** ** ** ** ** ** ** ** ** ** 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 ?? FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "Card data_80 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 31 DF EF 17 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 32 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 DF EF 18 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 5A 08 47 61 73 90 01 01 00 10",
    "dfee26_20": "DF EE 26 01 01",
    "dfee26_20 (NEO2)": "DF EE 26 02 21 00",
    "dfee26_80": "DF EE 26 01 11",
    "dfee26_80 (NEO2)": "DF EE 26 02 31 00",
    "dfef4c_20": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_20": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "dfef4c_80": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d_80": "DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F",
    "9f02": "9F 02 06",
    "Tag DFEF17": "DF EF 17",
    "Tag DFEF18": "DF EF 18",
}
RX_ORDER = ["Poll Response", "Set Parameter Response", "Card data_20", "Card data_20 (NEO2)", "Card data_80", "Card data_80 (NEO2)", "dfee26_20", "dfee26_20 (NEO2)", "dfee26_80", "dfee26_80 (NEO2)", "dfef4c_20", "dfef4d_20", "dfef4c_80", "dfef4d_80", "9f02", "Tag DFEF17", "Tag DFEF18"]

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
#  Converted from GTR003.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "GTR003"
prompt2 = EMPTY
r12 = EMPTY
r13 = EMPTY
readercheck = EMPTY
result1 = EMPTY
result2 = EMPTY
result3 = EMPTY
result4 = EMPTY
result5 = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR003")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("This is VP3300 & F/W ver. greater than v1.10?", 4)
    if vb_ne(result, 0):
        reset()
        log("--- Auto Poll")
        send(" Auto Poll", tmo=10000)
        result = wait("Poll Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst Mode Off")
        if vb_ne(readerType, "NEO2"):
            send(" Burst Mode Off", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" Burst Mode Off (NEO2)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- Set TTQ = 20 *** ", readerType))
        if truthy(vb_and(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 7))):
            send("set 9f66_20", tmo=10000)
        if truthy(vb_and(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 6))):
            send("set 9f66_20 (VP3300)", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("set 9f66_20 (NEO2)", tmo=10000)
        result = wait("Set Parameter Response", 1, 10000)
    if vb_ne(result, 0):
        prompt2 = cat(prompt2, "Tap Visa qVSDC card --> Click OK")
        result = msgbox(prompt2, 0, "Advanced PassThrough")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Transaction Result (03-40)")
        send(" Get Transaction Result (03-40)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result1 = wait("Card data_20", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result1 = wait("Card data_20 (NEO2)", 1, 10000)
        if vb_ne(readerType, "NEO2"):
            result2 = wait("dfee26_20", 1, 500)
        if vb_eq(readerType, "NEO2"):
            result2 = wait("dfee26_20 (NEO2)", 1, 500)
        if vb_ne(readerType, "NEO2"):
            result3 = wait("dfef4c_20", 1, 500)
            result4 = wait("dfef4d_20", 1, 500)
        elif vb_eq(readerType, "NEO2"):
            result3 = 1
            result4 = 1
        result5 = wait("9f02", 1, 500)
        r12 = wait("Tag DFEF17", 1, 1500)
        r13 = wait("Tag DFEF18", 1, 1500)
        if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 0)), vb_eq(result3, 0)), vb_eq(result4, 0)), vb_eq(result5, 0)), vb_eq(r12, 1)), vb_eq(r13, 1))):
            result = 0
            if vb_eq(result1, 0):
                log(cat("\r\n", "Card data: FAIL!"))
            if vb_eq(result2, 0):
                log(cat("\r\n", "Tag DFEE26: FAIL!"))
            if vb_eq(result3, 0):
                log(cat("\r\n", "Tag DFEF4C: FAIL!"))
            if vb_eq(result4, 0):
                log(cat("\r\n", "Tag DFEF4D: FAIL!"))
            if vb_eq(result5, 0):
                log(cat("\r\n", "Tag 9F02: FAIL!"))
            if vb_eq(r12, 1):
                log(cat("\r\n", "Tag DFEF17: Should NOT return this!"))
            if vb_eq(r13, 1):
                log(cat("\r\n", "Tag DFEF18: Should NOT return this!"))
    if vb_ne(readerType, "NEO2"):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log(cat("--- Set TTQ = 80 *** ", readerType))
            if truthy(vb_and(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 7))):
                send("set 9f66_80", tmo=10000)
            if truthy(vb_and(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 6))):
                send("set 9f66_80 (VP3300)", tmo=10000)
            if vb_eq(readerType, "NEO2"):
                send("set 9f66_80 (NEO2)", tmo=10000)
            result = wait("Set Parameter Response", 1, 10000)
        if vb_ne(result, 0):
            prompt2 = "Tap Visa qVSDC card --> Click OK"
            result = msgbox(prompt2, 0, "Advanced PassThrough")
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get Transaction Result (03-40)")
            send(" Get Transaction Result (03-40)", tmo=10000)
            if vb_ne(readerType, "NEO2"):
                result1 = wait("Card data_80", 1, 10000)
            if vb_eq(readerType, "NEO2"):
                result1 = wait("Card data_80 (NEO2)", 1, 10000)
            if vb_ne(readerType, "NEO2"):
                result2 = wait("dfee26_80", 1, 500)
            if vb_eq(readerType, "NEO2"):
                result2 = wait("dfee26_80 (NEO2)", 1, 500)
            if vb_ne(readerType, "NEO2"):
                result3 = wait("dfef4c_80", 1, 500)
                result4 = wait("dfef4d_80", 1, 500)
            elif vb_eq(readerType, "NEO2"):
                result3 = 1
                result4 = 1
            result5 = wait("9f02", 1, 500)
            if truthy(vb_or(vb_or(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 0)), vb_eq(result3, 0)), vb_eq(result4, 0)), vb_eq(result5, 0))):
                result = 0
                if vb_eq(result1, 0):
                    log(cat("\r\n", "Card data: FAIL!"))
                if vb_eq(result2, 0):
                    log(cat("\r\n", "Tag DFEE26: FAIL!"))
                if vb_eq(result3, 0):
                    log(cat("\r\n", "Tag DFEF4C: FAIL!"))
                if vb_eq(result4, 0):
                    log(cat("\r\n", "Tag DFEF4D: FAIL!"))
                if vb_eq(result5, 0):
                    log(cat("\r\n", "Tag 9F02: FAIL!"))
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
