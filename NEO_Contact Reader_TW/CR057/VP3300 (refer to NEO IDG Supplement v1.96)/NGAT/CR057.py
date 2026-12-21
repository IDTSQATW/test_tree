import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR057.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "04-0A": ("04-0A", "04 0A", "56 69 56 4F 74 65 63 68 32 00 04 0A 00 00 D7 69"),
    "60-04 Contact Retrieve Terminal Data": ("60-04 Contact Retrieve Terminal Data", "60 04", "56 69 56 4F 74 65 63 68 32 00 60 04 00 00 F5 E1"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00",
    "5F36": "5F 36 01 02",
    "9F1A": "9F 1A 02 08 40",
    "9F35": "9F 35 01 21",
    "9F35 (NEO2)": "9F 35 01 25",
    "9F33": "9F 33 03 60 28 C8",
    "9F33 (NEO2)": "9F 33 03 60 08 C8",
    "9F40": "9F 40 05 F0 00 F0 A0 01",
    "9F40 (NEO2)": "9F 40 05 60 00 F0 50 01",
    "9F1E": "9F 1E 08 54 65 72 6D 69 6E 61 6C",
    "9F15": "9F 15 02 12 34",
    "9F16": "9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "9F1C": "9F 1C 08 38 37 36 35 34 33 32 31",
    "9F4E": "9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E",
    "DF26": "DF 26 01 01",
    "DF10": "DF 10 08 65 6E 66 72 65 73 7A 68",
    "DF11": "DF 11 01 00",
    "DF11 (NEO2)": "DF 11 01 01",
    "DF27": "DF 27 01 00",
    "DFEE15": "DF EE 15 01 01",
    "DFEE16": "DF EE 16 01 00",
    "DFEE17": "DF EE 17 01 07",
    "DFEE18": "DF EE 18 01 80",
    "DFEE1E": "DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00",
    "DFEE1E (NEO2)": "DF EE 1E 08 50 9C 20 F0 C2 0E 16 00",
    "DFEE1F": "DF EE 1F 01 80",
    "DFEE1B": "DF EE 1B 08 30 30 30 31 35 31 30 30",
    "DFEE20": "DF EE 20 01 3C",
    "DFEE21": "DF EE 21 01 0A",
    "DFEE22": "DF EE 22 03 32 3C 3C",
    "DFEF52": "DF EF 52 01 05",
    "DFEF7D": "DF EF 7D 01 03",
    "DFEF65": "DF EF 65 01 00",
    "DFEF62": "DF EF 62 01 01",
    "9F53 (CS-1535)": "9F 53 01 50",
}
RX_ORDER = ["04 00", "60 00", "5F36", "9F1A", "9F35", "9F35 (NEO2)", "9F33", "9F33 (NEO2)", "9F40", "9F40 (NEO2)", "9F1E", "9F15", "9F16", "9F1C", "9F4E", "DF26", "DF10", "DF11", "DF11 (NEO2)", "DF27", "DFEE15", "DFEE16", "DFEE17", "DFEE18", "DFEE1E", "DFEE1E (NEO2)", "DFEE1F", "DFEE1B", "DFEE20", "DFEE21", "DFEE22", "DFEF52", "DFEF7D", "DFEF65", "DFEF62", "9F53 (CS-1535)"]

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
#  Converted from CR057.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR057"
errorCounter = EMPTY
readercheck = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR057")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    reset()
    log("--- 04-0A")
    send("04-0A", tmo=5000)
    result = wait("04 00", 1, 5000)
    pause(7000)
    errorCounter = 0
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-04 Contact Retrieve Terminal Data")
        send("60-04 Contact Retrieve Terminal Data", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(1000)
        if vb_ne(result, 0):
            result = wait("5F36", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "5F36: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "5F36: PASS"))
            result = wait("9F1A", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F1A: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F1A: PASS"))
            if vb_ne(readerType, "NEO2"):
                result = wait("9F35", 1, 300)
            if vb_eq(readerType, "NEO2"):
                result = wait("9F35 (NEO2)", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F35: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F35: PASS"))
            if vb_ne(readerType, "NEO2"):
                result = wait("9F33", 1, 300)
            if vb_eq(readerType, "NEO2"):
                result = wait("9F33 (NEO2)", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F33: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F33: PASS"))
            if vb_ne(readerType, "NEO2"):
                result = wait("9F40", 1, 300)
            if vb_eq(readerType, "NEO2"):
                result = wait("9F40 (NEO2)", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F40: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F40: PASS"))
            result = wait("9F1E", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F1E: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F1E: PASS"))
            result = wait("9F15", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F15: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F15: PASS"))
            result = wait("9F16", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F16: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F16: PASS"))
            result = wait("9F1C", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F1C: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F1C: PASS"))
            result = wait("9F4E", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F4E: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "9F4E: PASS"))
            result = wait("DF26", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DF26: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DF26: PASS"))
            result = wait("DF10", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DF10: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DF10: PASS"))
            if vb_ne(readerType, "NEO2"):
                result = wait("DF11", 1, 300)
            if vb_eq(readerType, "NEO2"):
                result = wait("DF11 (NEO2)", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DF11: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DF11: PASS"))
            result = wait("DF27", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DF27: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DF27: PASS"))
            result = wait("DFEE15", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE15: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE15: PASS"))
            result = wait("DFEE16", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE16: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE16: PASS"))
            result = wait("DFEE17", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE17: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE17: PASS"))
            result = wait("DFEE18", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE18: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE18: PASS"))
            if vb_ne(readerType, "NEO2"):
                result = wait("DFEE1E", 1, 300)
            if vb_eq(readerType, "NEO2"):
                result = wait("DFEE1E (NEO2)", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE1E: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE1E: PASS"))
            result = wait("DFEE1F", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE1F: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE1F: PASS"))
            result = wait("DFEE1B", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE1B: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE1B: PASS"))
            result = wait("DFEE20", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE20: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE20: PASS"))
            result = wait("DFEE21", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE21: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE21: PASS"))
            result = wait("DFEE22", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE22: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEE22: PASS"))
            result = wait("DFEF52", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEF52: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEF52: PASS"))
            result = wait("DFEF7D", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEF7D: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEF7D: PASS"))
            result = wait("DFEF65", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEF65: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEF65: PASS"))
            result = wait("DFEF62", 1, 300)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEF62: ** FAIL **"))
                errorCounter = vb_add(errorCounter, 1)
            else:
                log(cat("\r\n", "DFEF62: PASS"))
            if vb_eq(readercheck, 7):
                result = wait("9F53 (CS-1535)", 1, 300)
                if vb_eq(result, 0):
                    log(cat("\r\n", "9F53 (CS-1535): ** FAIL **"))
                    errorCounter = vb_add(errorCounter, 1)
                else:
                    log(cat("\r\n", "9F53 (CS-1535): PASS"))
    if vb_ne(errorCounter, 0):
        log(cat("\r\n", "\r\n", "Found ", errorCounter, " errors in testing. Please check the log file for details."))
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
