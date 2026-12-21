import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR081.txt, command body, original frame)
SEQ = {
    "05-01 Cancel transaction": ("05-01 Cancel transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "77-05": ("77-05", "77 05", "56 69 56 4F 74 65 63 68 32 00 77 05 00 00 4F 9C"),
    "12-00": ("12-00", "12 00 00", "56 69 56 4F 74 65 63 68 32 00 12 00 00 01 00 B8 CA"),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)": ("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)", "91 19 00 0C 25 03 13 05 53 12 28 03 13 05 53 12 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 75 95 FA 5A 90 9B 1C A2 89 C5 64 C3 04 01 0D 4A 44 22 F0 67 D3 F1 B2 EF 10 D6 46 5F 16 22 88 C6 67 87 A8 3A 45 FC 38 80 7C 6E 61 A7 26 9D DB 6C 48 5E 9F 5F 61 93 8A BA 34 1D 03 09 A0 E1 49 6B 0E 91 22 F8 97 36 B8 E3 D7 63 7D C1 4D 4B AF 57 6B CF 6F DE 74 97 CB 08 7A C3 2F EB AB 93 40 20 EA B8 4D 2E 6B 6C 17 F5 39 CC 5F 9C EF 01 59 12 F8 4E C7 81 8A BF 00 FD 65 FE E3 01 F7 D0 04 35 E4 AD B9 5A 94 B0 D9 91 8B A0 C1 D6 A4 B8 48 B1 B3 4A 61 87 16 58 FD A9 67 FE C1 E8 69 BE BC C4 AB BE 5B 3C 5D 71 0C 27 ED F1 BC 60 75 54 A9 67 DC F7 BF AF CC E7 E9 21 59 80 1E 76 AF 14 D5 15 BD D2 6E 79 C0 96 66 CB 0D FA CF F8 FC 1A 1B 8A 83 6E 8C 28 78 1F EC 94 C3 C1 B9 5E 80 BF A4 BD 6D D7 8A 6D 99 F6 43 75 27 22 82 17 3C 42 61 6C 15 B8 07 0F 99 A9 6C 0E BD E3 AF E9 9A 8E DA 40", "56 69 56 4F 74 65 63 68 32 00 91 19 01 42 00 0C 25 03 13 05 53 12 28 03 13 05 53 12 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 75 95 FA 5A 90 9B 1C A2 89 C5 64 C3 04 01 0D 4A 44 22 F0 67 D3 F1 B2 EF 10 D6 46 5F 16 22 88 C6 67 87 A8 3A 45 FC 38 80 7C 6E 61 A7 26 9D DB 6C 48 5E 9F 5F 61 93 8A BA 34 1D 03 09 A0 E1 49 6B 0E 91 22 F8 97 36 B8 E3 D7 63 7D C1 4D 4B AF 57 6B CF 6F DE 74 97 CB 08 7A C3 2F EB AB 93 40 20 EA B8 4D 2E 6B 6C 17 F5 39 CC 5F 9C EF 01 59 12 F8 4E C7 81 8A BF 00 FD 65 FE E3 01 F7 D0 04 35 E4 AD B9 5A 94 B0 D9 91 8B A0 C1 D6 A4 B8 48 B1 B3 4A 61 87 16 58 FD A9 67 FE C1 E8 69 BE BC C4 AB BE 5B 3C 5D 71 0C 27 ED F1 BC 60 75 54 A9 67 DC F7 BF AF CC E7 E9 21 59 80 1E 76 AF 14 D5 15 BD D2 6E 79 C0 96 66 CB 0D FA CF F8 FC 1A 1B 8A 83 6E 8C 28 78 1F EC 94 C3 C1 B9 5E 80 BF A4 BD 6D D7 8A 6D 99 F6 43 75 27 22 82 17 3C 42 61 6C 15 B8 07 0F 99 A9 6C 0E BD E3 AF E9 9A 8E DA 40 00 00"),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)": ("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)", "91 19 00 0C 26 10 07 03 29 23 29 10 07 03 29 23 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 C4 A3 45 DA 4B 7F D2 A4 20 0C 3E 69 29 70 F6 23 30 12 78 B5 62 5A FD 13 EF B7 B3 19 99 80 A3 23 CC A1 29 3A 92 AB D0 90 E6 FD A2 6F 4B E5 19 43 6E AF 6E B8 D3 79 6F E3 61 3C D1 11 C7 84 07 F6 00 A2 DD 4B 66 38 3C B5 D7 7E 08 CD 3F 5F F1 1C 26 0C 2E CF A4 C6 58 A4 28 F3 91 9A F3 23 26 1D 4B B8 5E 53 FF 6C 7E C3 A5 BD 7B D2 54 FE 70 AA AA 11 34 21 7C 99 71 58 4F 38 9E A0 CE 7B EB 9F 54 5D CF 8D A3 2D 7D 13 18 BC 0A 4E 6C 41 94 E5 27 A3 0C 60 2E 83 90 34 12 77 84 3A D5 58 DF DE BF A1 16 CA 7F 9D 74 3F 7F 35 B9 25 FB 31 1F 75 68 0F 13 89 5D 2D B2 A9 36 15 CA 71 80 02 19 FD F2 42 8B 3C 9E AB 14 27 FA BD 1A E4 97 B4 14 F3 4F 95 D8 31 A5 39 4C 1F 07 D8 37 65 FC 56 82 B2 40 67 BA 9E 37 A3 DB C8 CA BB D0 1A 64 40 05 D2 C3 54 E8 21 B9 17 A7 1E 7E 08 40 8B 97 68 AB DE", "56 69 56 4F 74 65 63 68 32 00 91 19 01 42 00 0C 26 10 07 03 29 23 29 10 07 03 29 23 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31 01 00 C4 A3 45 DA 4B 7F D2 A4 20 0C 3E 69 29 70 F6 23 30 12 78 B5 62 5A FD 13 EF B7 B3 19 99 80 A3 23 CC A1 29 3A 92 AB D0 90 E6 FD A2 6F 4B E5 19 43 6E AF 6E B8 D3 79 6F E3 61 3C D1 11 C7 84 07 F6 00 A2 DD 4B 66 38 3C B5 D7 7E 08 CD 3F 5F F1 1C 26 0C 2E CF A4 C6 58 A4 28 F3 91 9A F3 23 26 1D 4B B8 5E 53 FF 6C 7E C3 A5 BD 7B D2 54 FE 70 AA AA 11 34 21 7C 99 71 58 4F 38 9E A0 CE 7B EB 9F 54 5D CF 8D A3 2D 7D 13 18 BC 0A 4E 6C 41 94 E5 27 A3 0C 60 2E 83 90 34 12 77 84 3A D5 58 DF DE BF A1 16 CA 7F 9D 74 3F 7F 35 B9 25 FB 31 1F 75 68 0F 13 89 5D 2D B2 A9 36 15 CA 71 80 02 19 FD F2 42 8B 3C 9E AB 14 27 FA BD 1A E4 97 B4 14 F3 4F 95 D8 31 A5 39 4C 1F 07 D8 37 65 FC 56 82 B2 40 67 BA 9E 37 A3 DB C8 CA BB D0 1A 64 40 05 D2 C3 54 E8 21 B9 17 A7 1E 7E 08 40 8B 97 68 AB DE 00 00"),
    "60-10": ("60-10", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "DFED50": "DF ED 50 16 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 30 41 30 42",
    "9F1F": "9F 1F C1 20",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00",
    "60 63": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
}
RX_ORDER = ["DFED50", "9F1F", "91 00", "60 63"]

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
#  Converted from CR081.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR081"
readercheck = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR081")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Is this NEO4 project?", 4)
    if vb_ne(result, 0):
        reset()
        log("--- Start PCI Secure CMD")
        send("12-00", tmo=5000)
        pause(500)
        if vb_eq(readercheck, 7):
            send("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)", tmo=5000)
        if vb_eq(readercheck, 6):
            send("91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)", tmo=5000)
        result = wait("91 00", 1, 5000)
        if vb_ne(result, 0):
            send("77-05")
        pause(11000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- 60-10 Contact Start Transaction *** ", readerType))
        send("60-10", tmo=10000)
        result = wait("60 63", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Click OK --> Insert card (EMV Test Card, T=0)", 0)
            result = wait("DFED50", 1, 10000)
            if vb_ne(result, 0):
                result = wait("9F1F", 1, 10000)
        else:
            send("05-01 Cancel transaction")
            pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-11 Contact Authenticate Transaction")
        send("60-11", tmo=10000)
        result = wait("60 63", 1, 10000)
        if vb_ne(result, 0):
            result = wait("DFED50", 1, 10000)
        else:
            send("05-01 Cancel transaction")
            pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-12 Contact Apply Host Response")
        send("60-12", tmo=10000)
        result = wait("60 63", 1, 10000)
        if vb_ne(result, 0):
            pause(1000)
        else:
            send("05-01 Cancel transaction")
            pause(1000)
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
