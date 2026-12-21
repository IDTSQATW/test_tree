import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in USAT017-2.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "04-0A": ("04-0A", "04 0A", "56 69 56 4F 74 65 63 68 32 00 04 0A 00 00 D7 69"),
    "04-09": ("04-09", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Poll on demand": ("Poll on demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Auto poll": ("Auto poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Burst OFF mode": ("Burst OFF mode", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst OFF mode (NEO2)": ("Burst OFF mode (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "02-01": ("02-01", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 1A 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01 F4 93"),
    "02-40": ("02-40", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1F 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 7A 01 01 DF EF 37 01 02 00 00"),
    "03-00": ("03-00", "03 00", "56 69 56 4F 74 65 63 68 32 00 03 00 00 00 3B FF"),
    "03-40": ("03-40", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "05-01 cancel trancation": ("05-01 cancel trancation", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "03-02": ("03-02", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "04-00 w/ DFEF7A = 00": ("04-00 w/ DFEF7A = 00", "04 00 DF EF 7A 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EF 7A 01 00 14 B4"),
    "04-00 w/ DFEF7A = 01": ("04-00 w/ DFEF7A = 01", "04 00 DF EF 7A 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EF 7A 01 01 35 A4"),
    "C7-36 = 03": ("C7-36 = 03", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 9C 1B"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 30 E6"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43 B8 FE"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46 76 88"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E7 6F"),
    "02-01 VAS Only": ("02-01 VAS Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01 08 09"),
    "02-40 VAS Only": ("02-40 VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 33 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF EF 7A 01 01 DF EF 37 01 02 00 00"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 5B C6"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type 01": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "get dukpt type 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "03 00": "56 69 56 4F 74 65 63 68 32 00 03 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "DFEF7B": "DF EF 7B",
    "DFEF7B = 00": "DF EF 7B 01 00",
    "DFEF7B = 01": "DF EF 7B 01 01",
    "DFEF7A": "DF EF 7A",
    "DFEF7A = 00": "DF EF 7A 01 00",
    "DFEF7A = 01": "DF EF 7A 01 01",
}
RX_ORDER = ["erase key ok", "set dukpt type", "get dukpt type 01", "get dukpt type 00", "enc on", "load kpk ok", "dukpt ok", "02 08", "C7 00", "C7-37 resp", "04 00", "03 00", "01 00", "DFEF7B", "DFEF7B = 00", "DFEF7B = 01", "DFEF7A", "DFEF7A = 00", "DFEF7A = 01"]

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
#  Converted from USAT017-2.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "USAT017-2"
a = EMPTY
at = EMPTY
cardtype = EMPTY
enccheck = EMPTY
fail_reasons = []   # why the test failed, shown in red at the end
encstatus = EMPTY
pollmode = EMPTY
resultignore = EMPTY

def precondition():
    global result
    reset()
    log("Erase All Keys...")
    send("Erase All Keys", tmo=2000)
    result = wait("erase key ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        pass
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

def yes7A():
    global a, at, cardtype, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on demand")
        send("Poll on demand", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-00 w/ DFEF7A = 00 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 00", tmo=3000)
        result = wait("04 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        a = 1
        _t1_end = vb_num(6)
        _t1_step = vb_num(1)
        while (vb_num(a) <= _t1_end) if _t1_step >= 0 else (vb_num(a) >= _t1_end):
            if vb_eq(encstatus, 1):
                if vb_le(a, 2):
                    a = 3
                if vb_eq(a, 5):
                    a = 6
            if vb_le(a, 2):
                at = "02-01"
            if vb_gt(a, 2):
                at = "02-40"
            if vb_eq(a, 5):
                at = "02-01 VAS Only"
            if vb_eq(a, 6):
                at = "02-40 VAS Only"
            if truthy(vb_or(vb_eq(a, 1), vb_eq(a, 3))):
                cardtype = "tap iPhone (ApplePay)"
            if truthy(vb_or(vb_eq(a, 2), vb_eq(a, 4))):
                cardtype = "tap MChip card"
            if truthy(vb_or(vb_eq(a, 5), vb_eq(a, 6))):
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"
            if vb_ne(result, 0):
                msgbox(cat("Click OK --> ", cardtype), 0)
                reset()
                log("\r\n")
                log(cat("--- ", at, " (", cardtype, ")"))
                send(at, tmo=30000)
                pause(1000)
                if truthy(vb_or(vb_or(vb_or(vb_eq(a, 1), vb_eq(a, 3)), vb_eq(a, 5)), vb_eq(a, 6))):
                    result = wait("DFEF7B = 01", 1, 30000)
                else:
                    result = wait("DFEF7B = 00", 1, 30000)
                pause(1000)
            a = vb_num(a) + _t1_step
    if vb_eq(pollmode, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Auto poll")
            send("Auto poll", tmo=3000)
            result = wait("01 00", 1, 3000)
            pause(1000)
        if vb_ne(result, 0):
            a = 1
            _t2_end = vb_num(4)
            _t2_step = vb_num(1)
            while (vb_num(a) <= _t2_end) if _t2_step >= 0 else (vb_num(a) >= _t2_end):
                if vb_eq(encstatus, 1):
                    if vb_le(a, 2):
                        a = 3
                if vb_le(a, 2):
                    at = "03-00"
                if vb_gt(a, 2):
                    at = "03-40"
                if truthy(vb_or(vb_eq(a, 1), vb_eq(a, 3))):
                    cardtype = "Tap iPhone (ApplePay)"
                if truthy(vb_or(vb_eq(a, 2), vb_eq(a, 4))):
                    cardtype = "Tap MChip card"
                if vb_ne(result, 0):
                    msgbox(cat(cardtype, " --> Click OK"), 0)
                    reset()
                    log("\r\n")
                    log(cat("--- ", at, " (", cardtype, ")"))
                    send(at, tmo=2000)
                    pause(1000)
                    result = wait("DFEF7B", 1, 2000)
                    ReverseResult(result)
                a = vb_num(a) + _t2_step
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on demand")
        send("Poll on demand", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-00 w/ DFEF7A = 01 >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        send("04-00 w/ DFEF7A = 01", tmo=3000)
        result = wait("04 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        a = 1
        _t3_end = vb_num(6)
        _t3_step = vb_num(1)
        while (vb_num(a) <= _t3_end) if _t3_step >= 0 else (vb_num(a) >= _t3_end):
            if vb_eq(encstatus, 1):
                if vb_le(a, 2):
                    a = 3
                if vb_eq(a, 5):
                    a = 6
            if vb_le(a, 2):
                at = "02-01"
            if vb_gt(a, 2):
                at = "02-40"
            if vb_eq(a, 5):
                at = "02-01 VAS Only"
            if vb_eq(a, 6):
                at = "02-40 VAS Only"
            if truthy(vb_or(vb_eq(a, 1), vb_eq(a, 3))):
                cardtype = "tap iPhone (ApplePay)"
            if truthy(vb_or(vb_eq(a, 2), vb_eq(a, 4))):
                cardtype = "tap MChip card"
            if truthy(vb_or(vb_eq(a, 5), vb_eq(a, 6))):
                cardtype = "tap iPhone (AppleVAS -- Panera Bread card)"
            if vb_ne(result, 0):
                msgbox(cat("Click OK --> ", cardtype), 0)
                reset()
                log("\r\n")
                log(cat("--- ", at, " (", cardtype, ")"))
                send(at, tmo=30000)
                pause(1000)
                if truthy(vb_or(vb_or(vb_or(vb_eq(a, 1), vb_eq(a, 3)), vb_eq(a, 5)), vb_eq(a, 6))):
                    result = wait("DFEF7B = 01", 1, 30000)
                else:
                    result = wait("DFEF7B = 00", 1, 30000)
                pause(1000)
            a = vb_num(a) + _t3_step
    if vb_eq(pollmode, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Auto poll")
            send("Auto poll", tmo=3000)
            result = wait("01 00", 1, 3000)
            pause(1000)
        if vb_ne(result, 0):
            a = 1
            _t4_end = vb_num(4)
            _t4_step = vb_num(1)
            while (vb_num(a) <= _t4_end) if _t4_step >= 0 else (vb_num(a) >= _t4_end):
                if vb_eq(encstatus, 1):
                    if vb_le(a, 2):
                        a = 3
                if vb_le(a, 2):
                    at = "03-00"
                if vb_gt(a, 2):
                    at = "03-40"
                if truthy(vb_or(vb_eq(a, 1), vb_eq(a, 3))):
                    cardtype = "Tap iPhone (ApplePay)"
                if truthy(vb_or(vb_eq(a, 2), vb_eq(a, 4))):
                    cardtype = "Tap MChip card"
                if vb_ne(result, 0):
                    msgbox(cat(cardtype, " --> Click OK"), 0)
                    reset()
                    log("\r\n")
                    log(cat("--- ", at, " (", cardtype, ")"))
                    send(at, tmo=2000)
                    pause(1000)
                    if truthy(vb_or(vb_eq(a, 1), vb_eq(a, 3))):
                        result = wait("DFEF7B = 01", 1, 2000)
                    else:
                        result = wait("DFEF7B = 00", 1, 2000)
                    pause(1000)
                a = vb_num(a) + _t4_step

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT017-2")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    pollmode = msgbox("Does the project support auto poll mode?", 4)
    if vb_ne(readerType, "NEO2"):
        send("04-F0", tmo=3000)
        result = wait("04 00", 1, 3000)
        pause(15000)
    else:
        send("04-0A")
        pause(15000)
        enccheck = msgbox("Does reader has data key?", 4)
        if vb_eq(enccheck, 7):
            result = 0
            fail_reasons.append("The test needs a reader with a data key: load the data key and run the test again")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
        send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", tmo=3000)
        result = wait("04 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst OFF mode")
        if vb_ne(readerType, "NEO2"):
            send("Burst OFF mode")
        else:
            send("Burst OFF mode (NEO2)", tmo=3000)
        result = wait("04 00", 1, 3000)
    if vb_ne(readerType, "NEO2"):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- C7-36 = 03")
            send("C7-36 = 03", tmo=3000)
            result = wait("C7 00", 1, 3000)
            pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", tmo=3000)
        result = wait("C7-37 resp", 1, 3000)
        if vb_eq(result, 0):
            _b = _bytes(_last["rsp"][0]) if _last["rsp"] else []
            _got = _b[14] if len(_b) > 14 else "no response"
            fail_reasons.append("Reader data encryption is not ON: Get Data Encryption (C7-37) returned " + _got + ", expected 03. Turn data encryption ON and run the test again")
        pause(500)
    if vb_ne(readerType, "NEO2"):
        if vb_ne(result, 0):
            encstatus = 1
            log(cat("\r\n", "------------------------------------------------------------Enc ON w/ key (TDES), DFEF7A = 00/ 01"))
            precondition()
            if vb_ne(result, 0):
                loadkey_D()
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 0-use TDES to encrypt (C7-32)")
            send("0-use TDES to encrypt (C7-32)", tmo=3000)
            result = wait("C7 00", 1, 3000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get account DUKPT encryption type (C7-33)")
            send("Get account DUKPT encryption type (C7-33)", tmo=3000)
            result = wait("get dukpt type 00", 1, 3000)
            pause(500)
        yes7A()
    if vb_ne(result, 0):
        encstatus = 1
        log(cat("\r\n", "------------------------------------------------------------Enc ON w/ key (AES), DFEF7A = 00/ 01"))
        if vb_ne(readerType, "NEO2"):
            reset()
            log("\r\n")
            log("--- 1-use AES to encrypt (C7-32)")
            send("1-use AES to encrypt (C7-32)", tmo=3000)
            result = wait("C7 00", 1, 3000)
            pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get account DUKPT encryption type (C7-33)")
        send("Get account DUKPT encryption type (C7-33)", tmo=1500)
        resultignore = wait("get dukpt type 01", 1, 1500)
        pause(500)
    yes7A()
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
# Reason of the failure, so the operator knows what to fix before running again
for _r in fail_reasons:
    DL.SetWindowText("Red", "***** FAIL reason: " + _r)
summary()
