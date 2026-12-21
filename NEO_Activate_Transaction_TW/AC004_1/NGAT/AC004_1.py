import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in AC004_1.txt, command body, original frame)
SEQ = {
    "Burst OFF": ("Burst OFF", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst OFF (NEO2)": ("Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Activate Transaction": ("Activate Transaction", "02 01 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 22 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00 28 E3"),
    "Activate Transaction (02-40)": ("Activate Transaction (02-40)", "02 40 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 22 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 08 02 11 9F 21 03 13 13 58 9F 1A 02 08 40 9C 01 00 5D E2"),
    "cfg mstripe (FFFC=1) grp1": ("cfg mstripe (FFFC=1) grp1", "04 03 FF E4 01 01 FF FC 01 01 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 56 FF E4 01 01 FF FC 01 01 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00 E2 CE"),
    "cfg mstripe (FFFC=1) grp1 (NEO2)": ("cfg mstripe (FFFC=1) grp1 (NEO2)", "04 03 DF EE 2D 01 80 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02", "56 69 56 4F 74 65 63 68 32 00 04 03 00 6D DF EE 2D 01 80 DF 81 1B 01 40 DF 81 1E 01 10 DF 81 2C 01 00 9F 7E 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 9F 1A 02 00 56 9F 1C 00 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF DF EE 37 01 03 DF EE 38 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02 00 00"),
    "cfg mc aid grp1 (payment)": ("cfg mc aid grp1 (payment)", "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40", "56 69 56 4F 74 65 63 68 32 00 04 02 00 24 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 03 02 00 01 FF EA 01 02 FF E3 01 40 03 70"),
    "cfg mc aid grp1 (payment) (NEO2)": ("cfg mc aid grp1 (payment) (NEO2)", "04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40", "56 69 56 4F 74 65 63 68 32 00 04 02 00 2A DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 03 02 00 80 DF EE 59 01 02 DF EE 4D 01 40 00 00"),
    "set param default": ("set param default", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "C7-36 -- 03": ("C7-36 -- 03", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "81-02": ("81-02", "81 02", "56 69 56 4F 74 65 63 68 32 00 81 02 00 00 A1 0B"),
    "81-0C": ("81-0C", "81 0C", "56 69 56 4F 74 65 63 68 32 00 81 0C 00 00 0A BA"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "81-02 data key": "FF FF ?? FF FF 00 FF FF FF FF FF FF",
    "81-0C data key": "02 00 00",
    "C7-36 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "burst mode resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "M001 resp GR2xx": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 4F 07 A0 00 00 00 04 10 10 82 02 00 00 95 05 00 00 00 00 00 9A 03 08 02 11 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 01 55 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 21 03 13 13 58 9F 33 03 00 00 00 9F 34 03 00 00 00 9F 35 01 00 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 41 04 ?? ?? ?? ?? DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 30 30 30 31 30 30 30 30 30 31 30 30 31 31 31 31 31 31 31 31 31 31 31 32 DF 81 2B 07 00 01 00 00 01 00 2F DF 81 15 06 00 00 00 00 00 FF FF 81 05 70 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3E 42 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? 31 30 ?? ?? ?? ?? ?? ?? ?? 31 31 31 31 31 31 31 31 31 31 31 32 9F 6B 13 52 56 83 20 30 00 00 00 D1 21 25 02 ?? ?? ?? ?? ?? ?? 2F FF EE 01 2F DF 30 01 00 DF 31 18 30 30 30 31 30 30 30 30 30 31 30 30 31 31 31 31 31 31 31 31 31 31 31 32 DF 32 0D 30 30 30 31 30 30 30 30 30 31 30 30 32 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 3D 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "02-01 rx": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D1",
    "02 23 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? F1",
    "Tag 56/ 9F6B": "56 3E 42 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 6B 13 52 56 83 20 30 00 00 00 D1 21 25 02 ?? ?? ?? ?? ?? ?? 2F",
    "Tag 56/ 9F6B MC No.21": "56 3C 42 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 5E 45 54 45 43 2F 50 41 59 50 41 53 53 5E 31 34 31 32 32 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 6B 13 54 13 33 00 89 60 00 10 D1 41 22 01 ?? ?? ?? ?? ?? ?? 3F",
    "Tag DF30": "FF EE 01 ?? DF 30 01 00",
    "Tag DF30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "ffee04": "FF EE 04",
    "9f39": "9F 39 01 91",
    "dfee26": "DF EE 26 01 D1",
    "dfee26 (NEO2)": "DF EE 26 02 F1 00",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 35 32 35 36 38 33 32 30 33 30 30 30 30 30 30 30 3D 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "dfef4d MC No.21": "DF EF 4D 27 3B 35 34 31 33 33 33 30 30 38 39 36 30 30 30 31 30 3D 31 34 31 32 32 30 31",
    "9f02": "9F 02 06",
    "9A": "9A 03 08 02 11",
    "9F21": "9F 21 03 13 13 58",
}
RX_ORDER = ["81-02 data key", "81-0C data key", "C7-36 resp", "burst mode resp", "Poll Response", "Parameter Change Response", "M001 resp GR2xx", "02-01 rx", "02 23", "02 23 (NEO2)", "Tag 56/ 9F6B", "Tag 56/ 9F6B MC No.21", "Tag DF30", "Tag DF30 (NEO2)", "ffee04", "9f39", "dfee26", "dfee26 (NEO2)", "dfef4c", "dfef4d", "dfef4d MC No.21", "9f02", "9A", "9F21"]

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
#  Converted from AC004_1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "AC004_1"
checkc = EMPTY
lcdcheck = EMPTY
prompt2 = EMPTY
r1 = EMPTY
r10 = EMPTY
r11 = EMPTY
r2 = EMPTY
r3 = EMPTY
r4 = EMPTY
r5 = EMPTY
r6 = EMPTY
r7 = EMPTY
r8 = EMPTY
r9 = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC004_1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    lcdcheck = msgbox("Does reader has LCD?", 4)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Check if the reader has data key (This case should remove data key)")
        if vb_ne(readerType, "NEO2"):
            send("81-02", tmo=2000)
            # "81-02 data key" = the response of a reader WITHOUT a data key (FF FF ...)
            result = wait("81-02 data key", 1, 2000)
            if vb_eq(result, 0):
                DL.SetWindowText("Red", "81-02: the reader has a data key (or no valid response). "
                                 "This test needs a reader WITHOUT a data key: remove the data key and run again.")
        elif vb_eq(readerType, "NEO2"):
            send("81-0C", tmo=1000)
            # "81-0C data key" (02 00 00 in the response) = the reader HAS a data key
            result = wait("81-0C data key", 1, 1000)
            ReverseResult(result)
            if vb_eq(result, 0):
                DL.SetWindowText("Red", "81-0C: the reader has a data key (02 00 00 found in the response). "
                                 "This test needs a reader WITHOUT a data key: remove the data key and run again.")
            else:
                log("81-0C: no data key in the reader -> OK")
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- C7-36 -- 03")
        send("C7-36 -- 03", tmo=2000)
        result = wait("C7-36 resp", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("--- Burst mode OFF")
        if vb_ne(readerType, "NEO2"):
            send("Burst OFF", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("Burst OFF (NEO2)", tmo=2000)
        result = wait("burst mode resp", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- cfg mstripe (FFFC=1) grp1")
        if vb_ne(readerType, "NEO2"):
            send(" cfg mstripe (FFFC=1) grp1", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" cfg mstripe (FFFC=1) grp1 (NEO2)", tmo=10000)
        result = wait("Parameter Change Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- cfg mc aid grp1 (payment)")
        if vb_ne(readerType, "NEO2"):
            send(" cfg mc aid grp1 (payment)", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("cfg mc aid grp1 (payment) (NEO2)", tmo=10000)
        result = wait("Parameter Change Response", 1, 10000)
    if vb_ne(result, 0):
        msgbox("Click OK --> Tap MasterCard (MagStripe)", 0)
        reset()
        log("\r\n")
        log("--- Activate Transaction (02-01)")
        send("Activate Transaction", tmo=10000)
        result = wait("02-01 rx", 1, 10000)
        if vb_ne(result, 0):
            result = wait("dfee26 (NEO2)", 1, 500)
    if vb_ne(result, 0):
        prompt2 = "Click OK --> Tap MasterCard (MagStripe)"
        result = msgbox(prompt2, 0, "Advanced PassThrough")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Activate Transaction (02-40)")
        send(" Activate Transaction (02-40)", tmo=5000)
        pause(500)
        if vb_ne(readerType, "NEO2"):
            r1 = wait("02 23", 1, 5000)
        if vb_eq(readerType, "NEO2"):
            r1 = wait("02 23 (NEO2)", 1, 5000)
        r2 = wait("ffee04", 1, 500)
        r3 = wait("9f39", 1, 500)
        if vb_ne(readerType, "NEO2"):
            r4 = wait("dfee26", 1, 500)
        if vb_eq(readerType, "NEO2"):
            r4 = wait("dfee26 (NEO2)", 1, 500)
        if vb_ne(readerType, "NEO2"):
            r5 = wait("dfef4c", 1, 500)
            r6 = wait("dfef4d", 1, 500)
            if vb_eq(r6, 0):
                r6 = wait("dfef4d MC No.21", 1, 500)
        else:
            r5 = 1
            r6 = 1
        r7 = wait("Tag 56/ 9F6B", 1, 1500)
        if vb_eq(r7, 0):
            r7 = wait("Tag 56/ 9F6B MC No.21", 1, 1000)
        if vb_ne(readerType, "NEO2"):
            r8 = wait("Tag DF30", 1, 500)
        if vb_eq(readerType, "NEO2"):
            r8 = wait("Tag DF30 (NEO2)", 1, 500)
        r9 = wait("9f02", 1, 500)
        r10 = wait("9A", 1, 500)
        r11 = wait("9F21", 1, 500)
        if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(r1, 0), vb_eq(r2, 1)), vb_eq(r3, 0)), vb_eq(r4, 0)), vb_eq(r5, 0)), vb_eq(r6, 0)), vb_eq(r7, 0)), vb_eq(r8, 0)), vb_eq(r9, 0)), vb_eq(r10, 0)), vb_eq(r11, 0))):
            result = 0
        if vb_eq(r1, 0):
            log(cat("\r\n", "RX Status code or attribution byte => Incorrect!"))
        if vb_eq(r2, 1):
            log(cat("\r\n", "Tag FFEE04 => Should NOT be returned!"))
        if vb_eq(r3, 0):
            log(cat("\r\n", "Tag 9F39 => Incorrect!"))
        if vb_eq(r4, 0):
            log(cat("\r\n", "Tag DFEE26 => Incorrect!"))
        if vb_eq(r5, 0):
            log(cat("\r\n", "Tag DFEF4C => Incorrect!"))
        if vb_eq(r6, 0):
            log(cat("\r\n", "Tag DFEF4D => Incorrect!"))
        if vb_eq(r7, 0):
            log(cat("\r\n", "Tag 56/ 9F6B => Incorrect!"))
        if vb_eq(r8, 0):
            log(cat("\r\n", "Tag DF30 => Incorrect!"))
        if vb_eq(r9, 0):
            log(cat("\r\n", "Tag 9F02 => Incorrect!"))
        if vb_eq(r10, 0):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(r11, 0):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        if vb_eq(lcdcheck, 6):
            checkc = msgbox("Do you see $1.55 on LCD?", 4)
            if vb_eq(checkc, 7):
                result = 0
                log(cat("\r\n", "LCD msg => Incorrect!"))
    pause(500)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
