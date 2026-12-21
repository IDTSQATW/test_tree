import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in MF000450.txt, command body, original frame)
SEQ = {
    "PT Start": ("PT Start", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Antenna Enable": ("Antenna Enable", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "Poll for Token (10 sec)": ("Poll for Token (10 sec)", "2C 02 0A 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0A 00 B1 E4"),
    "2C-06 auth sector 0": ("2C-06 auth sector 0", "2C 06 01 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8"),
    "MiFare Read 1 Block - Start at Block 0": ("MiFare Read 1 Block - Start at Block 0", "2C 07 31 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 00 00 00"),
    "MiFare Read 3 Block - Start at Block 0": ("MiFare Read 3 Block - Start at Block 0", "2C 07 33 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 00 00 00"),
    "MiFare Read 5 Block - Start at Block 0": ("MiFare Read 5 Block - Start at Block 0", "2C 07 35 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 35 00 00 00"),
    "MiFare Read 15 Block - Start at Block 0": ("MiFare Read 15 Block - Start at Block 0", "2C 07 3F 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 3F 00 00 00"),
    "MiFare Read next 15 Block - Start at Block 19": ("MiFare Read next 15 Block - Start at Block 19", "2C 07 3F 13", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 3F 13 00 00"),
    "MiFare Read next 15 Block - Start at Block 39": ("MiFare Read next 15 Block - Start at Block 39", "2C 07 3F 27", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 3F 27 00 00"),
    "MiFare Read next 2 Block - Start at Block 59": ("MiFare Read next 2 Block - Start at Block 59", "2C 07 32 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 32 3B 00 00"),
    "MiFare Read next 3 Block - Start at Block 59": ("MiFare Read next 3 Block - Start at Block 59", "2C 07 33 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 3B 00 00"),
    "MiFare Read next 1 Block - Start at Block 59 (Neg)": ("MiFare Read next 1 Block - Start at Block 59 (Neg)", "2C 07 31 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 3B 00 00"),
    "MiFare Read next 4 Block - Start at Block 59 (Neg)": ("MiFare Read next 4 Block - Start at Block 59 (Neg)", "2C 07 34 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 34 3B 00 00"),
    "MiFare Read next 5 Block - Start at Block 59 (Neg)": ("MiFare Read next 5 Block - Start at Block 59 (Neg)", "2C 07 35 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 35 3B 00 00"),
    "MiFare Read next 3 Block - Start at Block 60": ("MiFare Read next 3 Block - Start at Block 60", "2C 07 33 3C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 3C 00 00"),
    "MiFare Read next 4 Block - Start at Block 60 (Neg)": ("MiFare Read next 4 Block - Start at Block 60 (Neg)", "2C 07 34 3C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 34 3C 00 00"),
    "MiFare Read next 2 Block - Start at Block 61": ("MiFare Read next 2 Block - Start at Block 61", "2C 07 32 3D", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 32 3D 00 00"),
    "MiFare Read next 3 Block - Start at Block 61 (Neg)": ("MiFare Read next 3 Block - Start at Block 61 (Neg)", "2C 07 33 3D", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 3D 00 00"),
    "MiFare Read next 1 Block - Start at Block 62": ("MiFare Read next 1 Block - Start at Block 62", "2C 07 31 3E", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 3E 00 00"),
    "MiFare Read next 2 Block - Start at Block 62 (Neg)": ("MiFare Read next 2 Block - Start at Block 62 (Neg)", "2C 07 32 3E", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 32 3E 00 00"),
    "MiFare Read next 1 Block - Start at Block 63": ("MiFare Read next 1 Block - Start at Block 63", "2C 07 31 3F", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 3F 00 00"),
    "Read Block #59": ("Read Block #59", "2C 07 31 3B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 3B C1 28"),
    "MiFare Read next 1 Block - Start at Block 35": ("MiFare Read next 1 Block - Start at Block 35", "2C 07 31 23", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 23 00 00"),
    "MiFare Read next 2 Block - Start at Block 63": ("MiFare Read next 2 Block - Start at Block 63", "2C 07 32 3F", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 32 3F 00 00"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8": ("Raw 2C 06 01 01 FF FF FF FF FF FF", "2C 06 01 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "MiFare Read 1 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "MiFare Read 3 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22",
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "MiFare Read next 2 Block - Start at Block 61 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 DB D5",
    "MiFare Read next 1 Block - Start at Block 62 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 D7 CD",
    "MiFare Read Error Expected - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Read next 1 Block - Start at Block 63 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 ?? FF FF FF FF FF FF",
    "MiFare Read next 1 Block - Start at Block 35 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 69 FF FF FF FF FF FF 5C 83",
}
RX_ORDER = ["MiFare Read 1 Block - Start at Block 0 - (OK)", "MiFare Read 3 Block - Start at Block 0 - (OK)", "MiFare Read 5 Block - Start at Block 0 - (OK)", "MiFare Read 15 Block - Start at Block 0 - (OK)", "MiFare Read next 15 Block - Start at Block 19 - (OK)", "MiFare Read next 15 Block - Start at Block 39 - (OK)", "MiFare Read next 2 Block - Start at Block 59 - (OK)", "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", "MiFare Read next 2 Block - Start at Block 61 - (OK)", "MiFare Read next 1 Block - Start at Block 62 - (OK)", "MiFare Read Error Expected - (OK)", "PT command (OK)", "Antenna Enable (OK)", "Poll for Token (OK)", "MiFare Read next 1 Block - Start at Block 63 (OK)", "MiFare Read next 1 Block - Start at Block 35 (OK)"]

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
#  Converted from MF000450.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "MF000450"
MyInput = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000450")
try:
    result = 1
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(500)
    MyInput = msgbox("Did you run populate BLOCK script?", 4, "Test Step")
    if vb_eq(MyInput, 6):
        if vb_ne(result, 0):
            reset()
            send("PT Start", tmo=10000)
            result = wait("PT command (OK)", 1, 10000)
        if vb_ne(result, 0):
            reset()
            send("Antenna Enable", tmo=10000)
            result = wait("Antenna Enable (OK)", 1, 10000)
        if vb_ne(result, 0):
            reset()
            send("Poll for Token (10 sec)", tmo=10000)
            result = wait("Poll for Token (OK)", 1, 10000)
        send("", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8", "H")
        pause(1500)
        if vb_ne(result, 0):
            reset()
            log("----- Read 1 Block and start at Block 0. -----")
            send("MiFare Read 1 Block - Start at Block 0", tmo=10000)
            result = wait("MiFare Read 1 Block - Start at Block 0 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 3 Block and start at Block 0 (Blocks 0,1, and 2 are read). -----")
            send("MiFare Read 3 Block - Start at Block 0", tmo=10000)
            result = wait("MiFare Read 3 Block - Start at Block 0 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 5 Block and start at Block 0 (Blocks 0,1,2,4 and 5 are read --- Trailer Block 3 is skipped). -----")
            send("MiFare Read 5 Block - Start at Block 0", tmo=10000)
            result = wait("MiFare Read 5 Block - Start at Block 0 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 15 Block and start at Block 0 (Blocks 0 to 18 are read --- Trailer Blocks 3, 7, 11, and 15 are skipped). -----")
            send("MiFare Read 15 Block - Start at Block 0", tmo=10000)
            result = wait("MiFare Read 15 Block - Start at Block 0 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 15 Block and start at Block 19 (Blocks 19 to 38 are read --- Trailer Blocks 19, 23, 27, 31, 35 are skipped). -----")
            send("MiFare Read next 15 Block - Start at Block 19", tmo=10000)
            result = wait("MiFare Read next 15 Block - Start at Block 19 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 15 Block and start at Block 39 (Blocks 39 to 58 are read --- Trailer Blocks 39, 43, 47, 51, 55 are skipped). -----")
            send("MiFare Read next 15 Block - Start at Block 39", tmo=10000)
            result = wait("MiFare Read next 15 Block - Start at Block 39 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 2 Block and start at Block 59 (Blocks 59 to 61 are read --- Trailer Block 59 is skipped). -----")
            send("MiFare Read next 2 Block - Start at Block 59", tmo=10000)
            result = wait("MiFare Read next 2 Block - Start at Block 59 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 3 Block and start at Block 59 (Blocks 59 to 62 are read --- Trailer Block 59 is skipped). -----")
            send("MiFare Read next 3 Block - Start at Block 59", tmo=10000)
            result = wait("MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 2 Block and start at Block 61 (Blocks 61 to 62 are read). -----")
            send("MiFare Read next 2 Block - Start at Block 61", tmo=10000)
            result = wait("MiFare Read next 2 Block - Start at Block 61 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 1 Block and start at Block 62 (Block 62 is read). -----")
            send("MiFare Read next 1 Block - Start at Block 62", tmo=10000)
            result = wait("MiFare Read next 1 Block - Start at Block 62 - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 1 Block and start at Block 63 (Block 63 is read --- Block 63 is a Trailer Block, but not skipped because this is a single read and not multiple block read). -----")
            send("MiFare Read next 1 Block - Start at Block 63", tmo=10000)
            result = wait("MiFare Read next 1 Block - Start at Block 63 (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 2 Block and start at Block 63 (No blocks are read because there is nothing beyond Block 63). -----")
            send("MiFare Read next 2 Block - Start at Block 63", tmo=10000)
            result = wait("MiFare Read Error Expected - (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            send("Poll for Token (10 sec)", tmo=10000)
            result = wait("Poll for Token (OK)", 1, 10000)
        if vb_ne(result, 0):
            pause(500)
            reset()
            log("----- Read 1 Block and start at Block 35 (Block 35 is read --- Block 35 is a Trailer Block, but not skipped because this is a single read and not multiple block read). -----")
            send("MiFare Read next 1 Block - Start at Block 35", tmo=10000)
            result = wait("MiFare Read next 1 Block - Start at Block 35 (OK)", 1, 10000)
    elif vb_eq(MyInput, 7):
        msgbox("Sorry you cannot run this test until you run the populate BLOCK script with non-Zero ('00') data.", 0, "Test Msg")
        result = 0
        PrintMyResult(result)
    pause(1500)
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
