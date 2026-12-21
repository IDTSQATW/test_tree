import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SBL100.txt, command body, original frame)
SEQ = {
    "All pixels off": ("All pixels off", "01 0B 01 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 01 00 00 00"),
    "All pixels on": ("All pixels on", "01 0B 01 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 01 01 00 00"),
    "RFLED 1 off": ("RFLED 1 off", "01 0B 02 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 00 00 00"),
    "RFLED 1 on": ("RFLED 1 on", "01 0B 02 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 01 00 00"),
    "RFLED 2 off": ("RFLED 2 off", "01 0B 02 10", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 10 00 00"),
    "RFLED 2 on": ("RFLED 2 on", "01 0B 02 11", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 11 00 00"),
    "RFLED 3 off": ("RFLED 3 off", "01 0B 02 20", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 20 00 00"),
    "RFLED 3 on": ("RFLED 3 on", "01 0B 02 21", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 21 00 00"),
    "RFLED 4 off": ("RFLED 4 off", "01 0B 02 30", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 30 00 00"),
    "RFLED 4 on": ("RFLED 4 on", "01 0B 02 31", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 02 31 00 00"),
    "FLASHLED 1 off": ("FLASHLED 1 off", "01 0B 03 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 00 00 00"),
    "FLASHLED 1 on": ("FLASHLED 1 on", "01 0B 03 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 01 00 00"),
    "FLASHLED 2 off": ("FLASHLED 2 off", "01 0B 03 10", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 10 00 00"),
    "FLASHLED 2 on": ("FLASHLED 2 on", "01 0B 03 11", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 11 00 00"),
    "FLASHLED 3 off": ("FLASHLED 3 off", "01 0B 03 20", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 20 00 00"),
    "FLASHLED 3 on": ("FLASHLED 3 on", "01 0B 03 21", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 21 00 00"),
    "FLASHLED 4 off": ("FLASHLED 4 off", "01 0B 03 30", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 30 00 00"),
    "FLASHLED 4 on": ("FLASHLED 4 on", "01 0B 03 31", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 03 31 00 00"),
    "All ICCLED off": ("All ICCLED off", "01 0B 04 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 04 00 00 00"),
    "All ICCLED on": ("All ICCLED on", "01 0B 04 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 04 01 00 00"),
    "Beep off": ("Beep off", "01 0B 05 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 05 00 00 00"),
    "Beep on": ("Beep on", "01 0B 05 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 05 01 00 00"),
    "TM4 Front LED Red on, green off": ("TM4 Front LED Red on, green off", "01 0B 06 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 01 00 00"),
    "TM4 Front LED Red off, green on": ("TM4 Front LED Red off, green on", "01 0B 06 02", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 02 00 00"),
    "TM4 Front LED Both on": ("TM4 Front LED Both on", "01 0B 06 03", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 03 00 00"),
    "TM4 Front LED Both off": ("TM4 Front LED Both off", "01 0B 06 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 00 00 00"),
    "TM4 Front LED Red flash, green off": ("TM4 Front LED Red flash, green off", "01 0B 06 04", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 04 00 00"),
    "TM4 Front LED Red off, green flash": ("TM4 Front LED Red off, green flash", "01 0B 06 06", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 06 00 00"),
    "TM4 Front LED Both flash": ("TM4 Front LED Both flash", "01 0B 06 08", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 08 00 00"),
    "TM4 Front LED Red flash, green on": ("TM4 Front LED Red flash, green on", "01 0B 06 05", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 05 00 00"),
    "TM4 Front LED Red on, green flash": ("TM4 Front LED Red on, green flash", "01 0B 06 07", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 06 07 00 00"),
    "TM4 Diagnose LED Both off": ("TM4 Diagnose LED Both off", "01 0B 07 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 07 00 00 00"),
    "TM4 Diagnose LED Red on, green off": ("TM4 Diagnose LED Red on, green off", "01 0B 07 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 07 01 00 00"),
    "TM4 Diagnose LED Red off, green on": ("TM4 Diagnose LED Red off, green on", "01 0B 07 02", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 07 02 00 00"),
    "TM4 Diagnose LED Both on": ("TM4 Diagnose LED Both on", "01 0B 07 03", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 07 03 00 00"),
    "All pixels and leds off": ("All pixels and leds off", "01 0B FF 00", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 FF 00 00 00"),
    "All pixels and leds on, short beeps 3 times": ("All pixels and leds on, short beeps 3 times", "01 0B FF 01", "56 69 56 4F 74 65 63 68 32 00 01 0B 00 02 FF 01 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
}
RX_ORDER = ["01 00"]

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
#  Converted from SBL100.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SBL100"
countfail = EMPTY
r1 = EMPTY
r2 = EMPTY
r3 = EMPTY
r4 = EMPTY
r5 = EMPTY
r6 = EMPTY
r7 = EMPTY
r8 = EMPTY
readercheck = EMPTY
usercheck = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SBL100")
try:
    readercheck = msgbox("Do u test VP6300?", 4)
    countfail = 0
    if vb_eq(readercheck, 6):
        msgbox("Click OK -> Monitor the LCD...", 0)
        reset()
        log("\r\n")
        log("--- All pixels on")
        send("All pixels on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1500)
        reset()
        log("\r\n")
        log("--- All pixels off")
        send("All pixels off", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(500)
        usercheck = msgbox("Does LCD All pixels ON and then OFF once?", 4)
        if truthy(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Monitor the RFLED...", 0)
        reset()
        log("\r\n")
        log("--- RFLED 1 on")
        send("RFLED 1 on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1000)
        reset()
        log("\r\n")
        log("--- RFLED 1 off")
        send("RFLED 1 off", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 2 on")
        send("RFLED 2 on", tmo=3000)
        r3 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 2 off")
        send("RFLED 2 off", tmo=3000)
        r4 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 3 on")
        send("RFLED 3 on", tmo=3000)
        r5 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 3 off")
        send("RFLED 3 off", tmo=3000)
        r6 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 4 on")
        send("RFLED 4 on", tmo=3000)
        r7 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- RFLED 4 off")
        send("RFLED 4 off", tmo=3000)
        r8 = wait("01 00", 1, 3000)
        pause(800)
        usercheck = msgbox("Does RFLED turn ON and then OFF once, from no. 1~4 by sequence?", 4)
        if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0)), vb_eq(r3, 0)), vb_eq(r4, 0)), vb_eq(r5, 0)), vb_eq(r6, 0)), vb_eq(r7, 0)), vb_eq(r8, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Monitor the FLASHLED...", 0)
        reset()
        log("\r\n")
        log("--- FLASHLED 1 on")
        send("FLASHLED 1 on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1000)
        reset()
        log("\r\n")
        log("--- FLASHLED 1 off")
        send("FLASHLED 1 off", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 2 on")
        send("FLASHLED 2 on", tmo=3000)
        r3 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 2 off")
        send("FLASHLED 2 off", tmo=3000)
        r4 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 3 on")
        send("FLASHLED 3 on", tmo=3000)
        r5 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 3 off")
        send("FLASHLED 3 off", tmo=3000)
        r6 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 4 on")
        send("FLASHLED 4 on", tmo=3000)
        r7 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- FLASHLED 4 off")
        send("FLASHLED 4 off", tmo=3000)
        r8 = wait("01 00", 1, 3000)
        pause(800)
        usercheck = msgbox("Does FLASHLED turn ON and then OFF once, from no. 1~4 by sequence?", 4)
        if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0)), vb_eq(r3, 0)), vb_eq(r4, 0)), vb_eq(r5, 0)), vb_eq(r6, 0)), vb_eq(r7, 0)), vb_eq(r8, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Monitor the ICCLED...", 0)
        reset()
        log("\r\n")
        log("--- All ICCLED on")
        send("All ICCLED on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1500)
        reset()
        log("\r\n")
        log("--- All ICCLED off")
        send("All ICCLED off", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(500)
        usercheck = msgbox("Does ICC LED turn ON and then OFF once?", 4)
        if truthy(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Listen the Buzzer...", 0)
        reset()
        log("\r\n")
        log("--- Beep on")
        send("Beep on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1000)
        reset()
        log("\r\n")
        log("--- Beep off")
        send("Beep off", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(500)
        usercheck = msgbox("Does Buzzer turn ON and then OFF once?", 4)
        if truthy(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Both off")
        send("TM4 Front LED Both off")
        pause(500)
        msgbox("Click OK -> Monitor the TM4 Front LED...", 0)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red on, green off")
        send("TM4 Front LED Red on, green off", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red off, green on")
        send("TM4 Front LED Red off, green on", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Both on")
        send("TM4 Front LED Both on", tmo=3000)
        r3 = wait("01 00", 1, 3000)
        pause(800)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Both off")
        send("TM4 Front LED Both off", tmo=3000)
        r4 = wait("01 00", 1, 3000)
        pause(800)
        usercheck = msgbox("Does TM4 Front LED turn (steady) ON as Red -> Green -> Amber color once by sequence and then OFF?", 4)
        if truthy(vb_or(vb_or(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0)), vb_eq(r3, 0)), vb_eq(r4, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Monitor the TM4 Front LED...", 0)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red flash, green off")
        send("TM4 Front LED Red flash, green off", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(2000)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red off, green flash")
        send("TM4 Front LED Red off, green flash", tmo=3000)
        r2 = wait("01 00", 1, 3000)
        pause(2000)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Both flash")
        send("TM4 Front LED Both flash", tmo=3000)
        r3 = wait("01 00", 1, 3000)
        pause(2000)
        usercheck = msgbox("Does TM4 Front LED turn (flash) ON as Red -> Green -> Amber color by sequence?", 4)
        if truthy(vb_or(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0)), vb_eq(r3, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Both off")
        send("TM4 Front LED Both off")
        pause(500)
        msgbox("Click OK -> Monitor the TM4 Front LED...", 0)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red flash, green on")
        send("TM4 Front LED Red flash, green on", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(2000)
        usercheck = msgbox("Does TM4 Front LED turn (flash) ON as Amber -> Green repeatedly?", 4)
        if truthy(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        reset()
        log("\r\n")
        log("--- TM4 Front LED Red on, green flash")
        send("TM4 Front LED Red on, green flash", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(2000)
        usercheck = msgbox("Does TM4 Front LED turn (flash) ON as Red -> Amber repeatedly?", 4)
        if truthy(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        msgbox("Click OK -> Monitor All LCD & LEDs...", 0)
        reset()
        log("\r\n")
        log("--- All pixels and leds on, short beeps 3 times")
        send("All pixels and leds on, short beeps 3 times", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(1000)
        reset()
        log("\r\n")
        log("--- All pixels and leds off")
        send("All pixels and leds off", tmo=3000)
        r1 = wait("01 00", 1, 3000)
        pause(500)
        usercheck = msgbox("Does All pixels & LEDs turn ON and beeps 3 times, finally All OFF?", 4)
        if truthy(vb_or(vb_or(vb_eq(usercheck, 7), vb_eq(r1, 0)), vb_eq(r2, 0))):
            result = 0
            countfail = vb_add(countfail, 1)
        else:
            result = 1
        log("\r\n")
        PrintMyResult(result)
        if vb_ne(countfail, 0):
            result = 0
    else:
        log("** The case for VP6300. **")
    log("\r\n")
except SystemExit:
    pass
summary()
