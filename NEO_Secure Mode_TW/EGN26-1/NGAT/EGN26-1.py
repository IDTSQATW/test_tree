import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EGN26-1.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "Erase All Key (83-00)": ("Erase All Key (83-00)", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext Key - command 1 (80-00)": ("Load Plaintext Key - command 1 (80-00)", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext Key - command 2  (80-00)": ("Load Plaintext Key - command 2 (80-00)", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load Encrypted KPK (80-01)": ("Load Encrypted KPK (80-01)", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Enter DUKPT Key (81-00)": ("Enter DUKPT Key (81-00)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "Enable Data Encryption  (C7-36)": ("Enable Data Encryption (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Activate Transaction (02-40) - 9F02": ("Activate Transaction (02-40) - 9F02", "02 40 0A 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0A 0A 9F 02 06 00 00 00 00 10 00 18 73"),
    "Activate Transaction (02-40) - 9F02_MSR only": ("Activate Transaction (02-40) - 9F02_MSR only", "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0F 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01 FC 24"),
    "60-10": ("60-10", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "FFEE12": "FF EE 12 0A",
    "FFEE12 (NEO2)": "DF EE 12 0A",
    "msr-ksn": "03 9F 39 01",
    "USE CHIP READER": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 0E 1C 02 00 00 00 77 C8",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
}
RX_ORDER = ["04-xx ok resp", "83-00 ok resp", "80-xx ok resp", "81-xx ok resp", "C7-xx ok resp", "FFEE12", "FFEE12 (NEO2)", "msr-ksn", "USE CHIP READER", "USE MAGSTRIPE"]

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
#  Converted from EGN26-1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EGN26-1"
countf = EMPTY
finalcount = EMPTY
hwcheck = EMPTY
i = EMPTY
msrcheck = EMPTY
r = []
readercheck = EMPTY
usercheck = EMPTY
r = vb_dim(5)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN26-1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = msgbox("Does the reader support MSR?", 4)
    if vb_ne(readerType, "NEO2"):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Erase All Key (83-00)")
            send("Erase All Key (83-00)", tmo=2000)
            result = wait("83-00 ok resp", 1, 2000)
            pause(300)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Load KPK")
                send("Load Plaintext Key - command 1 (80-00)", tmo=2000)
                result = wait("80-xx ok resp", 1, 2000)
                pause(300)
                if vb_ne(result, 0):
                    reset()
                    send("Load Plaintext Key - command 2  (80-00)", tmo=2000)
                    result = wait("80-xx ok resp", 1, 2000)
                    pause(300)
                    if vb_ne(result, 0):
                        reset()
                        send("Load Encrypted KPK (80-01)", tmo=2000)
                        result = wait("80-xx ok resp", 1, 2000)
                        pause(300)
                        if vb_ne(result, 0):
                            reset()
                            log("\r\n")
                            log("--- Load DUKPT key")
                            send("Enter DUKPT Key (81-00)", tmo=2000)
                            result = wait("81-xx ok resp", 1, 2000)
                            pause(300)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Enable Data Encryption  (C7-36)")
            send("Enable Data Encryption  (C7-36)", tmo=5000)
            result = wait("C7-xx ok resp", 1, 5000)
    else:
        readercheck = msgbox("Does reader has data key & encryption on (03)?", 4)
        if vb_eq(readercheck, 7):
            result = 0
    if truthy(vb_or(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 6))):
        if vb_ne(result, 0):
            hwcheck = inputbox(cat("Which interface do u want to verify:", "\r\n", "\r\n", "1) CL", "\r\n", "2) CT", "\r\n", "3) MSR", "\r\n", "\r\n", "4) EXIT"), 0, "4")
            while not (vb_eq(hwcheck, 4)):
                if vb_eq(hwcheck, 1):
                    countf = 0
                    result = 1
                    i = 1
                    _t1_end = vb_num(3)
                    _t1_step = vb_num(1)
                    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
                        if vb_ne(result, 0):
                            msgbox("Click OK --> Tap any bank card", 0)
                            reset()
                            log("\r\n")
                            log("--- Activate Transaction (02-40): Tap card")
                            send("Activate Transaction (02-40) - 9F02", tmo=10000)
                            if vb_ne(readerType, "NEO2"):
                                result = wait("FFEE12", 1, 10000)
                            else:
                                result = wait("FFEE12 (NEO2)", 1, 10000)
                            pause(2000)
                        else:
                            countf = vb_add(countf, 1)
                        i = vb_num(i) + _t1_step
                    if vb_eq(countf, 0):
                        usercheck = msgbox("Can KSN work per transaction? (to increase progressively)", 4)
                        if vb_eq(usercheck, 7):
                            finalcount = 1
                    else:
                        finalcount = 1
                if vb_eq(hwcheck, 2):
                    countf = 0
                    result = 1
                    i = 1
                    _t2_end = vb_num(3)
                    _t2_step = vb_num(1)
                    while (vb_num(i) <= _t2_end) if _t2_step >= 0 else (vb_num(i) >= _t2_end):
                        if vb_ne(result, 0):
                            msgbox("Click OK --> Insert T=0 card", 0)
                            reset()
                            log("\r\n")
                            log("--- Contact Start Transaction (60-10)")
                            send("60-10", tmo=10000)
                            if vb_ne(readerType, "NEO2"):
                                result = wait("FFEE12", 1, 10000)
                            else:
                                result = wait("FFEE12 (NEO2)", 1, 10000)
                            pause(2000)
                            if vb_ne(result, 0):
                                reset()
                                log("\r\n")
                                send("60-11", tmo=5000)
                                if vb_ne(readerType, "NEO2"):
                                    result = wait("FFEE12", 1, 5000)
                                pause(2000)
                                if vb_ne(result, 0):
                                    reset()
                                    log("\r\n")
                                    send("60-12", tmo=5000)
                                    if vb_ne(readerType, "NEO2"):
                                        result = wait("FFEE12", 1, 5000)
                                    pause(2000)
                                else:
                                    countf = vb_add(countf, 1)
                            else:
                                countf = vb_add(countf, 1)
                            msgbox("Remove card, click OK", 0)
                        else:
                            countf = vb_add(countf, 1)
                        i = vb_num(i) + _t2_step
                    if vb_eq(countf, 0):
                        usercheck = msgbox("Can KSN work per transaction? (to increase progressively)", 4)
                        if vb_eq(usercheck, 7):
                            finalcount = 1
                    else:
                        finalcount = 1
                    countf = 0
                    result = 1
                    if vb_eq(msrcheck, 6):
                        i = 1
                        _t3_end = vb_num(3)
                        _t3_step = vb_num(1)
                        while (vb_num(i) <= _t3_end) if _t3_step >= 0 else (vb_num(i) >= _t3_end):
                            if vb_ne(result, 0):
                                msgbox("Click OK --> Swipe T=0 card", 0)
                                reset()
                                log("\r\n")
                                log("--- Contact Start Transaction (60-10)")
                                send("60-10", tmo=10000)
                                if vb_ne(readerType, "NEO2"):
                                    result = wait("USE CHIP READER", 1, 10000)
                                if vb_ne(result, 0):
                                    msgbox("Click OK --> Insert T=0 card", 0)
                                    if vb_ne(readerType, "NEO2"):
                                        result = wait("FFEE12", 1, 10000)
                                    else:
                                        result = wait("FFEE12 (NEO2)", 1, 10000)
                                    pause(2000)
                                    if vb_ne(result, 0):
                                        reset()
                                        log("\r\n")
                                        send("60-11", tmo=5000)
                                        if vb_ne(readerType, "NEO2"):
                                            result = wait("FFEE12", 1, 5000)
                                        pause(2000)
                                        if vb_ne(result, 0):
                                            reset()
                                            log("\r\n")
                                            send("60-12", tmo=5000)
                                            if vb_ne(readerType, "NEO2"):
                                                result = wait("FFEE12", 1, 5000)
                                            pause(2000)
                                        else:
                                            countf = vb_add(countf, 1)
                                    else:
                                        countf = vb_add(countf, 1)
                                    msgbox("Remove card, click OK", 0)
                                else:
                                    countf = vb_add(countf, 1)
                            else:
                                countf = vb_add(countf, 1)
                            i = vb_num(i) + _t3_step
                        if vb_eq(countf, 0):
                            usercheck = msgbox("Can KSN work per transaction? (to increase progressively)", 4)
                            if vb_eq(usercheck, 7):
                                finalcount = 1
                        else:
                            finalcount = 1
                    countf = 0
                    result = 1
                    if vb_eq(msrcheck, 6):
                        i = 1
                        _t4_end = vb_num(3)
                        _t4_step = vb_num(1)
                        while (vb_num(i) <= _t4_end) if _t4_step >= 0 else (vb_num(i) >= _t4_end):
                            if vb_ne(result, 0):
                                msgbox("Click OK --> Swipe T=0 card", 0)
                                reset()
                                log("\r\n")
                                log("--- Contact Start Transaction (60-10)")
                                send("60-10", tmo=10000)
                                if vb_ne(readerType, "NEO2"):
                                    result = wait("USE CHIP READER", 1, 10000)
                                if vb_ne(result, 0):
                                    msgbox("Click OK --> Insert T=0 card that can NOT be powered on", 0)
                                    if vb_ne(readerType, "NEO2"):
                                        result = wait("USE MAGSTRIPE", 1, 10000)
                                    if vb_ne(result, 0):
                                        msgbox("Click OK --> Swipe T=0 card", 0)
                                        result = wait("msr-ksn", 1, 10000)
                                        pause(5000)
                                    else:
                                        countf = vb_add(countf, 1)
                                else:
                                    countf = vb_add(countf, 1)
                            else:
                                countf = vb_add(countf, 1)
                            i = vb_num(i) + _t4_step
                        if vb_eq(countf, 0):
                            usercheck = msgbox("Can KSN work per transaction? (to increase progressively)", 4)
                            if vb_eq(usercheck, 7):
                                finalcount = 1
                        else:
                            finalcount = 1
                if vb_eq(hwcheck, 3):
                    countf = 0
                    result = 1
                    i = 1
                    _t5_end = vb_num(3)
                    _t5_step = vb_num(1)
                    while (vb_num(i) <= _t5_end) if _t5_step >= 0 else (vb_num(i) >= _t5_end):
                        if vb_ne(result, 0):
                            msgbox("Click OK --> Swipe any bank card", 0)
                            reset()
                            log("\r\n")
                            log("--- Activate Transaction (02-40): Swipe card")
                            send("Activate Transaction (02-40) - 9F02_MSR only", tmo=10000)
                            result = wait("msr-ksn", 1, 10000)
                            pause(3000)
                        else:
                            countf = vb_add(countf, 1)
                        i = vb_num(i) + _t5_step
                    if vb_eq(countf, 0):
                        usercheck = msgbox("Can KSN work per transaction? (to increase progressively)", 4)
                        if vb_eq(usercheck, 7):
                            finalcount = 1
                    else:
                        finalcount = 1
                hwcheck = inputbox(cat("Which interface do u want to verify:", "\r\n", "\r\n", "1) CL", "\r\n", "2) CT", "\r\n", "3) MSR", "\r\n", "\r\n", "4) EXIT"), 0, "4")
        else:
            finalcount = 1
        if vb_ne(finalcount, 0):
            result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
