import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in Mag002.txt, command body, original frame)
SEQ = {
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Burst Auto": ("Burst Auto", "04 00 FF F7 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 02 FB 0E"),
    "Burst Off": ("Burst Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst On": ("Burst On", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "vivopay ui": ("vivopay ui", "04 00 FF F8 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 00 88 02"),
    "emea ui": ("emea ui", "04 00 FF F8 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 03 EB 32"),
    "visawave ui": ("visawave ui", "04 00 FF F8 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 02 CA 22"),
    "Burst Auto (NEO2)": ("Burst Auto (NEO2)", "04 00 DF EE 7E 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 02 00 00"),
    "Burst Off (NEO2)": ("Burst Off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Burst On (NEO2)": ("Burst On (NEO2)", "04 00 DF EE 7E 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 01 00 00"),
    "vivopay ui (NEO2)": ("vivopay ui (NEO2)", "04 00 DF EE 37 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 00 00 00"),
    "emea ui (NEO2)": ("emea ui (NEO2)", "04 00 DF EE 37 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 03 00 00"),
    "visawave ui (NEO2)": ("visawave ui (NEO2)", "04 00 DF EE 37 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 02 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ui ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Generic positive resp": "56 69 56 4F 74 65 63 68 32 00 ?? 00",
    "IDT std busrt resp": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 8E 45",
    "IDT std busrt resp3": "01 00 0C 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 81 14",
}
RX_ORDER = ["Poll Response", "ui ok resp", "Generic positive resp", "IDT std busrt resp", "IDT std busrt resp3"]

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
#  Converted from Mag002.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "Mag002"
check = EMPTY
countf = EMPTY
data = EMPTY
lcdcheck = EMPTY
prompt = EMPTY
trackcheck = EMPTY

def count():
    global countf
    countf = vb_add(countf, 1)
    log("\r\n")
    log("** FAIL **")

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Mag002")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    lcdcheck = msgbox("Does the reader support LCD?", 4)
    trackcheck = inputbox("How many tracks does the reader support?", 0)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Auto Poll")
        send(" Auto Poll", tmo=10000)
        result = wait("Generic positive resp", 1, 10000)
    if vb_eq(lcdcheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log(cat("--- Burst Auto *** ", readerType))
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send(" Burst Auto", tmo=10000)
            if vb_eq(readerType, "NEO2"):
                send("Burst Auto (NEO2)", tmo=10000)
            result = wait("Generic positive resp", 1, 10000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- ViVOpay UI")
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send("vivopay ui", tmo=10000)
            if vb_eq(readerType, "NEO2"):
                send("vivopay ui (NEO2)", tmo=10000)
            result = wait("ui ok resp", 1, 10000)
            pause(1000)
            if vb_ne(result, 0):
                log("\r\n")
                log("Burst mode data:")
                prompt = msgbox("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior", 0)
                if vb_eq(trackcheck, 2):
                    data = wait("IDT std busrt resp", 1, 5000)
                if vb_eq(trackcheck, 3):
                    data = wait("IDT std busrt resp3", 1, 5000)
                if vb_ne(data, 0):
                    check = msgbox("Does reader Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5sec?", 4)
                    if vb_eq(check, 7):
                        count()
                else:
                    count()
            else:
                count()
            reset()
            log("\r\n")
            log("--- EMEA UI")
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send("emea ui", tmo=10000)
            if vb_eq(readerType, "NEO2"):
                send("emea ui (NEO2)", tmo=10000)
            result = wait("ui ok resp", 1, 10000)
            pause(1000)
            if vb_ne(result, 0):
                log("\r\n")
                log("Burst mode data:")
                prompt = msgbox("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior", 0)
                if vb_eq(trackcheck, 2):
                    data = wait("IDT std busrt resp", 1, 5000)
                if vb_eq(trackcheck, 3):
                    data = wait("IDT std busrt resp3", 1, 5000)
                if vb_ne(data, 0):
                    check = msgbox("Does reader Beep 200ms/ all LED flash 200ms/ LCD show 'Thank You' 1.5sec?", 4)
                    if vb_eq(check, 7):
                        count()
                else:
                    count()
            else:
                count()
            reset()
            log("\r\n")
            log("--- VISA Wave UI")
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send("visawave ui", tmo=10000)
            if vb_eq(readerType, "NEO2"):
                send("visawave ui (NEO2)", tmo=10000)
            result = wait("ui ok resp", 1, 10000)
            pause(1000)
            if vb_ne(result, 0):
                log("\r\n")
                log("Burst mode data:")
                prompt = msgbox("Click OK --> swipe IDT std test card --> check Buzzer/ LED/ LCD behavior", 0)
                if vb_eq(trackcheck, 2):
                    data = wait("IDT std busrt resp", 1, 5000)
                if vb_eq(trackcheck, 3):
                    data = wait("IDT std busrt resp3", 1, 5000)
                if vb_ne(data, 0):
                    check = msgbox("Does reader no Beep/ no change LED status/ LCD show 'Thank You' 1.5sec?", 4)
                    if vb_eq(check, 7):
                        count()
                else:
                    count()
            else:
                count()
            if vb_ne(countf, 0):
                result = 0
            else:
                result = 1
        log("\r\n")
        send("Poll on Demand")
        pause(1000)
        log("\r\n")
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send("Burst Off")
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (NEO2)")
        pause(1000)
        log("\r\n")
    elif vb_eq(lcdcheck, 7):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Burst On")
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send("Burst On", tmo=2000)
            if vb_eq(readerType, "NEO2"):
                send("Burst On (NEO2)", tmo=2000)
            result = wait("Generic positive resp", 1, 2000)
            pause(1000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Burst mode data:")
            prompt = msgbox("Click OK, swipe IDT test card", 0)
            if vb_eq(trackcheck, 2):
                result = wait("IDT std busrt resp", 1, 5000)
            if vb_eq(trackcheck, 3):
                result = wait("IDT std busrt resp3", 1, 5000)
        log("\r\n")
        send("Poll on Demand")
        pause(1000)
        log("\r\n")
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send("Burst Off")
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (NEO2)")
        pause(1000)
        log("\r\n")
    else:
        log("\r\n")
        log("This test should be adjusted again...")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
