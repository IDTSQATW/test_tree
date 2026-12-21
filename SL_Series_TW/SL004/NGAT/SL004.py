import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SL004.txt, command body, original frame)
SEQ = {
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "English ": ("English", "04 00 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FB 01 00 D8 5B"),
    "English (NEO2)": ("English (NEO2)", "04 00 DF EE 38 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 38 01 00 00 00"),
    "Visa Wave Scheme": ("Visa Wave Scheme", "01 03 FE", "56 69 56 4F 74 65 63 68 32 00 01 03 00 01 FE 4F C7"),
    "Visa Wave": ("Visa Wave", "04 00 FF F8 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 02 CA 22"),
    "Visa Wave (NEO2)": ("Visa Wave (NEO2)", "04 00 DF EE 37 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 02 00 00"),
    "Index 00": ("Index 00", "01 02 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 00 01 00 01 A5 3F"),
    "Index 01": ("Index 01", "01 02 01 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 01 01 00 01 11 49"),
    "Index 02": ("Index 02", "01 02 02 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 02 01 00 01 CD D2"),
    "Index 03": ("Index 03", "01 02 03 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 03 01 00 01 79 A4"),
    "Index 04": ("Index 04", "01 02 04 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 04 01 00 01 54 F5"),
    "Index 05": ("Index 05", "01 02 05 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 05 01 00 01 E0 83"),
    "Index 06": ("Index 06", "01 02 06 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 06 01 00 01 3C 18"),
    "Index 07": ("Index 07", "01 02 07 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 07 01 00 01 88 6E"),
    "Index 08": ("Index 08", "01 02 08 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 08 01 00 01 66 BA"),
    "Index 09": ("Index 09", "01 02 09 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 09 01 00 01 D2 CC"),
    "Index 0a": ("Index 0a", "01 02 0A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0A 01 00 01 0E 57"),
    "Index 0b": ("Index 0b", "01 02 0B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0B 01 00 01 BA 21"),
    "Index 0c": ("Index 0c", "01 02 0C 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0C 01 00 01 97 70"),
    "Index 0d": ("Index 0d", "01 02 0D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0D 01 00 01 23 06"),
    "Index 0e": ("Index 0e", "01 02 0E 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0E 01 00 01 FF 9D"),
    "Index 0f": ("Index 0f", "01 02 0F 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 0F 01 00 01 4B EB"),
    "Index 10": ("Index 10", "01 02 10 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 10 01 00 01 02 24"),
    "Index 11": ("Index 11", "01 02 11 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 11 01 00 01 B6 52"),
    "Index 12": ("Index 12", "01 02 12 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 12 01 00 01 6A C9"),
    "Index 13": ("Index 13", "01 02 13 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 13 01 00 01 DE BF"),
    "Index 14": ("Index 14", "01 02 14 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 14 01 00 01 F3 EE"),
    "Index 15": ("Index 15", "01 02 15 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 15 01 00 01 47 98"),
    "Index 16": ("Index 16", "01 02 16 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 16 01 00 01 9B 03"),
    "Index 17": ("Index 17", "01 02 17 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 17 01 00 01 2F 75"),
    "Index 18": ("Index 18", "01 02 18 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 18 01 00 01 C1 A1"),
    "Index 19": ("Index 19", "01 02 19 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 19 01 00 01 75 D7"),
    "Index 1A": ("Index 1A", "01 02 1A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1A 01 00 01 A9 4C"),
    "Index 1B": ("Index 1B", "01 02 1B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1B 01 00 01 1D 3A"),
    "Index 1C": ("Index 1C", "01 02 1C 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1C 01 00 01 30 6B"),
    "Index 1D": ("Index 1D", "01 02 1D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1D 01 00 01 84 1D"),
    "Index 1E": ("Index 1E", "01 02 1E 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1E 01 00 01 58 86"),
    "Index 1F": ("Index 1F", "01 02 1F 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 1F 01 00 01 EC F0"),
    "Index 20": ("Index 20", "01 02 20 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 20 01 00 01 EB 08"),
    "Index 21": ("Index 21", "01 02 21 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 21 01 00 01 5F 7E"),
    "Index 22": ("Index 22", "01 02 22 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 22 01 00 01 83 E5"),
    "Index 23": ("Index 23", "01 02 23 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 23 01 00 01 37 93"),
    "Index 24": ("Index 24", "01 02 24 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 24 01 00 01 1A C2"),
    "Index 25": ("Index 25", "01 02 25 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 25 01 00 01 AE B4"),
    "Index 26": ("Index 26", "01 02 26 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 26 01 00 01 72 2F"),
    "Index 27": ("Index 27", "01 02 27 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 27 01 00 01 C6 59"),
    "Index 28": ("Index 28", "01 02 28 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 28 01 00 01 28 8D"),
    "Index 29": ("Index 29", "01 02 29 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 29 01 00 01 9C FB"),
    "Index 2A": ("Index 2A", "01 02 2A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2A 01 00 01 40 60"),
    "Index 2B": ("Index 2B", "01 02 2B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2B 01 00 01 F4 16"),
    "Index 2C": ("Index 2C", "01 02 2C 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2C 01 00 01 D9 47"),
    "Index 2D": ("Index 2D", "01 02 2D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2D 01 00 01 6D 31"),
    "Index 2E": ("Index 2E", "01 02 2E 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2E 01 00 01 B1 AA"),
    "Index 2F": ("Index 2F", "01 02 2F 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 2F 01 00 01 05 DC"),
    "Index 30": ("Index 30", "01 02 30 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 30 01 00 01 4C 13"),
    "Index 31": ("Index 31", "01 02 31 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 31 01 00 01 F8 65"),
    "Index 32": ("Index 32", "01 02 32 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 32 01 00 01 24 FE"),
    "Index 33": ("Index 33", "01 02 33 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 33 01 00 01 90 88"),
    "Index 34": ("Index 34", "01 02 34 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 34 01 00 01 BD D9"),
    "Index 35": ("Index 35", "01 02 35 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 35 01 00 01 09 AF"),
    "Index 36": ("Index 36", "01 02 36 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 36 01 00 01 D5 34"),
    "Index 37": ("Index 37", "01 02 37 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 37 01 00 01 61 42"),
    "Index 38": ("Index 38", "01 02 38 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 38 01 00 01 8F 96"),
    "Index 39": ("Index 39", "01 02 39 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 39 01 00 01 3B E0"),
    "Index 3A": ("Index 3A", "01 02 3A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3A 01 00 01 E7 7B"),
    "Index 3B": ("Index 3B", "01 02 3B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3B 01 00 01 53 0D"),
    "Index 3C": ("Index 3C", "01 02 3C 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3C 01 00 01 7E 5C"),
    "Index 3D": ("Index 3D", "01 02 3D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3D 01 00 01 CA 2A"),
    "Index 3E": ("Index 3E", "01 02 3E 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3E 01 00 01 16 B1"),
    "Index 3F": ("Index 3F", "01 02 3F 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 3F 01 00 01 A2 C7"),
    "Index 40": ("Index 40", "01 02 40 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 40 01 00 01 39 51"),
    "Index 41": ("Index 41", "01 02 41 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 41 01 00 01 8D 27"),
    "Index 42": ("Index 42", "01 02 42 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 42 01 00 01 51 BC"),
    "Index 43": ("Index 43", "01 02 43 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 43 01 00 01 E5 CA"),
    "Index 44": ("Index 44", "01 02 44 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 44 01 00 01 C8 9B"),
    "Index 45": ("Index 45", "01 02 45 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 45 01 00 01 7C ED"),
    "Index 46": ("Index 46", "01 02 46 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 46 01 00 01 A0 76"),
    "Index 47": ("Index 47", "01 02 47 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 47 01 00 01 14 00"),
    "Index 48": ("Index 48", "01 02 48 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 48 01 00 01 FA D4"),
    "Index 49": ("Index 49", "01 02 49 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 49 01 00 01 4E A2"),
    "Index 4A": ("Index 4A", "01 02 4A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 4A 01 00 01 92 39"),
    "Index 4B": ("Index 4B", "01 02 4B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 4B 01 00 01 26 4F"),
    "Index 4C": ("Index 4C", "01 02 4C 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 4C 01 00 01 00 00"),
    "Index 4D": ("Index 4D", "01 02 4D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 4D 01 00 01 00 00"),
    "Index 4E": ("Index 4E", "01 02 4E 01 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 4E 01 00 01 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Chang Config": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Index": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Poll On Demand Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "01-10 ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
}
RX_ORDER = ["Chang Config", "Get Index", "Poll On Demand Response", "01-10 ok resp"]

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
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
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
        # response time is NOT enforced (only the data is checked)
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
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from SL004.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SL004"
ans = EMPTY
countf = EMPTY
dut = EMPTY

def count():
    global countf
    countf = vb_add(countf, 1)
    log("\r\n")
    log("** FAIL **")

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SL004")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        reset()
        log("--- Poll On Demand")
        send(" Poll On Demand", tmo=10000)
        result = wait("Poll On Demand Response", 1, 10000)
        pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- English ")
        if truthy(vb_or(vb_or(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1")), vb_eq(readerType, "USAT")), vb_eq(readerType, "USAT_SRED"))):
            send(" English", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" English (NEO2)", tmo=10000)
        result = wait("Chang Config", 1, 10000)
    if vb_ne(result, 0):
        dut = msgbox("Is it ViVOpay 5000?", 4)
        if vb_eq(dut, 6):
            reset()
            log("\r\n")
            log("--- Visa Wave Scheme ")
            send(" Visa Wave Scheme", tmo=10000)
            pause(3000)
            result = wait("Poll On Demand Response", 1, 10000)
            pause(5000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Visa Wave")
        if truthy(vb_or(vb_or(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1")), vb_eq(readerType, "USAT")), vb_eq(readerType, "USAT_SRED"))):
            send(" Visa Wave", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" Visa Wave (NEO2)", tmo=10000)
        result = wait("Chang Config", 1, 10000)
    countf = 0
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        pause(1000)
        log("--- Index 00")
        send(" Index 00", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Welcome)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        pause(1000)
        log("--- Index 01")
        send(" Index 01", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Thank You)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 02")
        send(" Index 02", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Thank You)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 03")
        send(" Index 03", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Transaction Completed)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 04")
        send(" Index 04", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Use Other VISA Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 05")
        send(" Index 05", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Use Alternative Payment Method)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 06")
        send(" Index 06", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Present One Card Only)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 07")
        send(" Index 07", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (International Card Only)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 08")
        send(" Index 08", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Try Again)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 09")
        send(" Index 09", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (International Card Only)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0a")
        send(" Index 0a", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Sign Receipt)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0b")
        send(" Index 0b", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Sign Receipt)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0c")
        send(" Index 0c", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Enter PIN)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0d")
        send(" Index 0d", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Offline Amount)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0e")
        send(" Index 0e", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Enter PIN)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 0f")
        send(" Index 0f", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Signature Required)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 10")
        send(" Index 10", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 11")
        send(" Index 11", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Present Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 12")
        send(" Index 12", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Remove Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 13")
        send(" Index 13", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Processing)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 14")
        send(" Index 14", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Declined)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 15")
        send(" Index 15", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Terminated)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 16")
        send(" Index 16", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (See Mobile Phone)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 17")
        send(" Index 17", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Not Accepted)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 18")
        send(" Index 18", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Insert Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 19")
        send(" Index 19", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Refund)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1A")
        send(" Index 1A", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (STOP)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1B")
        send(" Index 1B", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Tap Or Swipe Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1C")
        send(" Index 1C", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (DONE)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1D")
        send(" Index 1D", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Fail)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1E")
        send(" Index 1E", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Approved, Bal: )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 1F")
        send(" Index 1F", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Declined, Bal:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 20")
        send(" Index 20", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Wait)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 21")
        send(" Index 21", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Not Connected)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 22")
        send(" Index 22", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Balance:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 23")
        send(" Index 23", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Please Wait)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 24")
        send(" Index 24", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Card Read OK Remove Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 25")
        send(" Index 25", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Approved)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 26")
        send(" Index 26", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Available:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 27")
        send(" Index 27", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Amount: )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 28")
        send(" Index 28", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Present Card:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 29")
        send(" Index 29", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (No Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2A")
        send(" Index 2A", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Use Chip & PIN)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2B")
        send(" Index 2B", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Try Again)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2C")
        send(" Index 2C", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Not Authorized)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2D")
        send(" Index 2D", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Initializing Please wait...)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2E")
        send(" Index 2E", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Try Other Interface)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 2F")
        send(" Index 2F", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Use Other Card)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 30")
        send(" Index 30", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Time Out)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 31")
        send(" Index 31", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Cancel)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 32")
        send(" Index 32", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Authorizing)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 33")
        send(" Index 33", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Too Many Taps)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 34")
        send(" Index 34", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (PIN Required)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 35")
        send(" Index 35", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Declined See Transit Auth)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 36")
        send(" Index 36", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 37")
        send(" Index 37", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 38")
        send(" Index 38", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (PIN Try Limit Exceeded)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 39")
        send(" Index 39", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3A")
        send(" Index 3A", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Amount exceed transaction limit)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3B")
        send(" Index 3B", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Processing Error)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3C")
        send(" Index 3C", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3D")
        send(" Index 3D", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (PIN Error)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3E")
        send(" Index 3E", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ABM Not Supported)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 3F")
        send(" Index 3F", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (CARD EXPIRED)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 40")
        send(" Index 40", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Blacklist)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 41")
        send(" Index 41", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See ( )", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 42")
        send(" Index 42", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (CALL YOUR BANK)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 43")
        send(" Index 43", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Offline Approved)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 44")
        send(" Index 44", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Offline Approved Balance:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 45")
        send(" Index 45", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Offline Declined)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 46")
        send(" Index 46", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Offline Declined Balance:)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 47")
        send(" Index 47", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ODA Performed, SDA success)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 48")
        send(" Index 48", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ODA Performed, fDDA Success)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 49")
        send(" Index 49", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ODA Performed, SDA Fail)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 4A")
        send(" Index 4A", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ODA Performed, fDDA Fail)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 4B")
        send(" Index 4B", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (ODA Fail)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 4C")
        send(" Index 4C", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Card Detect)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 4D")
        send(" Index 4D", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Card Detect)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Index 4E")
        send(" Index 4E", tmo=10000)
        result = wait("Get Index", 1, 10000)
    if vb_eq(result, 1):
        ans = msgbox("Do you See (Card Detect)", 4)
        if vb_eq(ans, 7):
            count()
    else:
        count()
    if vb_ne(countf, 0):
        result = 0
    else:
        result = 1
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
