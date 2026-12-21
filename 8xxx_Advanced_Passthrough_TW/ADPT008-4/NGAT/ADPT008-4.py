import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ADPT008-4.txt, command body, original frame)
SEQ = {
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "PT on": ("PT on", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Poll for token": ("Poll for token", "2C 02 0F 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0F 00 11 4E"),
    "2C-0B": ("2C-0B", "2C 0B 1D 00 01 00 01 00 FF", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 07 1D 00 01 00 01 00 FF 0A 6A"),
    "2C-0C": ("2C-0C", "2C 0C 0F 00 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 04 0F 00 00 01 C3 FF"),
    "2c-03  AID (virtual card)": ("2c-03 AID (virtual card)", "2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00 E7 4C"),
    "2c-03 (physical card)": ("2c-03 (physical card)", "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0C 00 A4 04 00 07 D2 76 00 00 85 01 00 D8 CC"),
    "2c-03 GetVersion 1": ("2c-03 GetVersion 1", "2C 03 90 60 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 60 00 00 00 A3 DD"),
    "PT off": ("PT off", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "2c-07 Read Block #2": ("2c-07 Read Block #2", "2C 07 41 02", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 02 63 C7"),
    "2c-08 Write Block #2": ("2c-08 Write Block #2", "2C 08 41 02 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 02 11 11 11 11 13 E9"),
    "2c-02 w/ ECP1.0 (VAS only)": ("2c-02 w/ ECP1.0 (VAS only)", "2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 01 00 DF 01 01 03", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 17 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 01 00 DF 01 01 03 CF B9"),
    "2c-02 w/ ECP1.0 VAS & PAY": ("2c-02 w/ ECP1.0 VAS & PAY", "2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 1F 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FE 82"),
    "2c-02 w/ ECP1.0 VAS or PAY": ("2c-02 w/ ECP1.0 VAS or PAY", "2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 1F 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 9D C7"),
    "2c-02 w/ ECP2.0 (VAS only)": ("2c-02 w/ ECP2.0 (VAS only)", "2C 02 20 00 0F FF EE 06 1A 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF 01 01 03 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 23 20 00 0F FF EE 06 1A 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF 01 01 03 01 01 5A D3"),
    "2c-02 w/ ECP2.0 VAS & PAY": ("2c-02 w/ ECP2.0 VAS & PAY", "2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 29 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00 0A AF"),
    "2c-02 w/ ECP2.0 VAS or PAY": ("2c-02 w/ ECP2.0 VAS or PAY", "2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 29 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00 01 CA"),
    "2c-02 w/ Contactless Interface only (all enabled)": ("2c-02 w/ Contactless Interface only (all enabled)", "2C 02 20 00 0F", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 03 20 00 0F A6 95"),
    "2c-02 w/ ECP2.0 w/o DFED57": ("2c-02 w/ ECP2.0 w/o DFED57", "2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 02 00 DF 01 01 03", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 17 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 02 00 DF 01 01 03 CF B9"),
    "2c-02 w/ incorrect length of tag FFEE06": ("2c-02 w/ incorrect length of tag FFEE06", "2C 02 20 00 0F FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 1F 20 00 0F FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "2C-FB (5 sec timeout)": ("2C-FB (5 sec timeout)", "2C FB 05", "56 69 56 4F 74 65 63 68 32 00 2C FB 00 01 05 7B AA"),
    "2C-FB w/o timeout": ("2C-FB w/o timeout", "2C FB", "56 69 56 4F 74 65 63 68 32 00 2C FB 00 00 38 0F"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00 44 96",
    "2c fb 00": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00",
    "2c fb 08": "56 69 56 4F 74 65 63 68 32 00 2C 08 00 00",
    "2c cmd 0B resp": "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 00",
    "2c cmd 0C resp": "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 00",
}
RX_ORDER = ["pt resp", "poll token resp", "2c cmd 00 resp", "2c-03  AID (virtual card) resp", "2c fb 00", "2c fb 08", "2c cmd 0B resp", "2c cmd 0C resp"]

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
#  Converted from ADPT008-4.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ADPT008-4"
vbyesonly = EMPTY

def ptcmdtest():
    global result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- cmd 2C-02")
        send("Poll for token", tmo=2000)
        result = wait("2c cmd 0B resp", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- cmd 2C-0B")
        send("2C-0B", tmo=2000)
        result = wait("2c cmd 0B resp", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- cmd 2C-0C")
        send("2C-0C", tmo=2000)
        result = wait("2c cmd 0B resp", 1, 2000)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT008-4")
try:
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Start ///////////////////////////////////////////////////")
        send("PT on", tmo=2000)
        result = wait("pt resp", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-FB (5 sec timeout)")
        send("2C-FB (5 sec timeout)", tmo=2000)
        result = wait("2c cmd 0C resp", 1, 2000)
    if vb_ne(result, 0):
        msgbox("Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json) on reader and then click OK", vbyesonly)
        reset()
        log("\r\n")
        log("--- Poll for token")
        send("Poll for token", tmo=2000)
        result = wait("poll token resp", 1, 2000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- 2c-03  AID (virtual card)")
        send("2c-03  AID (virtual card)", tmo=3000)
        result = wait("2c-03  AID (virtual card) resp", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-FB (5 sec timeout)    *Do NOT remove the mobile phone...")
        send("2C-FB (5 sec timeout)", tmo=6000)
        result = wait("2c fb 08", 1, 6000)
    if vb_ne(result, 0):
        ptcmdtest()
        msgbox("Remove the card --> Click OK")
        log(cat("\r\n", "\r\n", "(user had removed card)"))
        ptcmdtest()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-FB (5 sec timeout)")
        send("2C-FB (5 sec timeout)", tmo=2000)
        result = wait("2c fb 00", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll for token")
        send("Poll for token", tmo=2000)
        result = wait("2c cmd 0C resp", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Start ///////////////////////////////////////////////////")
        send("PT on", tmo=2000)
        result = wait("pt resp", 1, 2000)
    if vb_ne(result, 0):
        msgbox("Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json) on reader and then click OK", vbyesonly)
        reset()
        log("\r\n")
        log("--- Poll for token")
        send("Poll for token", tmo=5000)
        result = wait("poll token resp", 1, 5000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- 2c-03  AID (virtual card)")
        send("2c-03  AID (virtual card)", tmo=3000)
        result = wait("2c-03  AID (virtual card) resp", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-FB (5 sec timeout)    *Do NOT remove the mobile phone...")
        send("2C-FB (5 sec timeout)", tmo=6000)
        result = wait("2c fb 08", 1, 6000)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off", tmo=3000)
        result = wait("pt resp", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Start ///////////////////////////////////////////////////")
        send("PT on", tmo=2000)
        result = wait("pt resp", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll for token")
        send("Poll for token", tmo=2000)
        result = wait("poll token resp", 1, 2000)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- 2c-03  AID (virtual card)")
        send("2c-03  AID (virtual card)", tmo=3000)
        result = wait("2c-03  AID (virtual card) resp", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 2C-FB (5 sec timeout)")
        send("2C-FB (5 sec timeout)", tmo=2000)
        pause(300)
        msgbox("Remove the card --> Click OK")
        result = wait("2c fb 00", 1, 2000)
    if vb_eq(result, 0):
        reset()
        log("\r\n")
        log("--- PassThrough Stop")
        send("PT off")
        pause(200)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
