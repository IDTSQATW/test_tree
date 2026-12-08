import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EDC02-3.txt, command body, original frame)
SEQ = {
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "burst mode off": ("burst mode off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "burst mode off (NEO2)": ("burst mode off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "03-40": ("03-40", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "02-40": ("02-40", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 5E 34"),
    "04-00-----DFEF4B 1": ("04-00-----DFEF4B 1", "04 00 DF EF 4B 03 24 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 24 00 00 0B 1E"),
    "04-00-----DFEF4B 2": ("04-00-----DFEF4B 2", "04 00 DF EF 4B 03 12 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 12 00 00 0E 69"),
    "04-00-----DFEF4B 3": ("04-00-----DFEF4B 3", "04 00 DF EF 4B 03 09 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 09 00 00 9C DA"),
    "04-00-----DFEF4B 4": ("04-00-----DFEF4B 4", "04 00 DF EF 4B 03 36 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 36 00 00 08 33"),
    "04-00-----DFEF4B 5": ("04-00-----DFEF4B 5", "04 00 DF EF 4B 03 2D 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 2D 00 00 9A 80"),
    "04-00-----DFEF4B 6": ("04-00-----DFEF4B 6", "04 00 DF EF 4B 03 1B 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 1B 00 00 9F F7"),
    "04-00-----DFEF4B 7": ("04-00-----DFEF4B 7", "04 00 DF EF 4B 03 3F 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 3F 00 00 99 AD"),
    "04-03 (NEO2)": ("04-03 (NEO2)", "04 03 DF EE 2D 01 80 5F 57 00 9F 01 00 DF EE 28 03 00 08 08 DF EE 29 03 00 60 08 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 B5 DF EE 2D 01 80 5F 57 00 9F 01 00 DF EE 28 03 00 08 08 DF EE 29 03 00 60 08 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00 74 C9"),
    "04-03 (NEO4)": ("04-03 (NEO4)", "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 40 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 9F 53 01 00 9F 03 06 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 FD DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 40 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 9F 53 01 00 9F 03 06 00 00 00 00 00 00 B1 9B"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-40 resp": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "Tag 50": "50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 56": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 30 30",
    "Tag 82": "82 02 19 80",
    "Tag 84": "84 07 A0 00 00 00 04 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03",
    "Tag 9C": "9C 01 00",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 02 65 6E",
    "Tag 9F02": "9F 02 06",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 04 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F11": "9F 11 01 01",
    "Tag 9F12": "9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "Tag 9F21": "9F 21 03",
    "Tag 9F33": "9F 33 03 00 00 E8",
    "Tag 9F34": "9F 34 03 00 00 00",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F53": "9F 53 01 00",
    "Tag 9F6B": "9F 6B 13 51 28 57 01 00 03 81 71 D1 80 36 22 00 ?? ?? ?? ?? ?? 2F",
    "Tag 9F6D": "9F 6D 02 00 01",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag DF8129": "DF 81 29 08 30 F0 F0 00 30 F0 FF 00",
    "Tag FF8106": "FF 81 06",
    "Tag DF812A": "DF 81 2A 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF812B": "DF 81 2B 07 00 00 00 00 00 00 0F",
    "Tag DF8115": "DF 81 15 06 00 00 00 00 00 FF",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag FF8105": "FF 81 05",
    "Tag FFEE01": "FF EE 01",
    "Tag DF30": "DF 30 01 00",
    "Tag DFEE30 (NEO2)": "DF EE 30 01 00",
    "Tag DF31": "DF 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE31 (NEO2)": "DF EE 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF32": "DF 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE32 (NEO2)": "DF EE 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE26": "DF EE 26 01 11",
    "DFEF4C 1": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 5": "DF EF 4C 06 2B 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 2B 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 27 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "DFEF4C 7": "DF EF 4C 06 2B 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 52 25 42 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 5E 20 2F 5E 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 35 31 32 38 35 37 30 31 30 30 30 33 ?? ?? ?? ?? 3D 31 38 30 33 36 32 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
}
RX_ORDER = ["burst off", "bc off ok", "Poll Response", "02-40 resp", "03-40 resp", "Tag 50", "Tag 56", "Tag 82", "Tag 84", "Tag 95", "Tag 9A", "Tag 9C", "Tag 5F2A", "Tag 5F2D", "Tag 9F02", "Tag 9F03", "Tag 9F06", "Tag 9F09", "Tag 9F11", "Tag 9F12", "Tag 9F1A", "Tag 9F1E", "Tag 9F21", "Tag 9F33", "Tag 9F34", "Tag 9F35", "Tag 9F36", "Tag 9F37", "Tag 9F39", "Tag 9F53", "Tag 9F6B", "Tag 9F6D", "Tag 9F6E", "Tag DF8129", "Tag FF8106", "Tag DF812A", "Tag DF812B", "Tag DF8115", "Tag 9F6E", "Tag FF8105", "Tag FFEE01", "Tag DF30", "Tag DFEE30 (NEO2)", "Tag DF31", "Tag DFEE31 (NEO2)", "Tag DF32", "Tag DFEE32 (NEO2)", "Tag DFEE26", "DFEF4C 1", "DFEF4D 1", "DFEF4C 2", "DFEF4D 2", "DFEF4C 3", "DFEF4D 3", "DFEF4C 4", "DFEF4D 4", "DFEF4C 5", "DFEF4D 5", "DFEF4C 6", "DFEF4D 6", "DFEF4C 7", "DFEF4D 7"]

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
#  Converted from EDC02-3.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EDC02-3"
autopollcheck = EMPTY
countf = EMPTY
i = EMPTY
j = EMPTY
poll = EMPTY
r = []
resultcheck = EMPTY
r = vb_dim(42)

def countfail():
    global countf, j
    j = 1
    _t1_end = vb_num(2)
    _t1_step = vb_num(1)
    while (vb_num(j) <= _t1_end) if _t1_step >= 0 else (vb_num(j) >= _t1_end):
        if vb_eq(r[vb_int(j)], 0):
            countf = vb_add(countf, 1)
        j = vb_num(j) + _t1_step

def pollondemand():
    global countf, poll, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(1000)
        poll = 1
    else:
        countf = vb_add(countf, 1)

def autopoll():
    global countf, poll, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Auto Poll")
        send("Auto Poll", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(1000)
        poll = 0
    else:
        countf = vb_add(countf, 1)

def at():
    global countf, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        if vb_eq(poll, 1):
            msgbox("Click OK --> Tap MChip (ANY)", 0)
            log("--- 02-40 Activate Transaction")
            send("02-40", tmo=6000)
            result = wait("02-40 resp", 1, 6000)
        elif vb_eq(poll, 0):
            msgbox("Tap MChip (ANY) --> Click OK", 0)
            log("--- 03-40 Get Transaction Result")
            send("03-40", tmo=6000)
            result = wait("03-40 resp", 1, 6000)
        if vb_ne(result, 0):
            r[vb_int(1)] = wait(cat("DFEF4C ", i), 1, 1000)
            if vb_eq(r[vb_int(1)], 0):
                log(cat("\r\n", "DFEF4C...FAIL!"))
            r[vb_int(2)] = wait(cat("DFEF4D ", i), 1, 1000)
            if vb_eq(r[vb_int(2)], 0):
                log(cat("\r\n", "DFEF4D...FAIL!"))
            countfail()
        else:
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** RX format...FAIL! **"))
    else:
        countf = vb_add(countf, 1)
        log(cat("\r\n", "** Poll mode...FAIL! **"))
    pause(500)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDC02-3")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    autopollcheck = msgbox("Does the reader support auto poll mode?", 4)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- Burst mode Off *** ", readerType))
        if vb_ne(readerType, "NEO2"):
            send("burst mode off", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("burst mode off (NEO2)", tmo=2000)
        result = wait("burst off", 1, 2000)
        if vb_ne(result, 0):
            reset()
            send("04-03 (NEO2)", tmo=1000)
            resultcheck = wait("burst off", 1, 1000)
            if vb_eq(resultcheck, 0):
                send("04-03 (NEO4)")
        pause(500)
    else:
        countf = vb_add(countf, 1)
    if vb_ne(result, 0):
        i = 1
        _t1_end = vb_num(7)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            reset()
            log("\r\n")
            if vb_eq(i, 1):
                log("--- 04-00-----DFEF4B = 24 T1+T1 Sentinel")
            if vb_eq(i, 2):
                log("--- 04-00-----DFEF4B = 12 T2+T2 Sentinel(Default)")
            if vb_eq(i, 3):
                log("--- 04-00-----DFEF4B = 09 T3+T3 Sentinel")
            if vb_eq(i, 4):
                log("--- 04-00-----DFEF4B = 36 T1+T2+T1 Sentinel+T2 Sentinel")
            if vb_eq(i, 5):
                log("--- 04-00-----DFEF4B = 2D T1+T3+T1 Sentinel+T3 Sentinel")
            if vb_eq(i, 6):
                log("--- 04-00-----DFEF4B = 1B T2+T3+T2 Sentinel+T3 Sentinel")
            if vb_eq(i, 7):
                log("--- 04-00-----DFEF4B = 3F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel")
            send(cat("04-00-----DFEF4B ", i), tmo=3000)
            result = wait("burst off", 1, 3000)
            pause(200)
            if vb_eq(i, 1):
                pollondemand()
            at()
            if vb_eq(autopollcheck, 6):
                if vb_eq(i, 1):
                    autopoll()
                at()
            i = vb_num(i) + _t1_step
    else:
        countf = vb_add(countf, 1)
    if vb_ne(countf, 0):
        result = 0
        log("\r\n")
        log("==============")
        log(cat("FAIL items: ", countf))
        log("==============")
    else:
        result = 1
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
