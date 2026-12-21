import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in RRPM003.txt, command body, original frame)
SEQ = {
    "Ping (18-01)": ("Ping (18-01)", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "Set Param to Default (04-09)": ("Set Param to Default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Poll on Demand (01-01)": ("Poll on Demand (01-01)", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Get Params (03-02)": ("Get Params (03-02)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "disable all  RR (FFF4 in default)": ("disable all RR (FFF4 in default)", "04 00 FF F4 03 00 06 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 00 06 01 C5 CA"),
    "enable cash trans RR (FFF4)": ("enable cash trans RR (FFF4)", "04 00 FF F4 03 00 0E 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 00 0E 01 6C 43"),
    "enable cashback trans RR (FFF4)": ("enable cashback trans RR (FFF4)", "04 00 FF F4 03 00 16 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 00 16 01 B6 C9"),
    "enable DRL RR  (FFF4)": ("enable DRL RR (FFF4)", "04 00 FF F4 03 00 26 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 00 26 01 23 CC"),
    "set cash trans RR params (04-0c)": ("set cash trans RR params (04-0c)", "04 0C 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65", "56 69 56 4F 74 65 63 68 32 00 04 0C 00 26 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65 BC 53"),
    "get cash trans RR params (03-0c)": ("get cash trans RR params (03-0c)", "03 0C", "56 69 56 4F 74 65 63 68 32 00 03 0C 00 00 5A 8A"),
    "set cashback trans RR params (04-0d)": ("set cashback trans RR params (04-0d)", "04 0D 9F 66 04 80 00 40 02 FF F4 03 00 10 00 FF F1 06 00 00 00 01 00 02 FF F5 06 00 00 00 01 50 02 9F 1B 04 00 00 00 66", "56 69 56 4F 74 65 63 68 32 00 04 0D 00 26 9F 66 04 80 00 40 02 FF F4 03 00 10 00 FF F1 06 00 00 00 01 00 02 FF F5 06 00 00 00 01 50 02 9F 1B 04 00 00 00 66 D7 24"),
    "get cashback trans RR params (03-0d)": ("get cashback trans RR params (03-0d)", "03 0D", "56 69 56 4F 74 65 63 68 32 00 03 0D 00 00 6A BD"),
    "set DRL RR params (04-0e) index 1": ("set DRL RR params (04-0e) index 1", "04 0E 01 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 01 FF F5 06 00 00 00 02 50 01 9F 1B 04 00 00 00 C9", "56 69 56 4F 74 65 63 68 32 00 04 0E 00 33 01 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 01 FF F5 06 00 00 00 02 50 01 9F 1B 04 00 00 00 C9 5F 11"),
    "set DRL RR params (04-0e) index 2": ("set DRL RR params (04-0e) index 2", "04 0E 02 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 02 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 02 FF F5 06 00 00 00 02 50 02 9F 1B 04 00 00 00 CA", "56 69 56 4F 74 65 63 68 32 00 04 0E 00 33 02 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 02 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 02 FF F5 06 00 00 00 02 50 02 9F 1B 04 00 00 00 CA 30 FF"),
    "set DRL RR params (04-0e) index 3": ("set DRL RR params (04-0e) index 3", "04 0E 03 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 03 FF F5 06 00 00 00 02 50 03 9F 1B 04 00 00 00 CB", "56 69 56 4F 74 65 63 68 32 00 04 0E 00 33 03 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 03 FF F5 06 00 00 00 02 50 03 9F 1B 04 00 00 00 CB 15 A5"),
    "set DRL RR params (04-0e) index 4": ("set DRL RR params (04-0e) index 4", "04 0E 04 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 04 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 04 FF F5 06 00 00 00 02 50 04 9F 1B 04 00 00 00 CC", "56 69 56 4F 74 65 63 68 32 00 04 0E 00 33 04 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 04 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 04 FF F5 06 00 00 00 02 50 04 9F 1B 04 00 00 00 CC CF 33"),
    "get DRL RR params (03-0e) Index1": ("get DRL RR params (03-0e) Index1", "03 0E 01", "56 69 56 4F 74 65 63 68 32 00 03 0E 00 01 01 BA A4"),
    "get DRL RR params (03-0e) index2": ("get DRL RR params (03-0e) index2", "03 0E 02", "56 69 56 4F 74 65 63 68 32 00 03 0E 00 01 02 D9 94"),
    "get DRL RR params (03-0e) index3": ("get DRL RR params (03-0e) index3", "03 0E 03", "56 69 56 4F 74 65 63 68 32 00 03 0E 00 01 03 F8 84"),
    "get DRL RR params (03-0e) index4": ("get DRL RR params (03-0e) index4", "03 0E 04", "56 69 56 4F 74 65 63 68 32 00 03 0E 00 01 04 1F F4"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "default 9F66 (TTQ) resp": "9F 66 04 80 00 40 00",
    "default FFF1 (terminal CL trans limit) resp": "FF F1 06 00 00 00 01 00 00",
    "default FFF5 (CVM req'd limit) resp": "FF F5 06 00 00 00 00 80 00",
    "default 9F1B (Terminal floor limit) resp": "9F 1B 04 00 00 17 70",
    "default 9F5A resp": "9F 5A 01 00",
    "get cash trans RR params resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 26 9F 66 04 80 00 40 01 FF F4 03 00 08 00 FF F1 06 00 00 00 01 00 01 FF F5 06 00 00 00 01 50 01 9F 1B 04 00 00 00 65 77 A0",
    "get cashback trans RR params resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 26 9F 66 04 80 00 40 02 FF F4 03 00 10 00 FF F1 06 00 00 00 01 00 02 FF F5 06 00 00 00 01 50 02 9F 1B 04 00 00 00 66 B8 2B",
    "get DRL RR params (03-0e) Index1 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 33 01 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 01 FF F5 06 00 00 00 02 50 01 9F 1B 04 00 00 00 C9 30 59",
    "get DRL RR params (03-0e) Index2 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 33 02 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 02 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 02 FF F5 06 00 00 00 02 50 02 9F 1B 04 00 00 00 CA DE 36",
    "get DRL RR params (03-0e) Index3 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 33 03 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 03 FF F5 06 00 00 00 02 50 03 9F 1B 04 00 00 00 CB 84 13",
    "get DRL RR params (03-0e) Index4 resp": "06 69 56 4F 74 65 63 68 32 00 03 00 00 33 04 9F 5A 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 04 FF F4 03 00 20 00 FF F1 06 00 00 00 02 00 04 FF F5 06 00 00 00 02 50 04 9F 1B 04 00 00 00 CC 12 C9",
    "get param (03-02) cmd resp": "56 69 56 4F 74 65 63 68 32 00 03 00 01",
    "ping resp": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "generic 01-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "generic 04-xx cmd resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
RX_ORDER = ["default 9F66 (TTQ) resp", "default FFF1 (terminal CL trans limit) resp", "default FFF5 (CVM req'd limit) resp", "default 9F1B (Terminal floor limit) resp", "default 9F5A resp", "get cash trans RR params resp", "get cashback trans RR params resp", "get DRL RR params (03-0e) Index1 resp", "get DRL RR params (03-0e) Index2 resp", "get DRL RR params (03-0e) Index3 resp", "get DRL RR params (03-0e) Index4 resp", "get param (03-02) cmd resp", "ping resp", "generic 01-xx cmd resp", "generic 04-xx cmd resp"]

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
#  Converted from RRPM003.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "RRPM003"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RRPM003")
try:
    if vb_ne(result, 0):
        reset()
        log("--- Poll on Demand (01-01)")
        send("Poll on Demand (01-01)", tmo=5000)
        result = wait("generic 01-xx cmd resp", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log("--- Set Param to Default (04-09)")
        send("Set Param to Default (04-09)", tmo=15000)
        result = wait("generic 04-xx cmd resp", 1, 15000)
    if vb_ne(result, 0):
        reset()
        log("--- disable all  RR (FFF4 in default)")
        send("disable all  RR (FFF4 in default)", tmo=5000)
        result = wait("generic 04-xx cmd resp", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log("--- Get Params (03-02)")
        send("Get Params (03-02)", tmo=6000)
        result = wait("get param (03-02) cmd resp", 1, 6000)
    if vb_ne(result, 0):
        result = wait("default 9F66 (TTQ) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default 9F1B (Terminal floor limit) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default FFF1 (terminal CL trans limit) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default FFF5 (CVM req'd limit) resp", 1, 1000)
    if vb_ne(result, 0):
        reset()
        log("--- set cashback trans RR params (04-0d)")
        send("set cashback trans RR params (04-0d)", tmo=6000)
        result = wait("generic 04-xx cmd resp", 1, 6000)
    if vb_ne(result, 0):
        reset()
        log("--- get cashback trans RR params (03-0d)")
        send("get cashback trans RR params (03-0d)", tmo=6000)
        result = wait("get cashback trans RR params resp", 1, 6000)
    pause(3000)
    if vb_ne(result, 0):
        reset()
        log("--- Get Params (03-02)")
        send("Get Params (03-02)", tmo=6000)
        result = wait("get param (03-02) cmd resp", 1, 6000)
    if vb_ne(result, 0):
        result = wait("default 9F66 (TTQ) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default 9F1B (Terminal floor limit) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default FFF1 (terminal CL trans limit) resp", 1, 1000)
    if vb_ne(result, 0):
        result = wait("default FFF5 (CVM req'd limit) resp", 1, 1000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
