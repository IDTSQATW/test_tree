import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EGN27.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "04-0A Set Configuration Defaults and Keep Encrypt Key Command": ("04-0A Set Configuration Defaults and Keep Encrypt Key Command", "04 0A", "56 69 56 4F 74 65 63 68 32 00 04 0A 00 00 D7 69"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "Enable Data Encryption  (C7-36)": ("Enable Data Encryption (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Dis-able Data Encryption (C7-36)": ("Dis-able Data Encryption (C7-36)", "C7 36 00", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 00 A7 0F"),
    "Erase All Key (83-00)": ("Erase All Key (83-00)", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext Key - command 1 (80-00)": ("Load Plaintext Key - command 1 (80-00)", "80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 1C 0E"),
    "Load Plaintext Key - command 2  (80-00)": ("Load Plaintext Key - command 2 (80-00)", "80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 86 AC"),
    "Load Encrypted KPK (80-01)": ("Load Encrypted KPK (80-01)", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33 6A 0A"),
    "Vivopay Load Admin Key": ("Vivopay Load Admin Key", "81 00 02 41 30 31 31 32 50 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 37 34 46 44 30 38 30 31 33 34 33 36 45 32 31 45 32 31 46 32 46 31 33 35 38 46 39 41 43 30 36 44 41 31 31 34 43 44 44 46 31 32 32 37 31 37 33 41 37 33 44 31 34 38 41 39 38 42 42 41 31 43 38 34 33 37 31 39 34 41 46 41", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 02 41 30 31 31 32 50 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 37 34 46 44 30 38 30 31 33 34 33 36 45 32 31 45 32 31 46 32 46 31 33 35 38 46 39 41 43 30 36 44 41 31 31 34 43 44 44 46 31 32 32 37 31 37 33 41 37 33 44 31 34 38 41 39 38 42 42 41 31 43 38 34 33 37 31 39 34 41 46 41 2E 2C"),
    "Enter DUKPT Key (81-00)": ("Enter DUKPT Key (81-00)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46 60 FB"),
    "04-00 9F02 = 999999": ("04-00 9F02 = 999999", "04 00 9F 02 06 00 00 00 99 99 99", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 02 06 00 00 00 99 99 99 00 00"),
    "Check DUKPT Key  Type (81-02)": ("Check DUKPT Key Type (81-02)", "81 02", "56 69 56 4F 74 65 63 68 32 00 81 02 00 00 A1 0B"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 5B C6"),
    "12-01 Get Serial Number": ("12-01 Get Serial Number", "12 01", "56 69 56 4F 74 65 63 68 32 00 12 01 00 00 18 A5"),
    "03-02 Get Params": ("03-02 Get Params", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "C7-A3 (KeySlot 00)": ("C7-A3 (KeySlot 00)", "C7 A3 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 00 B1 A5"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "c7-a3 = TDES, TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00 2E 90",
    "c7-a3 = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "12 0B": "56 69 56 4F 74 65 63 68 32 00 12 0B 00 00 62 D9",
    "12 00": "56 69 56 4F 74 65 63 68 32 00 12 00 00 00",
    "c7-2f 01 data": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "81-02 01 data": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 01 FF FF 01 FF FF FF FF FF FF",
    "c7-33 tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-33 aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "c7-37 disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "c7-37 enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "12-01 ok resp": "56 69 56 4F 74 65 63 68 32 00 12 00",
    "03-02 ok resp": "56 69 56 4F 74 65 63 68 32 00 03 00",
    "Tag 9F02": "9F 02 06 00 00 00 00 00 01",
}
RX_ORDER = ["c7-a3 = TDES, TDES", "c7-a3 = AES", "C7-37 resp", "81 00", "04-xx ok resp", "83-00 ok resp", "80-xx ok resp", "81-xx ok resp", "C7-xx ok resp", "12 0B", "12 00", "c7-2f 01 data", "81-02 01 data", "c7-33 tdes", "c7-33 aes", "c7-37 disable", "c7-37 enable", "12-01 ok resp", "03-02 ok resp", "Tag 9F02"]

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
#  Converted from EGN27.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EGN27"
countf = EMPTY
i = EMPTY
keytypecheck = EMPTY
r = []
readercheck = EMPTY
t = EMPTY
r = vb_dim(5)

def countfail():
    global countf, i
    i = 0
    _t1_end = vb_num(5)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(r[vb_int(i)], 0):
            countf = vb_add(countf, 1)
        i = vb_num(i) + _t1_step

def erase():
    global result
    if vb_ne(result, 0):
        pause(1000)
        reset()
        log("\r\n")
        log("--- 04-0A Set Configuration Defaults and Keep Encrypt Key Command")
        send("04-0A Set Configuration Defaults and Keep Encrypt Key Command", tmo=10000)
        result = wait("04-xx ok resp", 1, 10000)
        pause(15000)

def loadadmindatakey():
    global result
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
            if vb_eq(t, "T"):
                log("--- 0-use TDES to encrypt (C7-32)")
                send("0-use TDES to encrypt (C7-32)", tmo=2000)
                result = wait("C7-xx ok resp", 1, 2000)
            elif vb_eq(t, "A"):
                log("--- 1-use AES to encrypt (C7-32)")
                send("1-use AES to encrypt (C7-32)", tmo=2000)
                result = wait("C7-xx ok resp", 1, 2000)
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
            log("--- Loading Admin DUKPT Key")
            send("Vivopay Load Admin Key", tmo=2000)
            result = wait("81 00", 1, 2000)
            pause(300)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN27")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Does reader DEFAULT has data key & encryption on?", 4)
    if vb_eq(readercheck, 6):
        keytypecheck = inputbox(cat("Which data key types does reader support?", "\r\n", "1) TDES", "\r\n", "2) AES"), 4, "2")
    if vb_eq(readercheck, 7):
        if vb_ne(result, 0):
            reset()
            log("--- Get Data Encryption (C7-37) = 00")
            send("Get Data Encryption (C7-37)", tmo=1500)
            result = wait("c7-37 disable", 1, 1500)
            if vb_eq(result, 0):
                log(cat("\r\n", "\r\n", "Please erase all keys & disable encryption first..."))
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get account DUKPT encryption type (C7-33) = defailt, TDES")
            send("Get account DUKPT encryption type (C7-33)", tmo=500)
            result = wait("c7-33 tdes", 1, 500)
            if vb_eq(result, 0):
                reset()
                log("\r\n")
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)", tmo=2000)
                result = wait("c7-a3 = TDES, TDES", 1, 2000)
            if vb_eq(result, 0):
                log(cat("\r\n", "\r\n", "Please set data key type as TDES first..."))
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number", tmo=1500)
            result = wait("12-01 ok resp", 1, 1500)
            pause(500)
            if vb_eq(result, 0):
                log(cat("\r\n", "\r\n", "Please set SN in reader first..."))
        if vb_ne(readerType, "NEO2"):
            t = "T"
            loadadmindatakey()
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999", tmo=5000)
            result = wait("04-xx ok resp", 1, 5000)
        erase()
        if vb_ne(readerType, "NEO2"):
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key  Type (81-02)", tmo=5000)
                result = wait("81-02 01 data", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get account DUKPT encryption type (C7-33) = TDES")
            send("Get account DUKPT encryption type (C7-33)", tmo=200)
            result = wait("c7-33 tdes", 1, 200)
            if vb_eq(result, 0):
                reset()
                log("\r\n")
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)", tmo=2000)
                result = wait("c7-a3 = TDES, TDES", 1, 2000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get Data Encryption (C7-37) = 00")
            send("Get Data Encryption (C7-37)", tmo=5000)
            result = wait("c7-37 disable", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number", tmo=5000)
            result = wait("12-01 ok resp", 1, 5000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params", tmo=10000)
            pause(1000)
            result = wait("Tag 9F02", 1, 10000)
        if vb_ne(readerType, "NEO2"):
            t = "A"
            loadadmindatakey()
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 04-00 9F02 = 999999")
                send("04-00 9F02 = 999999", tmo=5000)
                result = wait("04-xx ok resp", 1, 5000)
            erase()
            if vb_ne(readerType, "NEO2"):
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- Check DUKPT Key  Type (81-02) = existent")
                    send("Check DUKPT Key  Type (81-02)", tmo=5000)
                    result = wait("81-02 01 data", 1, 5000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Get account DUKPT encryption type (C7-33) = AES")
                send("Get account DUKPT encryption type (C7-33)", tmo=5000)
                result = wait("c7-33 aes", 1, 5000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Get Data Encryption (C7-37) = 00")
                send("Get Data Encryption (C7-37)", tmo=5000)
                result = wait("c7-37 disable", 1, 5000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 12-01 Get Serial Number = existent")
                send("12-01 Get Serial Number", tmo=5000)
                result = wait("12-01 ok resp", 1, 5000)
                pause(500)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 03-02 Get Params = reset to default")
                send("03-02 Get Params", tmo=10000)
                pause(1000)
                result = wait("Tag 9F02", 1, 10000)
    if truthy(vb_or(vb_eq(readercheck, 7), vb_eq(keytypecheck, 1))):
        if vb_ne(result, 0):
            if truthy(vb_or(vb_ne(readerType, "NEO2"), vb_eq(readercheck, 7))):
                if vb_ne(readerType, "NEO2"):
                    t = "T"
                    loadadmindatakey()
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- Enable Data Encryption  (C7-36)")
                    send("Enable Data Encryption  (C7-36)", tmo=1500)
                    result = wait("C7-xx ok resp", 1, 1500)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Get Data Encryption (C7-37) = 03")
                send("Get Data Encryption (C7-37)", tmo=1500)
                result = wait("c7-37 enable", 1, 1500)
                if vb_eq(result, 0):
                    log(cat("\r\n", "\r\n", "Please load all keys (admin, data, ...etc.) & enable encryption (03) first..."))
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get account DUKPT encryption type (C7-33) = TDES")
            send("Get account DUKPT encryption type (C7-33)", tmo=3000)
            result = wait("c7-33 tdes", 1, 3000)
            if vb_eq(result, 0):
                reset()
                log("\r\n")
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)", tmo=2000)
                result = wait("c7-a3 = TDES, TDES", 1, 2000)
            if vb_eq(result, 0):
                log(cat("\r\n", "\r\n", "Please set data key type as TDES first..."))
        if vb_eq(readercheck, 6):
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 12-01 Get Serial Number = existent")
                send("12-01 Get Serial Number", tmo=1500)
                result = wait("12-01 ok resp", 1, 1500)
                pause(500)
                if vb_eq(result, 0):
                    log(cat("\r\n", "\r\n", "Please set SN in reader first..."))
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 04-00 9F02 = 999999")
            send("04-00 9F02 = 999999", tmo=5000)
            result = wait("04-xx ok resp", 1, 5000)
        erase()
        if vb_ne(readerType, "NEO2"):
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Check DUKPT Key  Type (81-02) = existent")
                send("Check DUKPT Key  Type (81-02)", tmo=5000)
                result = wait("81-02 01 data", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get account DUKPT encryption type (C7-33) = TDES")
            send("Get account DUKPT encryption type (C7-33)", tmo=3000)
            result = wait("c7-33 tdes", 1, 3000)
            if vb_eq(result, 0):
                reset()
                log("\r\n")
                log("--- C7-A3 (KeySlot 00)")
                send("C7-A3 (KeySlot 00)", tmo=2000)
                result = wait("c7-a3 = TDES, TDES", 1, 2000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get Data Encryption (C7-37) = 03")
            send("Get Data Encryption (C7-37)", tmo=5000)
            result = wait("c7-37 enable", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 12-01 Get Serial Number = existent")
            send("12-01 Get Serial Number", tmo=5000)
            result = wait("12-01 ok resp", 1, 5000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 03-02 Get Params = reset to default")
            send("03-02 Get Params", tmo=10000)
            pause(1000)
            result = wait("Tag 9F02", 1, 10000)
    if truthy(vb_or(vb_eq(readercheck, 7), vb_eq(keytypecheck, 2))):
        if truthy(vb_and(vb_eq(readercheck, 7), vb_eq(readerType, "NEO2"))):
            pass
        else:
            if vb_ne(readerType, "NEO2"):
                t = "A"
                loadadmindatakey()
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 04-00 9F02 = 999999")
                send("04-00 9F02 = 999999", tmo=5000)
                result = wait("04-xx ok resp", 1, 5000)
            erase()
            if vb_ne(readerType, "NEO2"):
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- Check DUKPT Key  Type (81-02) = existent")
                    send("Check DUKPT Key  Type (81-02)", tmo=5000)
                    result = wait("81-02 01 data", 1, 5000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Get account DUKPT encryption type (C7-33) = AES")
                send("Get account DUKPT encryption type (C7-33)", tmo=2000)
                result = wait("c7-33 aes", 1, 2000)
                if vb_eq(result, 0):
                    reset()
                    log("\r\n")
                    log("--- C7-A3 (KeySlot 00)")
                    send("C7-A3 (KeySlot 00)", tmo=2000)
                    result = wait("c7-a3 = AES", 1, 2000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Get Data Encryption (C7-37) = 03")
                send("Get Data Encryption (C7-37)", tmo=5000)
                result = wait("c7-37 enable", 1, 5000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 12-01 Get Serial Number = existent")
                send("12-01 Get Serial Number", tmo=5000)
                result = wait("12-01 ok resp", 1, 5000)
                pause(500)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 03-02 Get Params = reset to default")
                send("03-02 Get Params", tmo=10000)
                pause(1000)
                result = wait("Tag 9F02", 1, 10000)
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
