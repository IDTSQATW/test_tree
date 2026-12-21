import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR056.txt, command body, original frame)
SEQ = {
    "60-16 Contact Set ICS Identification (01)": ("60-16 Contact Set ICS Identification (01)", "60 16 01", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 01 D0 CD"),
    "60-16 Contact Set ICS Identification (02 = Default)": ("60-16 Contact Set ICS Identification (02 = Default)", "60 16 02", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 02 B3 FD"),
    "60-16 Contact Set ICS Identification (03)": ("60-16 Contact Set ICS Identification (03)", "60 16 03", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 03 92 ED"),
    "60-16 Contact Set ICS Identification (04)": ("60-16 Contact Set ICS Identification (04)", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
    "60-16 Contact Set ICS Identification (05)": ("60-16 Contact Set ICS Identification (05)", "60 16 05", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 05 54 8D"),
    "60-15 Contact Get ICS Identification": ("60-15 Contact Get ICS Identification", "60 15", "56 69 56 4F 74 65 63 68 32 00 60 15 00 00 A6 95"),
    "60-06 (9F33 = 60 F8 C8)": ("60-06 (9F33 = 60 F8 C8)", "60 06 01 00 9F 33 03 60 F8 C8", "56 69 56 4F 74 65 63 68 32 00 60 06 00 08 01 00 9F 33 03 60 F8 C8 4A 84"),
    "60-06 (9F33 = 60 28 C8)": ("60-06 (9F33 = 60 28 C8)", "60 06 01 00 9F 33 03 60 28 C8", "56 69 56 4F 74 65 63 68 32 00 60 06 00 08 01 00 9F 33 03 60 28 C8 6D 91"),
    "60-06 (9F35 = 22)": ("60-06 (9F35 = 22)", "60 06 01 00 9F 35 01 22", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 9F 35 01 22 4E FB"),
    "60-06 (9F35 = 21)": ("60-06 (9F35 = 21)", "60 06 01 00 9F 35 01 21", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 9F 35 01 21 2D CB"),
    "60-06 (9F40 = F0 00 F0 A0 01)": ("60-06 (9F40 = F0 00 F0 A0 01)", "60 06 01 00 9F 40 05 F0 00 F0 A0 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 0A 01 00 9F 40 05 F0 00 F0 A0 01 3C 12"),
    "60-06 (9F40 = 60 00 F0 50 01)": ("60-06 (9F40 = 60 00 F0 50 01)", "60 06 01 00 9F 40 05 60 00 F0 50 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 0A 01 00 9F 40 05 60 00 F0 50 01 77 27"),
    "60-06 (DF11 = 01)": ("60-06 (DF11 = 01)", "60 06 01 00 DF 11 01 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 11 01 01 D5 DB"),
    "60-06 (DF11 = 00)": ("60-06 (DF11 = 00)", "60 06 01 00 DF 11 01 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 11 01 00 F4 CB"),
    "60-06 (DF26 = 00)": ("60-06 (DF26 = 00)", "60 06 01 00 DF 26 01 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 26 01 00 C1 8B"),
    "60-06 (DF26 = 01)": ("60-06 (DF26 = 01)", "60 06 01 00 DF 26 01 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 26 01 01 E0 9B"),
    "60-06 (DF27 = 01)": ("60-06 (DF27 = 01)", "60 06 01 00 DF 27 01 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 27 01 01 D0 AC"),
    "60-06 (DF27 = 00)": ("60-06 (DF27 = 00)", "60 06 01 00 DF 27 01 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 06 01 00 DF 27 01 00 F1 BC"),
    "60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)": ("60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)", "60 06 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 0E 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 3E 8C"),
    "60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)": ("60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)", "60 06 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 0E 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DE E9"),
    "60-06 1C": ("60-06 1C", "60 06 07 00 9F 33 03 60 F8 C8 9F 35 01 22 9F 40 05 F0 00 F0 A0 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 F8 C8 9F 35 01 22 9F 40 05 F0 00 F0 A0 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 D5 4A"),
    "60-06 2C": ("60-06 2C", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 17 46"),
    "60-06 3C": ("60-06 3C", "60 06 07 00 9F 33 03 60 D8 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 24 F0 C2 0E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 D8 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 F0 DC 24 F0 C2 0E 16 00 1C B2"),
    "60-06 4C": ("60-06 4C", "60 06 07 00 9F 33 03 60 08 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 08 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00 A8 28"),
    "60-06 5C": ("60-06 5C", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00 FB 9B"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "60-16 resp ok": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "60 05": "56 69 56 4F 74 65 63 68 32 00 60 05 00 00 D6 C5",
}
RX_ORDER = ["60-16 resp ok", "60 05"]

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
#  Converted from CR056.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR056"

def t1a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F33 = 60 F8 C8)")
        send("60-06 (9F33 = 60 F8 C8)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t1b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F33 = 60 28 C8)")
        send("60-06 (9F33 = 60 28 C8)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t2a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F35 = 22)")
        send("60-06 (9F35 = 22)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t2b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F35 = 21)")
        send("60-06 (9F35 = 21)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t3a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F40 = F0 00 F0 A0 01)")
        send("60-06 (9F40 = F0 00 F0 A0 01)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t3b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (9F40 = 60 00 F0 50 01)")
        send("60-06 (9F40 = 60 00 F0 50 01)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t4a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF11 = 01)")
        send("60-06 (DF11 = 01)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t4b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF11 = 00)")
        send("60-06 (DF11 = 00)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t5a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF26 = 00)")
        send("60-06 (DF26 = 00)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t5b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF26 = 01)")
        send("60-06 (DF26 = 01)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t6a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF27 = 01)")
        send("60-06 (DF27 = 01)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t6b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DF27 = 00)")
        send("60-06 (DF27 = 00)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t7a():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)")
        send("60-06 (DFEE1E = F0 DC 3C F0 C2 9E 96 00)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

def t7b():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)")
        send("60-06 (DFEE1E = D0 DC 20 D0 C4 1E 16 00)", tmo=2000)
        result = wait("60 05", 1, 2000)
        pause(500)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR056")
try:
    if vb_ne(result, 0):
        reset()
        log("--- 60-16 Contact Set ICS Identification (01)")
        send("60-16 Contact Set ICS Identification (01)", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data >> 1C")
        send("60-06 1C", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    t1b()
    t2b()
    t3b()
    t4b()
    t5a()
    t6a()
    t7b()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (02 = Default)")
        send("60-16 Contact Set ICS Identification (02 = Default)", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data >> 2C")
        send("60-06 2C", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    t1a()
    t2a()
    t3b()
    t4a()
    t5a()
    t6a()
    t7a()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (03)")
        send("60-16 Contact Set ICS Identification (03)", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data >> 3C")
        send("60-06 3C", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    t1a()
    t2a()
    t3a()
    t4b()
    t5a()
    t6a()
    t7b()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (04)")
        send("60-16 Contact Set ICS Identification (04)", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data >> 4C")
        send("60-06 4C", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    t1a()
    t2a()
    t3a()
    t4b()
    t5a()
    t6a()
    t7a()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (05)")
        send("60-16 Contact Set ICS Identification (05)", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data >> 5C")
        send("60-06 5C", tmo=2000)
        result = wait("60-16 resp ok", 1, 2000)
        pause(500)
    t1a()
    t2a()
    t3b()
    t4a()
    t5a()
    t6a()
    t7a()
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
