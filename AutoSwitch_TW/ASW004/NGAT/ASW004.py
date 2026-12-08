import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ASW004.txt, command body, original frame)
SEQ = {
    "PT Stop": ("PT Stop", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Set Configuration Global On": ("Set Configuration Global On", "04 00 DF 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7C 01 01 7D C2"),
    "Set Configuration Global On (NEO2)": ("Set Configuration Global On (NEO2)", "04 00 DF EE 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 01 00 00"),
    "Activate Transaction": ("Activate Transaction", "02 40 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 09 78 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 27 0A 9F 02 06 00 00 00 00 00 01 5F 2A 02 09 78 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02 00 00"),
    "Poll For Token": ("Poll For Token", "2C 02 00 C8", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 00 C8 06 6B"),
    "Buzzer": ("Buzzer", "0B 02 00", "56 69 56 4F 74 65 63 68 32 00 0B 02 00 01 00 F9 84"),
    "Activate Transaction2": ("Activate Transaction2", "02 40 0A 9F 02 06 00 00 00 00 10 01 5F 2A 02 08 40 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 27 0A 9F 02 06 00 00 00 00 10 01 5F 2A 02 08 40 9A 03 11 09 27 9F 21 03 10 15 20 9F 1A 02 00 56 9C 01 00 DF EF 37 01 02 00 00"),
    "Set Configuration Global Off": ("Set Configuration Global Off", "04 00 DF 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7C 01 00 5C D2"),
    "Set Configuration Global Off (NEO2)": ("Set Configuration Global Off (NEO2)", "04 00 DF EE 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 00 00 00"),
    "A0 00 00 09 99 10 10 Auto Off": ("A0 00 00 09 99 10 10 Auto Off", "04 02 FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 02 00 1E FF E4 01 01 9F 06 07 A0 00 00 09 99 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10 DF 7C 01 00 25 AA"),
    "A0 00 00 09 99 10 10 Auto Off (NEO2)": ("A0 00 00 09 99 10 10 Auto Off (NEO2)", "04 02 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 02 00 23 DF EE 2D 01 00 9F 06 07 A0 00 00 09 99 10 10 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 7C 01 00 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "A0 00 00 09 99 10 10 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 0B 06 82 84 07 A0 00 00 09 99 10 10 5C 0A",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Buzzer Response": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Generic PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Ultralight Response": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? 05 00",
    "Ultralight Response (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50 ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EC 0F ** 02",
    "Ultralight C Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 00 04 68 0E E1 ED 25 80 C5 6E",
    "ViVOcard 2 Profile 01 Rev 5 Response": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 2A F0 BE 4D 2D 34",
    "Desfire Go Tag Index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 83 40 61 BF 25 80 43 23",
    "Desfire Raw index 17": "56 69 56 4F 74 65 63 68 32 00 02 50 00 09 05 80 04 38 54 69 BF 25 80 73 B2",
    "A0 00 00 09 99 10 10 Auto Response": "06 50 82 84 07 A0 00 00 09 99 10 10 81 46",
    "Ultralight Auto Respone": "05 50 00 04 F2 A8 D9 5B 02 80 DE BC",
    "Ultralight C Auto Response": "05 50 00 04 68 0E E1 ED 25 80 0B FF",
    "ViVO Card 2 Profile 01 Rev5 Response": "05 50 00 2A F0 BE 4D E0 21",
    "Raw index 17 Response": "05 50 80 04 38 54 69 BF 25 80 BD 23",
    "Go Tag Index 17 Response": "05 50 80 04 83 40 61 BF 25 80 8D B2",
    "Activate Transaction Error Response": "56 69 56 4F 74 65 63 68 32 00 02 0A",
    "Poll for Token error": "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 00 69 FA",
    "Buzzer Error": "56 69 56 4F 74 65 63 68 32 00 0B 0C 00 00 0F 99",
    "Ping Response": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "Cancel Response": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "Win Core": "56 69 56 4F 74 65 63 68 32 00 02 50 00 06 05 00 23 42 7D 49 4D 5F",
    "Activate Transaction Response": "56 69 56 4F 74 65 63 68 32 00 02",
}
RX_ORDER = ["A0 00 00 09 99 10 10 Response", "Configuration Change Response", "Poll Response", "Buzzer Response", "Generic PT Response", "Ultralight Response", "Ultralight Response (NEO4)", "Ultralight C Response", "ViVOcard 2 Profile 01 Rev 5 Response", "Desfire Go Tag Index 17", "Desfire Raw index 17", "A0 00 00 09 99 10 10 Auto Response", "Ultralight Auto Respone", "Ultralight C Auto Response", "ViVO Card 2 Profile 01 Rev5 Response", "Raw index 17 Response", "Go Tag Index 17 Response", "Activate Transaction Error Response", "Poll for Token error", "Buzzer Error", "Ping Response", "Cancel Response", "Win Core", "Activate Transaction Response"]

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
#  Converted from ASW004.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ASW004"
prompt1 = EMPTY
prompt2 = EMPTY
prompt3 = EMPTY
readercheck = EMPTY
v2StsCode = EMPTY

def DL_OnReceive():
    global v2StsCode
    v2StsCode = rx_peek(12, "D")
    log(cat("\r\n", "v2StsCode = ", v2StsCode, "\r\n"))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW004")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    v2StsCode = 255
    readercheck = msgbox("Is this NEO4 project?", 4)
    log("--- PT Stop >>> got OC as status code")
    send("PT Stop")
    pause(1500)
    if vb_ne(result, 0):
        reset()
        log("--- Poll on Demand")
        send(" Poll on Demand", tmo=10000)
        result = wait("Poll Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("--- Set Configuration Global On")
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send(" Set Configuration Global On", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" Set Configuration Global On (NEO2)", tmo=10000)
        result = wait("Configuration Change Response", 1, 10000)
    if vb_ne(result, 0):
        prompt1 = cat(prompt1, "Place ***Mifare Ultralight card*** on reader After pressing ok. Remove card after a beep")
        result = msgbox(prompt1, 0, "Advanced PassThrough")
    if vb_ne(result, 0):
        reset()
        log("--- Activate Transaction ---> Mifare Ultralight card")
        send(" Activate Transaction", tmo=10000)
        if vb_eq(readercheck, 7):
            result = wait("Ultralight Response", 1, 10000)
        if vb_eq(readercheck, 6):
            result = wait("Ultralight Response (NEO4)", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(">>> Poll For Token >>> Buzzer >>> PT Stop")
        send(" Poll For Token", tmo=10000)
        result = wait("Generic PT Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        send(" Buzzer", tmo=10000)
        result = wait("Buzzer Response", 1, 10000)
    if vb_ne(result, 0):
        reset()
        send(" PT Stop", tmo=10000)
        result = wait("Generic PT Response", 1, 10000)
    if vb_ne(result, 0):
        prompt2 = cat(prompt2, "Place ***Visa card*** on reader After pressing ok. Remove card after a beep")
        result = msgbox(prompt2, 0, "Advanced PassThrough")
    if vb_ne(result, 0):
        reset()
        log("--- Activate Transaction 2 ---> Visa card")
        send(" Activate Transaction2", tmo=10000)
        result = wait("Activate Transaction Response", 1, 10000)
    if truthy(vb_and(vb_ne(result, 0), (vb_or(vb_eq(v2StsCode, 0), vb_eq(v2StsCode, 35))))):
        result = 1
    else:
        result = 0
    if vb_ne(result, 0):
        prompt3 = cat(prompt3, "Place ***Visa card*** on reader After pressing ok. Remove card after a beep")
        result = msgbox(prompt3, 0, "Advanced PassThrough")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Activate Transaction ---> Visa card")
        send(" Activate Transaction", tmo=10000)
        result = wait("Activate Transaction Response", 1, 10000)
    if truthy(vb_and(vb_ne(result, 0), (vb_or(vb_eq(v2StsCode, 0), vb_eq(v2StsCode, 35))))):
        result = 1
    else:
        result = 0
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- Set Configuration Global Off")
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send(" Set Configuration Global Off", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" Set Configuration Global Off (NEO2)", tmo=10000)
        result = wait("Configuration Change Response", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("--- A0 00 00 09 99 10 10 Auto Off")
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send(" A0 00 00 09 99 10 10 Auto Off", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send(" A0 00 00 09 99 10 10 Auto Off (NEO2)", tmo=10000)
        result = wait("Configuration Change Response", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("--- Poll On Demand")
        send(" Poll On Demand", tmo=10000)
        result = wait("Poll Response", 1, 10000)
    send("PT Stop")
    pause(1500)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
