import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SGP100.txt, command body, original frame)
SEQ = {
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 1C 0E"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 86 AC"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33 6A 0A"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46 60 FB"),
    "C7-36 -- 03": ("C7-36 -- 03", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 5B C6"),
    "DFED11 = 00 = new 3-byte tags": ("DFED11 = 00 = new 3-byte tags", "04 00 DF ED 11 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF ED 11 01 00 00 00"),
    "DFED11 = 01 = old 2-byte tags": ("DFED11 = 01 = old 2-byte tags", "04 00 DF ED 11 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF ED 11 01 01 00 00"),
    "DFEF3D = 00 = new 3-byte tags (NEO2)": ("DFEF3D = 00 = new 3-byte tags (NEO2)", "04 00 DF EF 3D 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EF 3D 01 00 00 00"),
    "DFEF3D = 01 = old 2-byte tags (NEO2)": ("DFEF3D = 01 = old 2-byte tags (NEO2)", "04 00 DF EF 3D 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EF 3D 01 01 00 00"),
    "03-02": ("03-02", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "02-01": ("02-01", "02 01 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 15 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 FD 31"),
    "02-40": ("02-40", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 93 17"),
    "60-10": ("60-10", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
    "03-03": ("03-03", "03 03 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10", "56 69 56 4F 74 65 63 68 32 00 03 03 00 15 00 E3 00 06 31 32 33 34 35 36 9A 03 15 07 30 9F 21 03 10 10 10 49 5A"),
    "poll on demand": ("poll on demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "29-00": ("29-00", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "Get Groups 1 (03-06) ": ("Get Groups 1 (03-06)", "03 06 FF E4 01 01", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 01 96 42"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "1.01": "4E 45 4F 20 76 31 2E 30 31",
    "1.10": "4E 45 4F 20 76 31 2E 31 30",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-37 resp 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "C7-37 resp 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "FFF0": "FF F0",
    "FFF1": "FF F1",
    "FFF2": "FF F2",
    "FFF2 null data": "FF F2 08 00 00 00 00 00 00 00 00",
    "FFF3": "FF F3",
    "FFF4": "FF F4",
    "FFF5": "FF F5",
    "FFF7": "FF F7",
    "FFF8": "FF F8",
    "FFF9": "FF F9",
    "FFFA": "FF FA",
    "FFFB": "FF FB",
    "FFFD": "FF FD",
    "FFFE": "FF FE",
    "FFFF": "FF FF 05",
    "FFE0": "FF E0 05",
    "FFE1": "FF E1",
    "FFE2": "FF E2",
    "FFE3": "FF E3",
    "FFE4": "FF E4",
    "FFE5": "FF E5",
    "FFE6": "FF E6",
    "FFE8": "FF E8",
    "FFE9": "FF E9",
    "FFEA": "FF EA",
    "FFEE13": "FF EE 13",
    "FFEE14": "FF EE 14",
    "FFEE1F": "FF EE 1F",
    "FFEE12": "FF EE 12",
    "DFEE67": "DF EE 67",
    "DFEE34": "DF EE 34",
    "9F1E": "9F 1E",
    "9F1E null data": "9F 1E 08 00 00 00 00 00 00 00 00",
    "DFEE44": "DF EE 44",
    "DFEE35": "DF EE 35",
    "DF8126": "DF 81 26",
    "DFEE7E": "DF EE 7E",
    "DFEE37": "DF EE 37",
    "DFEE1C": "DF EE 1C",
    "DFEF29": "DF EF 29",
    "DFEE38": "DF EE 38",
    "DF8122": "DF 81 22",
    "DF8120": "DF 81 20",
    "DF8121": "DF 81 21",
    "DFEE4A": "DF EE 4A",
    "DFEE4B": "DF EE 4B",
    "DFEE4C": "DF EE 4C",
    "DFEE4D": "DF EE 4D",
    "DFEE2D": "DF EE 2D",
    "DFEE2E": "DF EE 2E",
    "DFEE2F": "DF EE 2F",
    "DFEE53": "DF EE 53",
    "DFEE54": "DF EE 54",
    "DFEE59": "DF EE 59",
    "DFEF17": "DF EF 17",
    "DFEF18": "DF EF 18",
    "DFEE02": "DF EE 02",
    "DFEE12": "DF EE 12",
}
RX_ORDER = ["1.01", "1.10", "erase key ok", "load kpk ok", "dukpt ok", "C7-37 resp 00", "C7-37 resp 03", "C7 00", "04 00", "FFF0", "FFF1", "FFF2", "FFF2 null data", "FFF3", "FFF4", "FFF5", "FFF7", "FFF8", "FFF9", "FFFA", "FFFB", "FFFD", "FFFE", "FFFF", "FFE0", "FFE1", "FFE2", "FFE3", "FFE4", "FFE5", "FFE6", "FFE8", "FFE9", "FFEA", "FFEE13", "FFEE14", "FFEE1F", "FFEE12", "DFEE67", "DFEE34", "9F1E", "9F1E null data", "DFEE44", "DFEE35", "DF8126", "DFEE7E", "DFEE37", "DFEE1C", "DFEF29", "DFEE38", "DF8122", "DF8120", "DF8121", "DFEE4A", "DFEE4B", "DFEE4C", "DFEE4D", "DFEE2D", "DFEE2E", "DFEE2F", "DFEE53", "DFEE54", "DFEE59", "DFEF17", "DFEF18", "DFEE02", "DFEE12"]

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
#  Converted from SGP100.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SGP100"
countf = EMPTY
enc = EMPTY
i = EMPTY
j = EMPTY
keycheck = EMPTY
msrcheck = EMPTY
neonew = EMPTY
neoold = EMPTY
r = []
readercheck = EMPTY
SN = EMPTY
r = vb_dim(28)

def precondition():
    global result
    reset()
    log("Erase All Keys...")
    send("Erase All Keys", tmo=2000)
    result = wait("erase key ok", 1, 2000)
    pause(500)

def loadkey_D():
    global result
    log("\r\n")
    log("Loading DUKPT key...")
    reset()
    send("Load Plaintext KPK Component (the 1st)", tmo=2000)
    result = wait("load kpk ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        send("Load Plaintext KPK Component (the last)", tmo=2000)
        result = wait("load kpk ok", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            send("Load KPK", tmo=2000)
            result = wait("load kpk ok", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                reset()
                send("Load DUKPT key (key index 5)", tmo=2000)
                result = wait("dukpt ok", 1, 2000)
                pause(500)
                if vb_ne(result, 0):
                    log(cat("\r\n", "OK!"))
                else:
                    log(cat("\r\n", "Load DUKPT key (key index 5): FAIL!"))
            else:
                log(cat("\r\n", "Load KPK: FAIL!"))
        else:
            log(cat("\r\n", "Load Plaintext KPK Component (the last): FAIL!"))
    else:
        log(cat("\r\n", "Load Plaintext KPK Component (the 1st): FAIL!"))

def countfail():
    global countf, j
    j = 1
    _t1_end = vb_num(28)
    _t1_step = vb_num(1)
    while (vb_num(j) <= _t1_end) if _t1_step >= 0 else (vb_num(j) >= _t1_end):
        if vb_eq(r[vb_int(j)], 1):
            countf = vb_add(countf, 1)
        j = vb_num(j) + _t1_step

def oldtagcheck():
    if vb_ne(result, 0):
        r[vb_int(1)] = wait(cat("FFF0", i), 1, 100)
        if vb_eq(r[vb_int(1)], 1):
            log(cat("\r\n", "FFF0...FAIL!"))
        r[vb_int(2)] = wait(cat("FFF1", i), 1, 100)
        if vb_eq(r[vb_int(2)], 1):
            log(cat("\r\n", "FFF1...FAIL!"))
        r[vb_int(3)] = wait(cat("FFF2", i), 1, 100)
        if vb_eq(r[vb_int(3)], 1):
            log(cat("\r\n", "FFF2...FAIL!"))
        r[vb_int(4)] = wait(cat("FFF3", i), 1, 100)
        if vb_eq(r[vb_int(4)], 1):
            log(cat("\r\n", "FFF3...FAIL!"))
        r[vb_int(5)] = wait(cat("FFF4", i), 1, 100)
        if vb_eq(r[vb_int(5)], 1):
            log(cat("\r\n", "FFF4...FAIL!"))
        r[vb_int(6)] = wait(cat("FFF5", i), 1, 100)
        if vb_eq(r[vb_int(6)], 1):
            log(cat("\r\n", "FFF5...FAIL!"))
        r[vb_int(7)] = wait(cat("FFF7", i), 1, 100)
        if vb_eq(r[vb_int(7)], 1):
            log(cat("\r\n", "FFF7...FAIL!"))
        r[vb_int(8)] = wait(cat("FFF8", i), 1, 100)
        if vb_eq(r[vb_int(8)], 1):
            log(cat("\r\n", "FFF8...FAIL!"))
        r[vb_int(9)] = wait(cat("FFF9", i), 1, 100)
        if vb_eq(r[vb_int(9)], 1):
            log(cat("\r\n", "FFF9...FAIL!"))
        r[vb_int(10)] = wait(cat("FFFA", i), 1, 100)
        if vb_eq(r[vb_int(10)], 1):
            log(cat("\r\n", "FFFA...FAIL!"))
        r[vb_int(11)] = wait(cat("FFFB", i), 1, 100)
        if vb_eq(r[vb_int(11)], 1):
            log(cat("\r\n", "FFFB...FAIL!"))
        r[vb_int(12)] = wait(cat("FFFD", i), 1, 100)
        if vb_eq(r[vb_int(12)], 1):
            log(cat("\r\n", "FFFD ...FAIL!"))
        r[vb_int(13)] = wait(cat("FFFE", i), 1, 100)
        if vb_eq(r[vb_int(13)], 1):
            log(cat("\r\n", "FFFE...FAIL!"))
        r[vb_int(14)] = wait(cat("FFFF", i), 1, 100)
        if vb_eq(r[vb_int(14)], 1):
            log(cat("\r\n", "FFFF...FAIL!"))
        r[vb_int(15)] = wait(cat("FFE0", i), 1, 100)
        if vb_eq(r[vb_int(15)], 1):
            log(cat("\r\n", "FFE0...FAIL!"))
        r[vb_int(16)] = wait(cat("FFE1", i), 1, 100)
        if vb_eq(r[vb_int(16)], 1):
            log(cat("\r\n", "FFE1...FAIL!"))
        r[vb_int(17)] = wait(cat("FFE2", i), 1, 100)
        if vb_eq(r[vb_int(17)], 1):
            log(cat("\r\n", "FFE2...FAIL!"))
        r[vb_int(18)] = wait(cat("FFE3", i), 1, 100)
        if vb_eq(r[vb_int(18)], 1):
            log(cat("\r\n", "FFE3...FAIL!"))
        r[vb_int(19)] = wait(cat("FFE4", i), 1, 100)
        if vb_eq(r[vb_int(19)], 1):
            log(cat("\r\n", "FFE4...FAIL!"))
        r[vb_int(20)] = wait(cat("FFE5", i), 1, 100)
        if vb_eq(r[vb_int(20)], 1):
            log(cat("\r\n", "FFE5...FAIL!"))
        r[vb_int(21)] = wait(cat("FFE6", i), 1, 100)
        if vb_eq(r[vb_int(21)], 1):
            log(cat("\r\n", "FFE6...FAIL!"))
        r[vb_int(22)] = wait(cat("FFE8", i), 1, 100)
        if vb_eq(r[vb_int(22)], 1):
            log(cat("\r\n", "FFE8...FAIL!"))
        r[vb_int(23)] = wait(cat("FFE9", i), 1, 100)
        if vb_eq(r[vb_int(23)], 1):
            log(cat("\r\n", "FFE9...FAIL!"))
        r[vb_int(24)] = wait(cat("FFEA", i), 1, 100)
        if vb_eq(r[vb_int(24)], 1):
            log(cat("\r\n", "FFEA...FAIL!"))
        r[vb_int(25)] = wait(cat("FFEE13", i), 1, 100)
        if vb_eq(r[vb_int(25)], 1):
            log(cat("\r\n", "FFEE13...FAIL!"))
        r[vb_int(26)] = wait(cat("FFEE14", i), 1, 100)
        if vb_eq(r[vb_int(26)], 1):
            log(cat("\r\n", "FFEE14...FAIL!"))
        r[vb_int(27)] = wait(cat("FFEE1F", i), 1, 100)
        if vb_eq(r[vb_int(27)], 1):
            log(cat("\r\n", "FFEE1F...FAIL!"))
        r[vb_int(28)] = wait(cat("FFEE12", i), 1, 100)
        if vb_eq(r[vb_int(28)], 1):
            log(cat("\r\n", "FFEE12...FAIL!"))
        countfail()

def newtagcheck():
    if vb_ne(result, 0):
        r[vb_int(1)] = wait(cat("DFEE67", i), 1, 100)
        if vb_eq(r[vb_int(1)], 1):
            log(cat("\r\n", "DFEE67...FAIL!"))
        r[vb_int(2)] = wait(cat("DFEE34", i), 1, 100)
        if vb_eq(r[vb_int(2)], 1):
            log(cat("\r\n", "DFEE34...FAIL!"))
        if vb_eq(neonew, 1):
            r[vb_int(3)] = wait(cat("FFF2", i), 1, 100)
            if vb_eq(r[vb_int(3)], 1):
                log(cat("\r\n", "FFF2...FAIL!"))
        elif vb_eq(neoold, 1):
            r[vb_int(3)] = wait(cat("9F1E", i), 1, 100)
            if vb_eq(r[vb_int(3)], 1):
                log(cat("\r\n", "9F1E...FAIL!"))
        r[vb_int(4)] = wait(cat("DFEE44", i), 1, 100)
        if vb_eq(r[vb_int(4)], 1):
            log(cat("\r\n", "DFEE44...FAIL!"))
        r[vb_int(5)] = wait(cat("DFEE35", i), 1, 100)
        if vb_eq(r[vb_int(5)], 1):
            log(cat("\r\n", "DFEE35...FAIL!"))
        r[vb_int(6)] = wait(cat("DF8126", i), 1, 100)
        if vb_eq(r[vb_int(6)], 1):
            log(cat("\r\n", "DF8126...FAIL!"))
        r[vb_int(7)] = wait(cat("DFEE7E", i), 1, 100)
        if vb_eq(r[vb_int(7)], 1):
            log(cat("\r\n", "DFEE7E...FAIL!"))
        r[vb_int(8)] = wait(cat("DFEE37", i), 1, 100)
        if vb_eq(r[vb_int(8)], 1):
            log(cat("\r\n", "DFEE37...FAIL!"))
        r[vb_int(9)] = wait(cat("DFEE1C", i), 1, 100)
        if vb_eq(r[vb_int(9)], 1):
            log(cat("\r\n", "DFEE1C...FAIL!"))
        r[vb_int(10)] = wait(cat("DFEF29", i), 1, 100)
        if vb_eq(r[vb_int(10)], 1):
            log(cat("\r\n", "DFEF29...FAIL!"))
        r[vb_int(11)] = wait(cat("DFEE38", i), 1, 100)
        if vb_eq(r[vb_int(11)], 1):
            log(cat("\r\n", "DFEE38...FAIL!"))
        r[vb_int(12)] = wait(cat("DF8122", i), 1, 100)
        if vb_eq(r[vb_int(12)], 1):
            log(cat("\r\n", "DF8122...FAIL!"))
        r[vb_int(13)] = wait(cat("DF8120", i), 1, 100)
        if vb_eq(r[vb_int(13)], 1):
            log(cat("\r\n", "DF8120...FAIL!"))
        r[vb_int(14)] = wait(cat("DF8121", i), 1, 100)
        if vb_eq(r[vb_int(14)], 1):
            log(cat("\r\n", "DF8121...FAIL!"))
        r[vb_int(15)] = wait(cat("DFEE4A", i), 1, 100)
        if vb_eq(r[vb_int(15)], 1):
            log(cat("\r\n", "DFEE4A...FAIL!"))
        r[vb_int(16)] = wait(cat("DFEE4B", i), 1, 100)
        if vb_eq(r[vb_int(16)], 1):
            log(cat("\r\n", "DFEE4B...FAIL!"))
        r[vb_int(17)] = wait(cat("DFEE4C", i), 1, 100)
        if vb_eq(r[vb_int(17)], 1):
            log(cat("\r\n", "DFEE4C...FAIL!"))
        r[vb_int(18)] = wait(cat("DFEE4D", i), 1, 100)
        if vb_eq(r[vb_int(18)], 1):
            log(cat("\r\n", "DFEE4D...FAIL!"))
        r[vb_int(19)] = wait(cat("DFEE2D", i), 1, 100)
        if vb_eq(r[vb_int(19)], 1):
            log(cat("\r\n", "DFEE2D...FAIL!"))
        r[vb_int(20)] = wait(cat("DFEE2E", i), 1, 100)
        if vb_eq(r[vb_int(20)], 1):
            log(cat("\r\n", "DFEE2E...FAIL!"))
        r[vb_int(21)] = wait(cat("DFEE2F", i), 1, 100)
        if vb_eq(r[vb_int(21)], 1):
            log(cat("\r\n", "DFEE2F...FAIL!"))
        r[vb_int(22)] = wait(cat("DFEE53", i), 1, 100)
        if vb_eq(r[vb_int(22)], 1):
            log(cat("\r\n", "DFEE53...FAIL!"))
        r[vb_int(23)] = wait(cat("DFEE54", i), 1, 100)
        if vb_eq(r[vb_int(23)], 1):
            log(cat("\r\n", "DFEE54...FAIL!"))
        r[vb_int(24)] = wait(cat("DFEE59", i), 1, 100)
        if vb_eq(r[vb_int(24)], 1):
            log(cat("\r\n", "DFEE59...FAIL!"))
        r[vb_int(25)] = wait(cat("DFEF17", i), 1, 100)
        if vb_eq(r[vb_int(25)], 1):
            log(cat("\r\n", "DFEF17...FAIL!"))
        r[vb_int(26)] = wait(cat("DFEF18", i), 1, 100)
        if vb_eq(r[vb_int(26)], 1):
            log(cat("\r\n", "DFEF18...FAIL!"))
        r[vb_int(27)] = wait(cat("DFEE02", i), 1, 100)
        if vb_eq(r[vb_int(27)], 1):
            log(cat("\r\n", "DFEE02...FAIL!"))
        r[vb_int(28)] = wait(cat("DFEE12", i), 1, 100)
        if vb_eq(r[vb_int(28)], 1):
            log(cat("\r\n", "DFEE12...FAIL!"))
        countfail()

def maintest():
    global SN, countf, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- Set new 3-byte tags   ", readerType))
        if vb_ne(readerType, "NEO2"):
            send("DFED11 = 00 = new 3-byte tags", tmo=5000)
        if vb_eq(readerType, "NEO2"):
            send("DFEF3D = 00 = new 3-byte tags (NEO2)", tmo=5000)
        result = wait("04 00", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 03-02")
        send("03-02")
        pause(1000)
        log(cat("\r\n", "Waiting..."))
        oldtagcheck()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Groups 1 (03-06) ")
        send("Get Groups 1 (03-06) ")
        pause(1000)
        log(cat("\r\n", "Waiting..."))
        oldtagcheck()
    if truthy(vb_and(vb_eq(readercheck, 7), vb_eq(enc, 0))):
        if vb_ne(result, 0):
            msgbox("Click OK --> Tap any CL card", 0)
            reset()
            log("\r\n")
            log("--- 02-01 == CL test")
            send("02-01", tmo=200)
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            SN = wait("FFF2 null data", 1, 200)
            if vb_eq(SN, 0):
                SN = wait("9F1E null data", 1, 200)
            if vb_eq(SN, 1):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "SN = NULL...FAIL!"))
            oldtagcheck()
        if vb_eq(msrcheck, 6):
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe any MSR card", 0)
                reset()
                log("\r\n")
                log("--- 02-01 == MSR test")
                send("02-01")
                pause(2000)
                log(cat("\r\n", "Waiting..."))
                oldtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap any CL card", 0)
        reset()
        log("\r\n")
        log("--- 02-40 == CL test")
        send("02-40", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        oldtagcheck()
    if vb_eq(msrcheck, 6):
        if vb_ne(result, 0):
            msgbox("Click OK --> Swipe any MSR card", 0)
            reset()
            log("\r\n")
            log("--- 02-40 == MSR test")
            send("02-40")
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            oldtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap CL card (EMV Test Card V2 T=0)", 0)
        reset()
        log("\r\n")
        log("--- 02-40 == CL test (reject)")
        send("02-40")
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        send("05-01")
        pause(1000)
        oldtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Insert CT card (EMV Test Card V2 T=0)", 0)
        reset()
        log("\r\n")
        log("--- 60-10 == CT test")
        send("60-10", tmo=200)
        pause(3000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        oldtagcheck()
        reset()
        log("\r\n")
        log("--- 60-11")
        send("60-11", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        oldtagcheck()
        reset()
        log("\r\n")
        log("--- 60-12")
        send("60-12", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        oldtagcheck()
        msgbox("Remove card --> Click OK", 0)
    if vb_eq(msrcheck, 6):
        if vb_ne(result, 0):
            msgbox("Click OK --> Swipe MSR card (service code is NOT 2xx or 6xx)", 0)
            reset()
            log("\r\n")
            log("--- 60-10 == MSR test")
            send("60-10")
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            oldtagcheck()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set old 2-byte tags")
        if vb_ne(readerType, "NEO2"):
            send("DFED11 = 01 = old 2-byte tags", tmo=5000)
        if vb_eq(readerType, "NEO2"):
            send("DFEF3D = 01 = old 2-byte tags (NEO2)", tmo=5000)
        result = wait("04 00", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 03-02")
        send("03-02")
        pause(1000)
        log(cat("\r\n", "Waiting..."))
        newtagcheck()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Groups 1 (03-06) ")
        send("Get Groups 1 (03-06) ")
        pause(1000)
        log(cat("\r\n", "Waiting..."))
        newtagcheck()
    if truthy(vb_and(vb_eq(readercheck, 7), vb_eq(enc, 0))):
        if vb_ne(result, 0):
            msgbox("Click OK --> Tap any CL card", 0)
            reset()
            log("\r\n")
            log("--- 02-01 == CL test")
            send("02-01", tmo=200)
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            SN = wait("FFF2 null data", 1, 200)
            if vb_eq(SN, 0):
                SN = wait("9F1E null data", 1, 200)
            if vb_eq(SN, 1):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "SN = NULL...FAIL!"))
            newtagcheck()
        if vb_eq(msrcheck, 6):
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe any MSR card", 0)
                reset()
                log("\r\n")
                log("--- 02-01 == MSR test")
                send("02-01")
                pause(2000)
                log(cat("\r\n", "Waiting..."))
                newtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap any CL card", 0)
        reset()
        log("\r\n")
        log("--- 02-40 == CL test")
        send("02-40", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        newtagcheck()
    if vb_eq(msrcheck, 6):
        if vb_ne(result, 0):
            msgbox("Click OK --> Swipe any MSR card", 0)
            reset()
            log("\r\n")
            log("--- 02-40 == MSR test")
            send("02-40")
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            newtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap CL card (EMV Test Card V2 T=0)", 0)
        reset()
        log("\r\n")
        log("--- 02-40 == CL test (reject)")
        send("02-40")
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        send("05-01")
        pause(1000)
        newtagcheck()
    if vb_ne(result, 0):
        msgbox("Click OK --> Insert CT card (EMV Test Card V2 T=0)", 0)
        reset()
        log("\r\n")
        log("--- 60-10 == CT test")
        send("60-10", tmo=200)
        pause(3000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        newtagcheck()
        reset()
        log("\r\n")
        log("--- 60-11")
        send("60-11", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        newtagcheck()
        reset()
        log("\r\n")
        log("--- 60-12")
        send("60-12", tmo=200)
        pause(2000)
        log(cat("\r\n", "Waiting..."))
        SN = wait("FFF2 null data", 1, 200)
        if vb_eq(SN, 0):
            SN = wait("9F1E null data", 1, 200)
        if vb_eq(SN, 1):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "SN = NULL...FAIL!"))
        newtagcheck()
        msgbox("Remove card --> Click OK", 0)
    if vb_eq(msrcheck, 6):
        if vb_ne(result, 0):
            msgbox("Click OK --> Swipe MSR card (service code is not 2xx or 6xx)", 0)
            reset()
            log("\r\n")
            log("--- 60-10 == MSR test")
            send("60-10")
            pause(2000)
            log(cat("\r\n", "Waiting..."))
            newtagcheck()

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP100")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = msgbox("Does the reader support MSR function?", 4)
    send("poll on demand")
    pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 29-00")
        send("29-00", tmo=1500)
        pause(200)
        neoold = wait("1.01", 1, 1500)
        if vb_eq(neoold, 0):
            neonew = wait("1.10", 1, 1500)
    if vb_ne(readerType, "NEO2"):
        precondition()
        if vb_ne(result, 0):
            loadkey_D()
    else:
        keycheck = msgbox("Reader had data key?", 4)
        if vb_eq(keycheck, 6):
            result = 1
        if vb_eq(keycheck, 7):
            result = 0
            log("This is NEOII project, please load data key first...")
    if vb_ne(result, 0):
        readercheck = msgbox("This is SRED reader?", 4)
        reset()
        log("\r\n")
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", tmo=2000)
        if vb_eq(readercheck, 6):
            result = wait("C7-37 resp 03", 1, 2000)
        if vb_eq(readercheck, 7):
            result = wait("C7-37 resp 00", 1, 2000)
        pause(500)
        if truthy(vb_and(vb_eq(result, 0), vb_eq(readercheck, 6))):
            log(cat("\r\n", "cmd C7-37 should get value 03..."))
        if truthy(vb_and(vb_eq(result, 0), vb_eq(readercheck, 7))):
            log(cat("\r\n", "Please disable data encryption first...(C7-37 = 00)"))
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
    maintest()
    if vb_eq(readercheck, 7):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- C7-36 -- 03")
            send("C7-36 -- 03", tmo=5000)
            result = wait("C7 00", 1, 5000)
            enc = 1
            maintest()
    if truthy(vb_or(vb_ne(countf, 0), vb_eq(result, 0))):
        result = 0
        log("\r\n")
        log("==============")
        log(cat("FAIL items: ", countf))
        log("==============")
    else:
        result = 1
    pause(500)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
