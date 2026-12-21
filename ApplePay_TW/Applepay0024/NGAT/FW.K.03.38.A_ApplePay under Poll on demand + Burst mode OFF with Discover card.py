import sys
import time
RetOfStep = True
Result= True

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in Applepay0024.txt, command body, original frame)
SEQ = {
    "Poll on demand": ("Poll on demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst Off": ("Burst Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Off (NEO2)": ("Burst Off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "ACT (02-01)": ("ACT (02-01)", "02 01 1E 9F 02 06 00 00 00 00 02 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0A 1E 9F 02 06 00 00 00 00 02 00 19 30"),
    "ACT (02-40)": ("ACT (02-40)", "02 40 0A 9F 02 06 00 00 00 00 02 00 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0F 0A 9F 02 06 00 00 00 00 02 00 DF EF 37 01 02 00 00"),
    "03-05-----Get all AIDs": ("03-05-----Get all AIDs", "03 05", "56 69 56 4F 74 65 63 68 32 00 03 05 00 00 CB 14"),
    "Group 3 - set TTQ": ("Group 3 - set TTQ", "04 03 FF E4 01 03 5F 2A 02 08 40 9F 09 02 01 00 9F 1A 02 08 40 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 40 05 A2 00 00 30 00 9C 01 00 9F 35 01 25 9F 1B 04 00 00 3A 98 9F 33 03 E0 E8 08 9F 66 04 A0 00 40 00 FF F1 06 00 00 00 03 00 00 FF F4 03 01 07 01 FF F5 06 00 00 00 00 20 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 DF 74 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 7C FF E4 01 03 5F 2A 02 08 40 9F 09 02 01 00 9F 1A 02 08 40 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 40 05 A2 00 00 30 00 9C 01 00 9F 35 01 25 9F 1B 04 00 00 3A 98 9F 33 03 E0 E8 08 9F 66 04 A0 00 40 00 FF F1 06 00 00 00 03 00 00 FF F4 03 01 07 01 FF F5 06 00 00 00 00 20 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 DF 74 01 00 8F DB"),
    "Group 0 - set TTQ": ("Group 0 - set TTQ", "04 00 9F 66 04 A0 00 40 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 A0 00 40 00 D4 0D"),
    "04-09": ("04-09", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Set group B0 (9F66 = 80 00 40 00)": ("Set group B0 (9F66 = 80 00 40 00)", "04 03 DF EE 2D 01 B0 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 09 02 01 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 33 03 00 08 08 9F 35 01 25 9F 66 04 80 00 40 00 DF EE 74 01 03 DF EE 34 06 00 00 00 03 00 00 DF EE 35 03 03 07 01 DF 81 26 06 00 00 00 00 20 00 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 01 10 00 00 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 03 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 94 DF EE 2D 01 B0 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 09 02 01 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 33 03 00 08 08 9F 35 01 25 9F 66 04 80 00 40 00 DF EE 74 01 03 DF EE 34 06 00 00 00 03 00 00 DF EE 35 03 03 07 01 DF 81 26 06 00 00 00 00 20 00 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 01 10 00 00 00 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 03 00 00 00 00"),
}
# SendIOCommand timeout per TID (same as TIMEOUT: in the .txt), used if SendCommand throws
TID_TIMEOUT = {
    "Poll on demand": 3000,
    "Burst Off": 3000,
    "Burst Off (NEO2)": 3000,
    "ACT (02-01)": 5000,
    "ACT (02-40)": 5000,
    "03-05-----Get all AIDs": 5000,
    "Group 3 - set TTQ": 5000,
    "Group 0 - set TTQ": 5000,
    "04-09": 10000,
    "Set group B0 (9F66 = 80 00 40 00)": 3000,
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ??",
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "0201_Discover_8741": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? 25 36 35 30 34 38 34 30 32 34 30 34 33 31 38 35 35 3D ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "0201_Discover_8741 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 00",
    "0201_Discover_8741 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "0240_Discover_8741": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 36 35 30 34 38 34 30 32 34 30 34 33 31 38 35 35 3D ?? ?? ?? ?? ?? ?? ?? 30 31 30 30 31 ?? ?? ?? ?? ?? ?? ?? ??",
    "0240_Discover_8741 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 31 DF EF 17 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EF 18 25",
    "0240_Discover_8741 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "56/ 57": "56 41 42 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 57 13",
    "57 EMV": "57 13 65 04 84 02 40 43 18 55 D2 ?? 12 91 00 10 19 21 00 00 0F",
    "9f39": "9F 39 01 91",
    "9f39 EMV": "9F 39 01 07",
    "ffee01": "FF EE 01 ?? DF 30 01 00",
    "ffee01 (NEO2)": "FF EE 01 ?? ** ** ** ** ** DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02 31 00",
    "dfee26 EMV": "DF EE 26 02 21 00",
    "dfef4c": "DF EF 4C 06 00 27 00 00 00 00",
    "dfef4d": "DF EF 4D 27 3B 36 35 30 34 38 34 30 32 34 30 34 33 31 38 35 35 3D 32 31 30 31 32 39 31 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F",
    "Group 3, Discover 1": "FF E4 01 03 9F 06 07 A0 00 00 03 24 10 10",
    "Group 3, Discover 2": "FF E4 01 03 9F 06 07 A0 00 00 01 52 30 10",
    "Group 0, Discover 1": "FF E4 01 00 9F 06 07 A0 00 00 03 24 10 10",
    "Group 0, Discover 2": "FF E4 01 00 9F 06 07 A0 00 00 01 52 30 10",
}
RX_ORDER = ["03 00", "Change Poll Mode Response", "Configuration Change Response", "0201_Discover_8741", "0201_Discover_8741 (NEO2)", "0201_Discover_8741 (NEO3)", "0240_Discover_8741", "0240_Discover_8741 (NEO2)", "0240_Discover_8741 (NEO3)", "56/ 57", "57 EMV", "9f39", "9f39 EMV", "ffee01", "ffee01 (NEO2)", "dfee26", "dfee26 (NEO2)", "dfee26 EMV", "dfef4c", "dfef4d", "Group 3, Discover 1", "Group 3, Discover 2", "Group 0, Discover 1", "Group 0, Discover 2"]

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

_acc = []   # frames received since the last reset() (Docklight receive counter)

def reset(*a):
    """DL.ResetReceiveCounter: forget what was received before"""
    del _acc[:]
    _last["fresh"] = False
    return None

def _read_more():
    try:
        r = DL.GetResponse()
    except Exception:
        r = ""
    r = " ".join(vb_str(r).upper().split()) if r else ""
    if r:
        _acc.append(r)
        return True
    return False

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, body, frame = SEQ[key]
    _last["txname"] = key
    t0 = _now_ms()
    try:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same bytes with SendIOCommand
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        ok = DL.SendIOCommand("IDG", body, TID_TIMEOUT.get(tid, 5000), 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
    for r in rsp:
        _acc.append(r)
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, t0=t0, fresh=True)
    return ok

def _count(pat):
    n = len([r for r in _acc if _match(r, pat)])
    if n == 0 and _acc and _match(" ".join(_acc), pat):
        n = 1
    return n

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: looks for the receive sequence in everything received
    since the last reset(); if it is not there yet, keeps reading DL.GetResponse() for tmo ms
    (counted from the send when this is the first wait after a send, as in Docklight)."""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    ms = vb_num(tmo) if tmo is not None else 0
    start = _last.get("t0", _now_ms()) if _last.get("fresh") else _now_ms()
    _last["fresh"] = False
    t_end = start + ms
    while True:
        if _count(pat) >= int(vb_num(count)):
            DL.SetWindowText("Green", "[" + key + "] received")
            return 1
        if _now_ms() >= t_end:
            break
        if not _read_more():
            time.sleep(0.01)
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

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
#  Converted from Applepay0024.pts
#  ApplePay under Poll on demand + Burst mode OFF with Discover card
# =====================================================================
result = 1
errCnt = 0
ProjectName = "Applepay0024"
result1 = result2 = result3 = result4 = result5 = result6 = result7 = 0

def check_tap(cmd):
    """Waits and checks of one ApplePay Discover tap, as in the .pts (cmd = "0201" or "0240")"""
    if vb_eq(modelcheck, 7):
        if vb_ne(readerType, "NEO2"):
            r1 = wait(cmd + "_Discover_8741", 1, 5000)
        else:
            r1 = wait(cmd + "_Discover_8741 (NEO2)", 1, 5000)
    else:
        r1 = wait(cmd + "_Discover_8741 (NEO3)", 1, 5000)
    if vb_eq(modelcheck, 7):
        if vb_ne(readerType, "NEO2"):
            r2 = wait("dfee26", 1, 2000)
        else:
            r2 = wait("dfee26 (NEO2)", 1, 2000)
    else:
        r2 = wait("dfee26 EMV", 1, 2000)
    if vb_ne(readerType, "NEO2"):
        r3 = wait("ffee01", 1, 2000)
    else:
        r3 = wait("ffee01 (NEO2)", 1, 2000)
    if vb_eq(modelcheck, 7):
        r4 = wait("56/ 57", 1, 2000)
        r5 = wait("9f39", 1, 2000)
    else:
        r4 = wait("57 EMV", 1, 2000)
        r5 = wait("9f39 EMV", 1, 2000)
    if vb_eq(r1, 0): log("\r\nData: incorrect!")
    if vb_eq(r2, 0): log("\r\nTag DFEE26: incorrect!")
    if vb_eq(r3, 0): log("\r\nTag FFEE01: incorrect!")
    if vb_eq(r4, 0): log("\r\nTrack Tag(s) ex. 56, 57..., etc.: incorrect!")
    if vb_eq(r5, 0): log("\r\nTag 9F39: incorrect!")
    return not (vb_eq(r1, 0) or vb_eq(r2, 0) or vb_eq(r3, 0) or vb_eq(r4, 0) or vb_eq(r5, 0))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay0024")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    modelcheck = msgbox("Is this NEO3/ 4 project?", 4)

    if vb_ne(result, 0):
        pause(400)
        reset()
        log("--- 04-09")
        send("04-09")
        result = wait("Configuration Change Response", 1, 10000)

    if vb_ne(result, 0):
        pause(400)
        reset()
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("Change Poll Mode Response", 1, 3000)

    if vb_ne(result, 0):
        pause(400)
        reset()
        log("\r\n")
        log("--- Burst Off *** " + readerType)
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (NEO2)")
        else:
            send("Burst Off")
        result = wait("Configuration Change Response", 1, 3000)

    if vb_eq(modelcheck, 7) and vb_eq(readerType, "NEO2"):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Set group B0 (9F66 = 80 00 40 00)")
            send("Set group B0 (9F66 = 80 00 40 00)")
            result = wait("Configuration Change Response", 1, 3000)
    # ------------------------------------------------------------
    if vb_ne(result, 0):
        reset()
        msgbox("Click OK --> Tap ApplePay Discover_PAN ****8741", 0)
        log("\r\n")
        log("--- ACT (02-01)")
        send("ACT (02-01)")
        if not check_tap("0201"):
            result = 0
        # --------------------------------------------------------
        # (inside the same block as in the .pts: 02-40 runs even if the 02-01 checks failed)
        reset()
        msgbox("Click OK --> Tap ApplePay Discover_PAN ****8741", 0)
        log("\r\n")
        log("--- ACT (02-40)")
        send("ACT (02-40)")
        if not check_tap("0240"):
            result = 0
    log("\r\n")
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except SystemExit:
    pass
except Exception as e:
    fail("Script error: " + str(e))
    result = 0
summary()
