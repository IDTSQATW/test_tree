import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EGN13.txt, command body, original frame)
SEQ = {
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 C2 98"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 AA E9"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41 A0 6B"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42 A8 31"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "02-01-----Activate Transaction (10 sec timeout)": ("02-01-----Activate Transaction (10 sec timeout)", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 30 12"),
    "poll on demand": ("poll on demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "burst off": ("burst off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "burst off (NEO2)": ("burst off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "poll ok resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "burst ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00 20 2E",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 03 00 00 00 8D D0",
    "swipe card": "42 42 42",
    "02-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 02 00 01 25 02 1F 01 80 1F 44 28 00 83 9B ?? 2A",
    "03-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 03 00 01 25 02 1F 01 80 1F 44 28 00 83 9B ?? 2A",
}
RX_ORDER = ["erase key ok", "set dukpt type", "get dukpt type", "enc on", "load kpk ok", "dukpt ok", "poll ok resp", "burst ok resp", "02-01 resp", "03-00 resp", "swipe card", "02-01 resp OK", "03-00 resp OK"]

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
#  Converted from EGN13.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EGN13"
cardowner = EMPTY
notify = EMPTY
readercheck = EMPTY
resultignore = EMPTY

def precondition():
    global result
    reset()
    log("Erase All Keys...")
    send("Erase All Keys", tmo=2000)
    result = wait("erase key ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)", tmo=2000)
        result = wait("set dukpt type", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", tmo=2000)
            result = wait("get dukpt type", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                log(cat("\r\n", "OK!"))
            else:
                log(cat("\r\n", "Get DUKPT Key Encryption Type: FAIL!"))
        else:
            log(cat("\r\n", "Set DUKPT Key Encryption Type: FAIL!"))
    else:
        log(cat("\r\n", "Erase All Keys: FAIL!"))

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
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)", tmo=2000)
        result = wait("enc on", 1, 2000)

def AInitialize_Reader():
    global result
    reset()
    log(cat("\r\n", "--- Start PT Mode"))
    send("Start PT Mode", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    if vb_ne(result, 0):
        msgbox("Please place MiFare Sample card 308-001 on reader", 0)
        reset()
        log(cat("\r\n", "--- Turn On Antenna"))
        send("Turn On Antenna", tmo=5000)
        result = wait("Turn On Antenna (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Poll for Token"))
        send("Poll for Token", tmo=5000)
        result = wait("Poll for Token (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Authenticate Block 10h = 16d"))
        send("Authenticate Block 10h = 16d", tmo=5000)
        result = wait("PT Command (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Initialize Blocks"))
        send("Initialize Blocks", tmo=5000)
        result = wait("PT Command (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Read 3 Initialized Blocks"))
        send("Read 3 Initialized Blocks", tmo=5000)
        result = wait("Read Initialized Blocks (OK)", 1, 5000)

def ATest1():
    global result, resultignore
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1"))
        send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1", tmo=5000)
        result = wait("PT Command (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1"))
        send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1", tmo=5000)
        result = wait("PT Command (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Read Blocks 3 again"))
        send("Read 3 Blocks again", tmo=5000)
        result = wait("Read Initialized Blocks (OK)", 1, 5000)
    if vb_ne(result, 0):
        reset()
        send("Pass-Through - STOP", tmo=10000)
        result = wait("Pass-Through - START and STOP (OK)", 1, 10000)
    else:
        reset()
        send("Pass-Through - STOP", tmo=10000)
        resultignore = wait("Pass-Through - START and STOP (OK)", 1, 10000)
    pause(1000)

def Initialize_Reader():
    global result
    msgbox("Please place MiFare Sample card 308-001 on reader", 0, "Test Step")
    log(cat("\r\n", "--- Start PT Mode"))
    send("Start PT Mode", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Turn On Antenna"))
    send("Turn On Antenna", tmo=5000)
    result = wait("Turn On Antenna (OK)", 1, 5000)
    log(cat("\r\n", "--- Poll for Token"))
    send("Poll for Token", tmo=1000)
    result = wait("Poll for Token (OK)", 1, 1000)
    reset()
    log(cat("\r\n", "--- 2C-06"))
    send("2c-06")
    pause(500)
    log(cat("\r\n", "--- Get PCD&PICC Parameters"))
    send("Get PCD&PICC Parameters")
    pause(500)
    reset()
    log(cat("\r\n", "--- Initialize Blocks"))
    send("Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Initialized Blocks"))
    send("Read 3 Initialized Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    reset("Read Initialized Blocks (OK)")

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN13")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(readerType, "NEO2"):
        precondition()
        if vb_ne(result, 0):
            loadkey_D()
    else:
        readercheck = msgbox("Does reader has data key & encryption on (03)?", 4)
    reset()
    log("\r\n")
    log("--- Pass-Through Mode, Stop ")
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(1000)
    if truthy(vb_or(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 6))):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Poll on demand")
            send("poll on demand", tmo=2000)
            result = wait("poll ok resp", 1, 2000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-40"))
        if vb_ne(result, 0):
            reset()
            log("--- Pass-Through, Start")
            send(" Pass-Through, Start", tmo=10000)
            result = wait("Pass-Through, Start", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Place tag 2 card on reader before pressing OK", 0, "Advanced PassThrough")
            pause(200)
            reset()
            log("\r\n")
            log("--- Poll tag 2")
            send(" Poll tag 2 ", tmo=10000)
            result = wait("Poll tag 2 res", 1, 10000)
        if vb_ne(result, 0):
            pause(200)
            reset()
            log("\r\n")
            log("--- Tag2 Write Data(4 bytes)")
            send(" Tag2 Write Data(4 bytes)", tmo=10000)
            result = wait("Tag2 Write Data(4 bytes) res", 1, 10000)
        if vb_ne(result, 0):
            pause(200)
            reset()
            log("\r\n")
            log("--- Tag2 Read Data(16 bytes)")
            send(" Tag2 Read Data(16 bytes)", tmo=10000)
            result = wait("Tag2 Read Data(16 bytes) res", 1, 10000)
        if vb_ne(result, 0):
            pause(200)
            reset()
            log("\r\n")
            log("--- Tag2 Select sect")
            send(" Tag2 Select sect", tmo=10000)
            result = wait("Tag2 Select sect res", 1, 10000)
        pause(200)
        reset()
        log("\r\n")
        log("--- Pass-Through Mode, Stop ")
        send(" Pass-Through Mode, Stop ")
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 28-01, 2C-02, 2C-06, 2C-08, 2C-07, 2C-0A"))
        if vb_ne(result, 0):
            AInitialize_Reader()
            ATest1()
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-0B, 2C-13"))
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- PassThrough Start")
            send(" PassThrough Start", tmo=2000)
            result = wait("Positive Response", 1, 2000)
        if vb_ne(result, 0):
            notify = msgbox("Tap MasterCard and then click OK", 0)
            reset()
            log("\r\n")
            log("--- 2C-0B: ANT ON/ Poll for token/ 1 beep/ LED 0 ON")
            send("NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On", tmo=10000)
            result = wait("2c0b ok resp", 1, 10000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- GR >> 2C-13: Exchange APDU Data")
            send("gr_2c-13", tmo=10000)
            result = wait("card ok1 resp", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- PassThrough Stop")
            send(" PassThrough Stop", tmo=10000)
            result = wait("Positive Response", 1, 10000)
        else:
            reset()
            send(" PassThrough Stop", tmo=10000)
            resultignore = wait("Positive Response", 1, 10000)
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-09"))
        if vb_ne(result, 0):
            reset()
            log("--- Pass-Through Mode - (START)")
            send("Pass-Through Mode - (START)", tmo=10000)
            result = wait("Pass-Through Mode - (START) (OK)", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Press OK --> tap ViVOtech card", 0)
            reset()
            log("--- Poll for Token - Card Read (OK)")
            send("Poll For Token", tmo=20000)
            result = wait("Poll for Token - Card Read (OK)", 1, 20000)
        if vb_ne(result, 0):
            reset()
            log("--- High Level Halt - Type A RESPONSE")
            send("High Level Halt - Type A", tmo=20000)
            result = wait("High Level Halt - Type A RESPONSE (OK)", 1, 20000)
        if vb_ne(result, 0):
            reset()
            log("--- Pass-Through Mode - (STOP)")
            send("Pass-Through Mode - (STOP)", tmo=10000)
            result = wait("Pass-Through Mode - (START) (OK)", 1, 10000)
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-0C, 2C-03"))
        if vb_ne(result, 0):
            msgbox("Tap type 7 card --> Click OK", 0)
            reset()
            log("\r\n")
            log("--- PT START")
            send(" PT START", tmo=10000)
            result = wait("Passthrough Good response", 1, 10000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- E P4T 01")
            send(" E P4T 01", tmo=10000)
            result = wait("poll card", 1, 10000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- PPSE ")
            send(" PPSE ", tmo=10000)
            result = wait("ppse", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Select ")
            send(" Select ", tmo=10000)
            result = wait("select", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- GPO ")
            send(" GPO ", tmo=10000)
            result = wait("gpo", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Read Record ")
            send(" Read Record ", tmo=10000)
            result = wait("rr", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- ccc")
            send(" ccc", tmo=10000)
            result = wait("ccc", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- PT STOP")
            send(" PT STOP", tmo=10000)
            result = wait("Passthrough Good response", 1, 10000)
        else:
            reset()
            send(" PT STOP", tmo=10000)
            resultignore = wait("Passthrough Good response", 1, 10000)
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 28-01, 0B-02, 0A-02"))
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- Enable Pass Through"))
            send("Enable Pass Through", tmo=10000)
            result = wait("Pass-Through - START and STOP (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- Antenna Enable"))
            send("Antenna Enable", tmo=10000)
            result = wait("Antenna command status (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- Antenna Disable"))
            send("Antenna Disable", tmo=10000)
            result = wait("Antenna command status (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- Buzzer Control - Long Beep; 200 ms (00h)"))
            send("Buzzer Control - Long Beep; 200 ms (00h)", tmo=10000)
            result = wait("Buzzer command Status (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- LED 1 ON"))
            send("LED 1 ON", tmo=10000)
            result = wait("LED 1 command status (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- LED 1 OFF"))
            send("LED 1 OFF", tmo=10000)
            result = wait("LED 1 command status (OK)", 1, 10000)
        pause(300)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "--- Disable Pass Through"))
            send("Pass-Through - STOP", tmo=10000)
            result = wait("Pass-Through - START and STOP (OK)", 1, 10000)
        else:
            reset()
            send("Pass-Through - STOP", tmo=10000)
            resultignore = wait("Pass-Through - START and STOP (OK)", 1, 10000)
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-05"))
        Initialize_Reader()
        pause(1000)
        log("\r\n")
        PrintMyResult(result)
        log(cat("\r\n", "cmd: 2C-04"))
        cardowner = inputbox(cat("Which card do u want to test?", "\r\n", "1) UID = D3 AC 5A E3", "\r\n", "2) UID = 7E BD BA E5"), 0)
        if vb_ne(result, 0):
            msgbox("Place MPS001 Card onto reader. When Ready Click OK", 0)
            pause(400)
            reset()
            log("--- Start PT Mode")
            send("Start PT Mode", tmo=10000)
            result = wait("Start Pass Through Response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("---Turn On Antenna")
            send("Turn On Antenna", tmo=10000)
            result = wait("Turn On Attenna response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("---Poll For Token")
            send("Poll For Token", tmo=10000)
            if vb_eq(cardowner, 1):
                result = wait("Poll For Token MPS001 4 byte UID", 1, 10000)
            if vb_eq(cardowner, 2):
                result = wait("Poll For Token MPS001 4 byte UID-mindy", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("--- PCD Load Key 0F0F0F0F")
            send("PCD Load Key 0F0F0F0F", tmo=10000)
            result = wait("Auth Sector Response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("--- PCD Auth Sector 1 - add card snr")
            if vb_eq(cardowner, 1):
                send("PCD Auth Sector 1 - add card snr", tmo=10000)
            if vb_eq(cardowner, 2):
                send("PCD Auth Sector 1 - add card snr-mindy", tmo=10000)
            result = wait("Auth Sector Response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("--- PCD Write Block 4")
            send("PCD Write Block 4", tmo=10000)
            result = wait("Write Block Response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("--- PCD Write Data - 00's")
            send("PCD Write Data - 00's", tmo=10000)
            result = wait("Write in Block Response", 1, 10000)
        if vb_ne(result, 0):
            pause(400)
            reset()
            log("--- PCD Read Block 4")
            send("PCD Read Block 4", tmo=10000)
            result = wait("Read Block 4 Response", 1, 10000)
        send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
        pause(1000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
