import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ADPT009.txt, command body, original frame)
SEQ = {
    "PT Start": ("PT Start", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 19 1D"),
    "power ON": ("power ON", "2C 12 20", "56 69 56 4F 74 65 63 68 32 00 2C 12 00 01 20 21 A9"),
    "select AID_Lavina": ("select AID_Lavina", "2C 13 20 00 A4 04 00 07 A0 00 00 00 04 10 10 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 0E 20 00 A4 04 00 07 A0 00 00 00 04 10 10 00 25 D1"),
    "GET DATA": ("GET DATA", "2C 13 20 00 CA 9F 7F 2D", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 CA 9F 7F 2D 2A 53"),
    "record 0": ("record 0", "2C 13 20 00 B0 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 00 00 00 54 C0"),
    "record 1": ("record 1", "2C 13 20 00 B0 01 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 01 00 00 64 F7"),
    "record 2": ("record 2", "2C 13 20 00 B0 02 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 02 00 00 34 AE"),
    "record 3": ("record 3", "2C 13 20 00 B0 03 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 03 00 00 04 99"),
    "record 4": ("record 4", "2C 13 20 00 B0 04 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 04 00 00 94 1C"),
    "record 5": ("record 5", "2C 13 20 00 B0 05 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 05 00 00 A4 2B"),
    "record 6": ("record 6", "2C 13 20 00 B0 06 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 06 00 00 F4 72"),
    "record 7": ("record 7", "2C 13 20 00 B0 07 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 07 00 00 C4 45"),
    "record 8": ("record 8", "2C 13 20 00 B0 08 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 08 00 00 F5 69"),
    "record 9": ("record 9", "2C 13 20 00 B0 09 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 09 00 00 C5 5E"),
    "record A": ("record A", "2C 13 20 00 B0 0A 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0A 00 00 95 07"),
    "record B": ("record B", "2C 13 20 00 B0 0B 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0B 00 00 A5 30"),
    "record C": ("record C", "2C 13 20 00 B0 0C 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0C 00 00 35 B5"),
    "record D": ("record D", "2C 13 20 00 B0 0D 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0D 00 00 05 82"),
    "record E": ("record E", "2C 13 20 00 B0 0E 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0E 00 00 55 DB"),
    "record F": ("record F", "2C 13 20 00 B0 0F 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 0F 00 00 65 EC"),
    "record 10": ("record 10", "2C 13 20 00 B0 10 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 10 00 00 37 83"),
    "record 11": ("record 11", "2C 13 20 00 B0 11 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 11 00 00 07 B4"),
    "record 12": ("record 12", "2C 13 20 00 B0 12 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 12 00 00 57 ED"),
    "record 13": ("record 13", "2C 13 20 00 B0 13 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 13 00 00 67 DA"),
    "record 14": ("record 14", "2C 13 20 00 B0 14 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 14 00 00 F7 5F"),
    "record 15": ("record 15", "2C 13 20 00 B0 15 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 15 00 00 C7 68"),
    "record 16": ("record 16", "2C 13 20 00 B0 16 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 16 00 00 97 31"),
    "record 17": ("record 17", "2C 13 20 00 B0 17 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 17 00 00 A7 06"),
    "record 18": ("record 18", "2C 13 20 00 B0 18 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 18 00 00 96 2A"),
    "record 19": ("record 19", "2C 13 20 00 B0 19 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 19 00 00 A6 1D"),
    "record 1A": ("record 1A", "2C 13 20 00 B0 1A 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1A 00 00 F6 44"),
    "record 1B": ("record 1B", "2C 13 20 00 B0 1B 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1B 00 00 C6 73"),
    "record 1C": ("record 1C", "2C 13 20 00 B0 1C 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1C 00 00 56 F6"),
    "record 1D": ("record 1D", "2C 13 20 00 B0 1D 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1D 00 00 66 C1"),
    "record 1E": ("record 1E", "2C 13 20 00 B0 1E 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1E 00 00 36 98"),
    "record 1F": ("record 1F", "2C 13 20 00 B0 1F 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 1F 00 00 06 AF"),
    "record 20": ("record 20", "2C 13 20 00 B0 20 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 20 00 00 92 46"),
    "record 21": ("record 21", "2C 13 20 00 B0 21 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 21 00 00 A2 71"),
    "record 22": ("record 22", "2C 13 20 00 B0 22 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 22 00 00 F2 28"),
    "record 23": ("record 23", "2C 13 20 00 B0 23 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 23 00 00 C2 1F"),
    "record 24": ("record 24", "2C 13 20 00 B0 24 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 24 00 00 52 9A"),
    "record 25": ("record 25", "2C 13 20 00 B0 25 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 25 00 00 62 AD"),
    "record 26": ("record 26", "2C 13 20 00 B0 26 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 26 00 00 32 F4"),
    "record 27": ("record 27", "2C 13 20 00 B0 27 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 27 00 00 02 C3"),
    "record 28": ("record 28", "2C 13 20 00 B0 28 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 28 00 00 33 EF"),
    "record 29": ("record 29", "2C 13 20 00 B0 29 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 29 00 00 03 D8"),
    "record 2A": ("record 2A", "2C 13 20 00 B0 2A 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2A 00 00 53 81"),
    "record 2B": ("record 2B", "2C 13 20 00 B0 2B 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2B 00 00 63 B6"),
    "record 2C": ("record 2C", "2C 13 20 00 B0 2C 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2C 00 00 F3 33"),
    "record 2D": ("record 2D", "2C 13 20 00 B0 2D 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2D 00 00 C3 04"),
    "record 2E": ("record 2E", "2C 13 20 00 B0 2E 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2E 00 00 93 5D"),
    "record 2F": ("record 2F", "2C 13 20 00 B0 2F 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 2F 00 00 A3 6A"),
    "record 30": ("record 30", "2C 13 20 00 B0 30 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 30 00 00 F1 05"),
    "record 31": ("record 31", "2C 13 20 00 B0 31 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 31 00 00 C1 32"),
    "record 32": ("record 32", "2C 13 20 00 B0 32 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 32 00 00 91 6B"),
    "record 33": ("record 33", "2C 13 20 00 B0 33 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 33 00 00 A1 5C"),
    "record 34": ("record 34", "2C 13 20 00 B0 34 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 34 00 00 31 D9"),
    "record 35": ("record 35", "2C 13 20 00 B0 35 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 35 00 00 01 EE"),
    "record 36": ("record 36", "2C 13 20 00 B0 36 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 36 00 00 51 B7"),
    "record 37": ("record 37", "2C 13 20 00 B0 37 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 37 00 00 61 80"),
    "record 38": ("record 38", "2C 13 20 00 B0 38 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 38 00 00 50 AC"),
    "record 39": ("record 39", "2C 13 20 00 B0 39 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 39 00 00 60 9B"),
    "record 3A": ("record 3A", "2C 13 20 00 B0 3A 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 3A 00 00 30 C2"),
    "record 3B": ("record 3B", "2C 13 20 00 B0 3B 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 3B 00 00 00 F5"),
    "record 3C": ("record 3C", "2C 13 20 00 B0 3C 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 3C 00 00 90 70"),
    "record select": ("record select", "2C 13 20 00 A4 08 00 02 00 03 00", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 09 20 00 A4 08 00 02 00 03 00 F9 F1"),
    "record 00": ("record 00", "2C 13 20 00 B0 00 00 06", "56 69 56 4F 74 65 63 68 32 00 2C 13 00 06 20 00 B0 00 00 06 92 A0"),
    "Stop PT": ("Stop PT", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 38 0D"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "SW1 SW2": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 90 00",
    "2C OK": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}
RX_ORDER = ["SW1 SW2", "2C OK"]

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
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from ADPT009.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ADPT009"
Fail = EMPTY
i = EMPTY
Pass = EMPTY
recordno = EMPTY

def The_Test():
    global Fail, Pass, i, recordno, result
    log("---------- READ Record ----------")
    i = 0
    _t1_end = vb_num(60)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        recordno = vb_hex(i)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "\r\n", "Read record ", recordno))
            send(cat("record ", recordno), tmo=3000)
            result = wait("2C OK", 1, 3000)
        if vb_ne(result, 0):
            Pass = vb_add(Pass, 1)
        else:
            Fail = vb_add(Fail, 1)
        i = vb_num(i) + _t1_step
    log(cat("\r\n", "PASSED = ", Pass, "\r\n", "FAILED = ", Fail))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT009")
try:
    Pass = 0
    Fail = 0
    result = 1
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(500)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "PT Start"))
        send("PT Start", tmo=3000)
        result = wait("2C OK", 1, 3000)
    if vb_ne(result, 0):
        msgbox("Insert test card CS-5787 --> Press OK.", 0, "Test step")
        reset()
        log(cat("\r\n", "\r\n", "power ON", "\r\n"))
        send("power ON", tmo=3000)
        result = wait("2C OK", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "select AID_Lavina", "\r\n"))
        send("select AID_Lavina", tmo=3000)
        result = wait("2C OK", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "GET DATA", "\r\n"))
        send("select AID_Lavina", tmo=3000)
        result = wait("2C OK", 1, 3000)
    The_Test()
    if vb_ne(Fail, 0):
        result = 0
    else:
        result = 1
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(1200)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
