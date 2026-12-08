import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in Mag020.txt, command body, original frame)
SEQ = {
    "burst mode off": ("burst mode off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "burst mode off (NEO2)": ("burst mode off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "02-01": ("02-01", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 30 12"),
    "02-40": ("02-40", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 5E 34"),
    "03-00": ("03-00", "03 00", "56 69 56 4F 74 65 63 68 32 00 03 00 00 00 3B FF"),
    "03-40": ("03-40", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "04-00 to set DF7D = 00": ("04-00 to set DF7D = 00", "04 00 DF 7D 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7D 01 00 6C E5"),
    "04-00 to set DF7D = 00 (NEO2)": ("04-00 to set DF7D = 00 (NEO2)", "04 00 DF EE 7D 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7D 01 00 30 47"),
    "04-00 to set DF7D = 01": ("04-00 to set DF7D = 01", "04 00 DF 7D 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7D 01 01 4D F5"),
    "04-00 to set DF7D = 01 (NEO2)": ("04-00 to set DF7D = 01 (NEO2)", "04 00 DF EE 7D 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7D 01 02 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "T1~2 w/ sentinels & LRC -- ViVOpay": "4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38",
    "T1~2 w/o sentinels & LRC -- ViVOpay": "4A 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 24 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30",
    "T1~2 w/ sentinels & LRC -- IDTECH": "25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38",
    "T1~2 w/o sentinels & LRC -- IDTECH": "42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30",
    "T1~3 w/ sentinels & LRC -- ViVOpay": "4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 69 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "T1~3 w/o sentinels & LRC -- ViVOpay": "4A 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 24 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 66 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30",
    "T1~3 w/ sentinels & LRC -- IDTECH": "25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35",
    "T1~3 w/o sentinels & LRC -- IDTECH": "42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30",
    "DF7D = 00, track data length 3T": "02 ?? ?? 80 ?? 4A 24 66",
    "DF7D = 00, track data length 2T only": "02 ?? ?? 80 ?? 4A 24 00",
    "DF7D = 01, track data length 3T": "02 ?? ?? 80 ?? 4D 27 69",
    "DF7D = 01, track data length 2T only": "02 ?? ?? 80 ?? 4D 27 00",
}
RX_ORDER = ["04 00", "01 00", "T1~2 w/ sentinels & LRC -- ViVOpay", "T1~2 w/o sentinels & LRC -- ViVOpay", "T1~2 w/ sentinels & LRC -- IDTECH", "T1~2 w/o sentinels & LRC -- IDTECH", "T1~3 w/ sentinels & LRC -- ViVOpay", "T1~3 w/o sentinels & LRC -- ViVOpay", "T1~3 w/ sentinels & LRC -- IDTECH", "T1~3 w/o sentinels & LRC -- IDTECH", "DF7D = 00, track data length 3T", "DF7D = 00, track data length 2T only", "DF7D = 01, track data length 3T", "DF7D = 01, track data length 2T only"]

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
#  Converted from Mag020.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "Mag020"
autopollcheck = EMPTY
cmd = EMPTY
f = EMPTY
pollmode = EMPTY
r = []
r1 = EMPTY
r2 = EMPTY
readercheck = EMPTY
s = EMPTY
r = vb_dim(15)

def pollondemand():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll On Demand")
        send("Poll On Demand", tmo=2000)
        result = wait("01 00", 1, 2000)
        pause(500)

def autopoll():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Auto Poll")
        send("Auto Poll", tmo=2000)
        result = wait("01 00", 1, 2000)
        pause(500)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag020")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    autopollcheck = msgbox("Does reader support Auto-Poll mode?", 4)
    if vb_eq(autopollcheck, 6):
        pollmode = 4
    if vb_eq(autopollcheck, 7):
        pollmode = 2
    if vb_ne(readerType, "USAT"):
        readercheck = inputbox(cat("How many tracks does the reader support?", "\r\n", "\r\n", "1 -- 1 + 2", "\r\n", "2 -- 1 + 2 + 3"), 0, "2")
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log(cat("--- Burst mode Off *** ", readerType))
            if vb_ne(readerType, "NEO2"):
                send("burst mode off", tmo=2000)
            if vb_eq(readerType, "NEO2"):
                send("burst mode off (NEO2)", tmo=2000)
            result = wait("04 00", 1, 2000)
            pause(500)
        if vb_ne(result, 0):
            f = 0
            _t1_end = vb_num(1)
            _t1_step = vb_num(1)
            while (vb_num(f) <= _t1_end) if _t1_step >= 0 else (vb_num(f) >= _t1_end):
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log(cat("--- 04-00 to set DF7D = 0", f, "----------------------------------------------------------"))
                    if vb_ne(readerType, "NEO2"):
                        send(cat("04-00 to set DF7D = 0", f), tmo=2000)
                    if vb_eq(readerType, "NEO2"):
                        send(cat("04-00 to set DF7D = 0", f, " (NEO2)"), tmo=2000)
                    result = wait("04 00", 1, 2000)
                    pause(500)
                if vb_ne(result, 0):
                    s = 1
                    _t2_end = vb_num(pollmode)
                    _t2_step = vb_num(1)
                    while (vb_num(s) <= _t2_end) if _t2_step >= 0 else (vb_num(s) >= _t2_end):
                        if vb_eq(s, 1):
                            pollondemand()
                            cmd = "02-01"
                        if vb_eq(s, 2):
                            cmd = "02-40"
                        if vb_eq(s, 3):
                            autopoll()
                            cmd = "03-00"
                        if vb_eq(s, 4):
                            cmd = "03-40"
                        if vb_ne(result, 0):
                            if vb_le(s, 2):
                                msgbox("Click OK --> Swipe ISO4909 (3T) card", 0)
                                reset()
                                log("\r\n")
                                log(cat("--- ", cmd))
                                send(cmd, tmo=2000)
                                pause(3000)
                                if vb_eq(f, 0):
                                    if vb_ne(result, 0):
                                        if vb_eq(readercheck, 1):
                                            if vb_eq(s, 1):
                                                r1 = wait("T1~2 w/o sentinels & LRC -- ViVopay", 1, 2000)
                                                r2 = wait("T1~2 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 2):
                                                result = wait("DF7D = 00, track data length 2T only", 1, 2000)
                                                if vb_ne(result, 0):
                                                    r1 = wait("T1~2 w/o sentinels & LRC -- IDTECH", 1, 2000)
                                                    r2 = wait("T1~2 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if vb_eq(readercheck, 2):
                                            if vb_eq(s, 1):
                                                r1 = wait("T1~3 w/o sentinels & LRC -- ViVopay", 1, 2000)
                                                r2 = wait("T1~3 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 2):
                                                result = wait("DF7D = 00, track data length 3T", 1, 2000)
                                                if vb_ne(result, 0):
                                                    r1 = wait("T1~3 w/o sentinels & LRC -- IDTECH", 1, 2000)
                                                    r2 = wait("T1~3 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if truthy(vb_or(vb_eq(r1, 0), vb_eq(r2, 1))):
                                            result = 0
                                elif vb_eq(f, 1):
                                    if vb_ne(result, 0):
                                        if vb_eq(readercheck, 1):
                                            if vb_eq(s, 1):
                                                r2 = wait("T1~2 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 2):
                                                result = wait("DF7D = 01, track data length 2T only", 1, 2000)
                                                if vb_ne(result, 0):
                                                    r2 = wait("T1~2 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if vb_eq(readercheck, 2):
                                            if vb_eq(s, 1):
                                                r2 = wait("T1~3 w/ sentinels & LRC -- ViVopay", 1, 5000)
                                            if vb_eq(s, 2):
                                                result = wait("DF7D = 01, track data length 3T", 1, 3500)
                                                if vb_ne(result, 0):
                                                    r2 = wait("T1~3 w/ sentinels & LRC -- IDTECH", 1, 4000)
                                        if vb_eq(r2, 0):
                                            result = 0
                                pause(500)
                            elif vb_ge(s, 3):
                                msgbox("Swipe ISO4909 (3T) card --> Click OK", 0)
                                reset()
                                log("\r\n")
                                log(cat("--- ", cmd))
                                send(cmd, tmo=2000)
                                pause(1000)
                                if vb_eq(f, 0):
                                    if vb_ne(result, 0):
                                        if vb_eq(readercheck, 1):
                                            if vb_eq(s, 3):
                                                r1 = wait("T1~2 w/o sentinels & LRC -- ViVopay", 1, 2000)
                                                r2 = wait("T1~2 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 4):
                                                result = wait("DF7D = 00, track data length 2T only", 1, 2000)
                                                if vb_ne(result, 0):
                                                    r1 = wait("T1~2 w/o sentinels & LRC -- IDTECH", 1, 2000)
                                                    r2 = wait("T1~2 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if vb_eq(readercheck, 2):
                                            if vb_eq(s, 3):
                                                r1 = wait("T1~3 w/o sentinels & LRC -- ViVopay", 1, 2000)
                                                r2 = wait("T1~3 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 4):
                                                result = wait("DF7D = 00, track data length 3T", 1, 2000)
                                                if vb_ne(result, 0):
                                                    r1 = wait("T1~3 w/o sentinels & LRC -- IDTECH", 1, 2000)
                                                    r2 = wait("T1~3 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if truthy(vb_or(vb_eq(r1, 0), vb_eq(r2, 1))):
                                            result = 0
                                elif vb_eq(f, 1):
                                    if vb_ne(result, 0):
                                        if vb_eq(readercheck, 1):
                                            if vb_eq(s, 3):
                                                r2 = wait("T1~2 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 4):
                                                result = wait("DF7D = 01, track data length 2T only", 1, 1000)
                                                if vb_ne(result, 0):
                                                    r2 = wait("T1~2 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if vb_eq(readercheck, 2):
                                            if vb_eq(s, 3):
                                                r2 = wait("T1~3 w/ sentinels & LRC -- ViVopay", 1, 2000)
                                            if vb_eq(s, 4):
                                                result = wait("DF7D = 01, track data length 3T", 1, 1000)
                                                if vb_ne(result, 0):
                                                    r2 = wait("T1~3 w/ sentinels & LRC -- IDTECH", 1, 2000)
                                        if vb_eq(r2, 0):
                                            result = 0
                                pause(500)
                        s = vb_num(s) + _t2_step
                f = vb_num(f) + _t1_step
    else:
        log("\r\n")
        log("The reader is VP6300_USAT, Not support.")
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
