import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR900-2.txt, command body, original frame)
SEQ = {
    "83-00": ("83-00", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "80-00 1": ("80-00 1", "80 00 30 43 36 46 46 44 38 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 37 45 30 35 35 39 33 34 35 37 32 46 43 39 37 38 36 41 37 31 44 44 35 32 41 36 36 42 43 43 35 37 39 31 32 32 31 33 35 39 37 39 33 38 33 35 35 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 43 36 46 46 44 38 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 37 45 30 35 35 39 33 34 35 37 32 46 43 39 37 38 36 41 37 31 44 44 35 32 41 36 36 42 43 43 35 37 39 31 32 32 31 33 35 39 37 39 33 38 33 35 35 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 D5 0B"),
    "80-00 2": ("80-00 2", "80 00 31 34 33 44 43 37 32 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 30 38 30 39 30 42 39 32 41 35 45 38 46 39 43 30 37 44 43 36 35 36 34 36 46 37 42 41 43 34 46 38 39 32 34 36 35 35 37 39 35 37 35 34 39 33 38 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 33 44 43 37 32 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 30 38 30 39 30 42 39 32 41 35 45 38 46 39 43 30 37 44 43 36 35 36 34 36 46 37 42 41 43 34 46 38 39 32 34 36 35 35 37 39 35 37 35 34 39 33 38 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 90 54"),
    "80-01": ("80-01", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 34 45 35 46 38 37 30 32 42 45 37 36 45 42 35 46 44 34 36 42 31 35 30 44 37 46 33 44 38 46 30 37 32 41 42 35 33 32 31 39 30 31 39 36 31 37 39 36 31 36 45 41 41 37 44 38 41 42 45 30 36 44 46 36 33 33 39 36 36 43 42 41", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 34 45 35 46 38 37 30 32 42 45 37 36 45 42 35 46 44 34 36 42 31 35 30 44 37 46 33 44 38 46 30 37 32 41 42 35 33 32 31 39 30 31 39 36 31 37 39 36 31 36 45 41 41 37 44 38 41 42 45 30 36 44 46 36 33 33 39 36 36 43 42 41 7F 96"),
    "81-00": ("81-00", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 45 36 34 43 44 43 41 31 38 42 45 30 38 38 30 43 32 32 35 31 46 36 45 39 36 43 41 31 46 45 31 33 43 43 46 42 31 46 32 32 43 31 41 36 36 37 43 39 36 38 38 42 46 38 34 31 34 43 36 30 30 34 38 37 42 38 44 35 41 32 33 31 31 34 46 37 42 33 33 31 45 42 42 39 38 39 34 34 31 44 31 39", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 45 36 34 43 44 43 41 31 38 42 45 30 38 38 30 43 32 32 35 31 46 36 45 39 36 43 41 31 46 45 31 33 43 43 46 42 31 46 32 32 43 31 41 36 36 37 43 39 36 38 38 42 46 38 34 31 34 43 36 30 30 34 38 37 42 38 44 35 41 32 33 31 31 34 46 37 42 33 33 31 45 42 42 39 38 39 34 34 31 44 31 39 AA 1A"),
    "80-03 Index 54h": ("80-03 Index 54h", "80 03 54 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", "56 69 56 4F 74 65 63 68 32 00 80 03 00 59 54 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33 F6 77"),
    "81-0A KCV 54h": ("81-0A KCV 54h", "81 0A 54", "56 69 56 4F 74 65 63 68 32 00 81 0A 00 01 54 52 ED"),
    "DFEC47 = 00": ("DFEC47 = 00", "04 00 DF EC 47 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EC 47 01 00 00 00"),
    "DFEC47 = 01": ("DFEC47 = 01", "04 00 DF EC 47 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EC 47 01 01 00 00"),
    "02-40": ("02-40", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 93 17"),
    "03-40": ("03-40", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "60-10": ("60-10", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
    "Burst mode Off": ("Burst mode Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "80-03 (KIII/IV)": ("80-03 (KIII/IV)", "80 03 51 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", "56 69 56 4F 74 65 63 68 32 00 80 03 00 59 51 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33 F6 77"),
    "81-0A": ("81-0A", "81 0A 51", "56 69 56 4F 74 65 63 68 32 00 81 0A 00 01 51 52 ED"),
    "90-12 (dki same) key = 1234567890123456": ("90-12 (dki same) key = 1234567890123456", "90 12 01 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36", "56 69 56 4F 74 65 63 68 32 00 90 12 00 11 01 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36 00 00"),
    "90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9": ("90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9", "90 12 01 13 AD BF 6E 40 75 52 46 75 13 0D 70 23 8C 64 B9", "56 69 56 4F 74 65 63 68 32 00 90 12 00 11 01 13 AD BF 6E 40 75 52 46 75 13 0D 70 23 8C 64 B9 3C F6"),
    "90-12 (rki same) key = 0123456789abcdeffedcba9876543210": ("90-12 (rki same) key = 0123456789abcdeffedcba9876543210", "90 12 01 01 23 45 67 89 AB CD EF FE DC BA 98 76 54 32 10", "56 69 56 4F 74 65 63 68 32 00 90 12 00 11 01 01 23 45 67 89 AB CD EF FE DC BA 98 76 54 32 10 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "90 00": "56 69 56 4F 74 65 63 68 32 00 90 00 00 00 A2 78",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "83-00 rx": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00",
    "80-xx rx": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-00 rx": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "81-0A rx": "56 69 56 4F 74 65 63 68 32 00 81 00 00 03",
    "DFEC48": "DF EC 48 10 C6 6C 8F 8A 9E 28 4C DD BE 56 CC E2 50 53 0B 1B",
    "DFEC21": "DF EC 21 10 C6 6C 8F 8A 9E 28 4C DD BE 56 CC E2 50 53 0B 1B",
    "DKI key, CL, VISA card": "DF EC 48 10 B9 FF 2D 64 91 6E 42 9A 99 0F E2 41 07 AD 18 B3",
    "DKI key, CT, T=0 card": "DF EC 48 10 B9 FF 2D 64 91 6E 42 9A 99 0F E2 41 07 AD 18 B3",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "": "DF EC 48 10",
    "60-10 0010": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 0004": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
    "60-12 0002": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00",
}
RX_ORDER = ["90 00", "Poll Response", "83-00 rx", "80-xx rx", "81-00 rx", "81-0A rx", "DFEC48", "DFEC21", "DKI key, CL, VISA card", "DKI key, CT, T=0 card", "04 00", "02 23", "03 23", "", "60-10 0010", "60-11 0004", "60-12 0002"]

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
#  Converted from CR900-2.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR900-2"
i = EMPTY
r = []
rkicheck = EMPTY
r = vb_dim(8)

def pod():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(500)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR900-2")
try:
    rkicheck = msgbox("Do you load Retail MAC Salt key via RKI successfully?", 4)
    if vb_eq(rkicheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Burst mode Off")
            send("burst mode off", tmo=2000)
            result = wait("04 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Loading Retail MAC Salt")
            send("81-0A KCV 54h", tmo=2000)
            result = wait("81-0A rx", 1, 2000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9")
            send("90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9", tmo=2000)
            result = wait("90 00", 1, 2000)
        i = 1
        _t1_end = vb_num(2)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            if vb_ne(result, 0):
                if vb_eq(i, 1):
                    if vb_ne(result, 0):
                        reset()
                        log("\r\n")
                        log("--- DFEC47 = 01")
                        send("DFEC47 = 01", tmo=2000)
                        result = wait("04 00", 1, 2000)
                elif vb_eq(i, 2):
                    if vb_ne(result, 0):
                        reset()
                        log("\r\n")
                        log("--- DFEC47 = 00")
                        send("DFEC47 = 00", tmo=2000)
                        result = wait("04 00", 1, 2000)
                pod()
                reset()
                log("\r\n")
                log("--- 60-10")
                send("60-10", tmo=8000)
                msgbox("Insert cad (EMV Test Card V2 T=0) --> Click OK", 0)
                result = wait("60-10 0010", 1, 8000)
                pause(200)
                if vb_ne(result, 0):
                    result = wait("DFEC21", 1, 5000)
                if truthy(vb_and(vb_ne(result, 0), vb_eq(i, 1))):
                    result = wait("DFEC48", 1, 5000)
                if truthy(vb_and(vb_ne(result, 0), vb_eq(i, 2))):
                    result = wait("DFEC48", 1, 1200)
                    ReverseResult(result)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-11")
                send("60-11", tmo=8000)
                result = wait("60-11 0004", 1, 8000)
                pause(500)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-12")
                send("60-12", tmo=8000)
                result = wait("60-12 0002", 1, 8000)
                pause(500)
                msgbox("Remove card --> Click OK", 0)
            i = vb_num(i) + _t1_step
    else:
        log("Please load key via RKI first.....")
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
