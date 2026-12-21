import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EGN42-4-1.txt, command body, original frame)
SEQ = {
    "C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 00)": ("C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 00)", "C7 A2 01 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 C7 A2 00 08 01 00 00 00 00 00 00 00 97 11"),
    "C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 3)": ("C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 3)", "C7 A2 01 03 01 02 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 C7 A2 00 08 01 03 01 02 00 00 00 00 00 00"),
    "C7-A3 Get DEK Attribution Based on KeySlot 00": ("C7-A3 Get DEK Attribution Based on KeySlot 00", "C7 A3 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 00 B1 A5"),
    "C7-A3 Get DEK Attribution Based on KeySlot 01": ("C7-A3 Get DEK Attribution Based on KeySlot 01", "C7 A3 01 01", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 01 00 00"),
    "C7-A3 Get DEK Attribution Based on KeySlot 02": ("C7-A3 Get DEK Attribution Based on KeySlot 02", "C7 A3 01 02", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 02 00 00"),
    "C7-A3 Get DEK Attribution Based on KeySlot 03": ("C7-A3 Get DEK Attribution Based on KeySlot 03", "C7 A3 01 03", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 03 D2 95"),
    "02-40 w/o DFEC0D (DEK Keyslot Selection)": ("02-40 w/o DFEC0D (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 93 17"),
    "02-40 w/ DFEC0D = 00 (DEK Keyslot Selection)": ("02-40 w/ DFEC0D = 00 (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 00 00 00"),
    "02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)": ("02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 01 00 00"),
    "02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)": ("02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 02 00 00"),
    "02-40 w/ DFEC0D = 03 (DEK Keyslot Selection)": ("02-40 w/ DFEC0D = 03 (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 03 00 00"),
    "02-40 w/ DFEC0D = 05 (DEK Keyslot Selection)": ("02-40 w/ DFEC0D = 05 (DEK Keyslot Selection)", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 05", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 05 00 00"),
    "C7-A5 Get KeySlot for PEK/ DEK": ("C7-A5 Get KeySlot for PEK/ DEK", "C7 A5", "56 69 56 4F 74 65 63 68 32 00 C7 A5 00 00 02 D0"),
    "C7-A4 Set DEK KeySlot = 00, and Enable Default": ("C7-A4 Set DEK KeySlot = 00, and Enable Default", "C7 A4 00 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 00 00 00"),
    "C7-A4 Set DEK KeySlot = 01, and Enable Default": ("C7-A4 Set DEK KeySlot = 01, and Enable Default", "C7 A4 00 01 01", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 01 00 00"),
    "C7-A4 Set DEK KeySlot = 02, and Enable Default": ("C7-A4 Set DEK KeySlot = 02, and Enable Default", "C7 A4 00 01 02", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 02 00 00"),
    "C7-A4 Set DEK KeySlot = 03, and Enable Default": ("C7-A4 Set DEK KeySlot = 03, and Enable Default", "C7 A4 00 01 03", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 03 00 00"),
    "C7-A4 Set DEK KeySlot = 08, and Enable Default": ("C7-A4 Set DEK KeySlot = 08, and Enable Default", "C7 A4 00 01 08", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 08 00 00"),
    "C7-A4 Set DEK KeySlot = FE: Restore Enable Default": ("C7-A4 Set DEK KeySlot = FE - Restore Enable Default", "C7 A4 00 01 FE", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 FE 00 00"),
    "81-0C Retrieve Key Info": ("81-0C Retrieve Key Info", "81 0C", "56 69 56 4F 74 65 63 68 32 00 81 0C 00 00 0A BA"),
    "step 1: C7-A4 Set DEK KeySlot = FF: Disable Default": ("step 1 - C7-A4 Set DEK KeySlot = FF - Disable Default", "C7 A4 00 01 FF", "56 69 56 4F 74 65 63 68 32 00 C7 A4 00 03 00 01 FF 00 00"),
    "step 2: C7-A9 Reset all Links between RID and all DEKs": ("step 2 - C7-A9 Reset all Links between RID and all DEKs", "C7 A9 02 00 00", "56 69 56 4F 74 65 63 68 32 00 C7 A9 00 03 02 00 00 00 00"),
    "step 3: C7-AA Set Slot 00 DEK to RID Link (VISA, MC, eFTPOS)": ("step 3 - C7-AA Set Slot 00 DEK to RID Link (VISA, MC, eFTPOS)", "C7 AA 02 00 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", "56 69 56 4F 74 65 63 68 32 00 C7 AA 00 12 02 00 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84 00 00"),
    "step 4: C7-AA Set Slot 02 DEK to RID Link (AMEX)": ("step 4 - C7-AA Set Slot 02 DEK to RID Link (AMEX)", "C7 AA 02 02 01 A0 00 00 00 25", "56 69 56 4F 74 65 63 68 32 00 C7 AA 00 08 02 02 01 A0 00 00 00 25 00 00"),
    "step 3: C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)": ("step 3 - C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)", "C7 AA 02 01 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", "56 69 56 4F 74 65 63 68 32 00 C7 AA 00 12 02 01 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84 00 00"),
    "step 4: C7-AA Set Slot 03 DEK to RID Link (AMEX)": ("step 4 - C7-AA Set Slot 03 DEK to RID Link (AMEX)", "C7 AA 02 03 01 A0 00 00 00 25", "56 69 56 4F 74 65 63 68 32 00 C7 AA 00 08 02 03 01 A0 00 00 00 25 00 00"),
    "C7-A9 Reset Links between RID and Slot 00 DEK": ("C7-A9 Reset Links between RID and Slot 00 DEK", "C7 A9 02 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 A9 00 03 02 01 00 00 00"),
    "C7-A9 Reset Links between RID and Slot 02 DEK": ("C7-A9 Reset Links between RID and Slot 02 DEK", "C7 A9 02 01 02", "56 69 56 4F 74 65 63 68 32 00 C7 A9 00 03 02 01 02 00 00"),
    "C7-AB Get Slot 00 DEK to RID Link": ("C7-AB Get Slot 00 DEK to RID Link", "C7 AB 02 00", "56 69 56 4F 74 65 63 68 32 00 C7 AB 00 02 02 00 00 00"),
    "C7-AB Get Slot 02 DEK to RID Link": ("C7-AB Get Slot 02 DEK to RID Link", "C7 AB 02 02", "56 69 56 4F 74 65 63 68 32 00 C7 AB 00 02 02 02 00 00"),
    "step 3: C7-AA Set Slot 05 DEK to RID Link (VISA, MC, eFTPOS)": ("step 3 - C7-AA Set Slot 05 DEK to RID Link (VISA, MC, eFTPOS)", "C7 AA 02 05 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", "56 69 56 4F 74 65 63 68 32 00 C7 AA 00 12 02 05 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "data key in slot 00": "02 00 00",
    "data key in slot 03": "02 00 03",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 9D": "56 69 56 4F 74 65 63 68 32 00 02 9D 00 00",
    "02 90": "56 69 56 4F 74 65 63 68 32 00 02 90 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 00": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
    "KSN 10": "DF EE 12 0A",
    "KSN 12": "DF EE 12 0C",
    "DFEE26 = TDES DUKPT DEK: TDES": "DF EE 26 02 ?? 00",
    "DFEE26 = AES DUKPT DEK: AES-128": "DF EE 26 02 ?? 01",
    "KSN 1": "11 11 11 11 11 11 11",
    "KSN 2": "22 22 22 22 22 22 22",
    "KSN 3": "33 33 33 33 33 33 33",
    "mask": "2A 2A 2A 2A 2A",
}
RX_ORDER = ["data key in slot 00", "data key in slot 03", "C7 00", "02 9D", "02 90", "02 23", "02 00", "tdes", "aes", "KSN 10", "KSN 12", "DFEE26 = TDES DUKPT DEK: TDES", "DFEE26 = AES DUKPT DEK: AES-128", "KSN 1", "KSN 2", "KSN 3", "mask"]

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
#  Converted from EGN42-4-1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EGN42-4-1"
countf = EMPTY
i = EMPTY
keycheck = EMPTY
r = []
readercheck = EMPTY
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN42-4-1")
try:
    keycheck = msgbox("KeySlot 0~3 have DEK? (1~3 KSN = 1111111111111111, 2222222222222222, 3333333333333333)", 4)
    readercheck = msgbox("This is NSRED reader?", 4)
    if vb_eq(keycheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- step 2: C7-A9 Reset all Links between RID and all DEKs")
            send("step 2: C7-A9 Reset all Links between RID and all DEKs", tmo=2000)
            result = wait("C7 00", 1, 2000)
            pause(200)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- step 3: C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)")
            send("step 3: C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)", tmo=2000)
            result = wait("C7 00", 1, 2000)
            pause(200)
        i = 1
        _t1_end = vb_num(2)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            if vb_eq(i, 1):
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- C7-A4 Set DEK KeySlot = 03, and Enable Default")
                    send("C7-A4 Set DEK KeySlot = 03, and Enable Default", tmo=2000)
                    result = wait("C7 00", 1, 2000)
                    pause(200)
            if vb_eq(i, 2):
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- C7-A4 Set DEK KeySlot = 08, and Enable Default")
                    send("C7-A4 Set DEK KeySlot = 08, and Enable Default", tmo=2000)
                    result = wait("C7 00", 1, 2000)
                    pause(200)
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe bank card", 0)
                reset()
                log("\r\n")
                log("--- 02-40 w/o DFEC0D (DEK Keyslot Selection)")
                send("02-40 w/o DFEC0D (DEK Keyslot Selection)", tmo=10000)
                if vb_eq(i, 1):
                    result = wait("02 00", 1, 10000)
                    if vb_ne(result, 0):
                        result = wait("KSN 3", 1, 2000)
                    pause(500)
                if vb_eq(i, 2):
                    if vb_eq(readercheck, 6):
                        result = wait("02 90", 1, 2000)
                        if vb_eq(result, 0):
                            result = wait("02 00", 1, 2000)
                            if vb_ne(result, 0):
                                result = wait("mask", 1, 1000)
                                ReverseResult(result)
                    else:
                        result = wait("02 90", 1, 2000)
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe bank card", 0)
                reset()
                log("\r\n")
                log("--- 02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)")
                send("02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)", tmo=10000)
                if vb_eq(i, 1):
                    result = wait("02 00", 1, 10000)
                    if vb_ne(result, 0):
                        result = wait("KSN 3", 1, 2000)
                    pause(500)
                if vb_eq(i, 2):
                    if vb_eq(readercheck, 6):
                        result = wait("02 90", 1, 2000)
                        if vb_eq(result, 0):
                            result = wait("02 00", 1, 2000)
                            if vb_ne(result, 0):
                                result = wait("mask", 1, 1000)
                                ReverseResult(result)
                    else:
                        result = wait("02 90", 1, 2000)
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe bank card", 0)
                reset()
                log("\r\n")
                log("--- 02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)")
                send("02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)", tmo=10000)
                if vb_eq(i, 1):
                    result = wait("02 00", 1, 10000)
                    if vb_ne(result, 0):
                        result = wait("KSN 3", 1, 2000)
                    pause(500)
                if vb_eq(i, 2):
                    if vb_eq(readercheck, 6):
                        result = wait("02 90", 1, 2000)
                        if vb_eq(result, 0):
                            result = wait("02 00", 1, 2000)
                            if vb_ne(result, 0):
                                result = wait("mask", 1, 1000)
                                ReverseResult(result)
                    else:
                        result = wait("02 90", 1, 2000)
            i = vb_num(i) + _t1_step
        reset()
        log("\r\n")
        log("--- step 2: C7-A9 Reset all Links between RID and all DEKs")
        send("step 2: C7-A9 Reset all Links between RID and all DEKs")
        pause(200)
        reset()
        log("\r\n")
        log("--- C7-A4 Set DEK KeySlot = 00, and Enable Default")
        send("C7-A4 Set DEK KeySlot = 00, and Enable Default")
        pause(200)
    else:
        log("Pls let reader to load DEK in KeySlot 0~3 (1~3 KSN = 1111111111111111, 2222222222222222, 3333333333333333), and then restart testing.")
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
