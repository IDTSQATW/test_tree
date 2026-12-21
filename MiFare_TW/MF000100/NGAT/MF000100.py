import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# 2C-02 (Poll For Token) response time limit. Spec: "If you get 131 ms around with 2C-02,
# that is supposed to be expected." (Docklight used 125 ms)
POLL_2C02_LIMIT_MS = 131
# Docklight send sequences:  name -> (TID in MF000100.txt, command body, original frame)
SEQ = {
    "PT Start": ("PT Start", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Antenna Enable": ("Antenna Enable", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "Poll for Token (10 sec)": ("Poll for Token (10 sec)", "2C 02 0A 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0A 00 B1 E4"),
    "Antenna Disable": ("Antenna Disable", "28 01 00", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 00 84 3E"),
    "PT Stop": ("PT Stop", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "d) PT ISO APDU - SELECT PPSE": ("d) PT ISO APDU - SELECT PPSE", "2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 14 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00 72 6F"),
    "m) MiFare Read Block 0 to 5": ("m) MiFare Read Block 0 to 5", "2C 07 34 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 34 00 B4 29"),
    "Mifare auth - Sector 0": ("Mifare auth - Sector 0", "2C 06 01 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8"),
    "Mifare Auth - Sector 1": ("Mifare Auth - Sector 1", "2C 06 04 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 04 01 FF FF FF FF FF FF 03 76"),
    "Mifare Auth - Sector 2": ("Mifare Auth - Sector 2", "2C 06 08 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 08 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 3": ("Mifare Auth - Sector 3", "2C 06 0C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 0C 01 FF FF FF FF FF FF 00 00"),
    "Mifare Auth - Sector 4": ("Mifare Auth - Sector 4", "2C 06 10 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 10 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 5": ("Mifare Auth - Sector 5", "2C 06 14 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 14 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 6": ("Mifare Auth - Sector 6", "2C 06 18 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 18 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 7": ("Mifare Auth - Sector 7", "2C 06 1C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 1C 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 8": ("Mifare Auth - Sector 8", "2C 06 20 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 20 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 9": ("Mifare Auth - Sector 9", "2C 06 24 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 24 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 10": ("Mifare Auth - Sector 10", "2C 06 28 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 28 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 11": ("Mifare Auth - Sector 11", "2C 06 2C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 2C 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 12": ("Mifare Auth - Sector 12", "2C 06 30 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 30 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 13": ("Mifare Auth - Sector 13", "2C 06 34 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 34 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 14": ("Mifare Auth - Sector 14", "2C 06 38 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 38 01 FF FF FF FF FF FF 12 C1"),
    "Mifare Auth - Sector 15": ("Mifare Auth - Sector 15", "2C 06 3C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 3C 01 FF FF FF FF FF FF 12 C1"),
    "Mifare auth - Sector (INCORRECT)": ("Mifare auth - Sector (INCORRECT)", "2C 06 01 01 AA AA AA AA AA AA", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 AA AA AA AA AA AA 00 00"),
    "m) MiFare Read Block 0 to F": ("m) MiFare Read Block 0 to F", "2C 07 7F 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 7F 00 65 1F"),
    "n) MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("n) MiFare Write Sector 0 Block 2 ('11 . . . 11')", "2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 85 70"),
    "o) MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("o) MiFare Write Sector 0 Block 2 ('00 . . . 00')", "2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 D5 76"),
    "Read 1 Block, starting Block #0": ("Read 1 Block, starting Block #0", "2C 07 31 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 00 4B DC"),
    "Read 1 Block, starting Block #1": ("Read 1 Block, starting Block #1", "2C 07 31 01", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 01 00 00"),
    "Read 1 Block, starting Block #2": ("Read 1 Block, starting Block #2", "2C 07 31 02", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 02 00 00"),
    "Read 1 Block, starting Block #3": ("Read 1 Block, starting Block #3", "2C 07 31 03", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 03 00 00"),
    "Read 1 Block, starting Block #4": ("Read 1 Block, starting Block #4", "2C 07 31 04", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 04 00 00"),
    "Read 1 Block, starting Block #5": ("Read 1 Block, starting Block #5", "2C 07 31 05", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 05 00 00"),
    "Read 1 Block, starting Block #6": ("Read 1 Block, starting Block #6", "2C 07 31 06", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 06 00 00"),
    "Read 1 Block, starting Block #7": ("Read 1 Block, starting Block #7", "2C 07 31 07", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 07 00 00"),
    "Read 1 Block, starting Block #8": ("Read 1 Block, starting Block #8", "2C 07 31 08", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 08 00 00"),
    "Read 1 Block, starting Block #9": ("Read 1 Block, starting Block #9", "2C 07 31 09", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 09 00 00"),
    "Read 1 Block, starting Block #10": ("Read 1 Block, starting Block #10", "2C 07 31 0A", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 0A 00 00"),
    "Read 1 Block, starting Block #11": ("Read 1 Block, starting Block #11", "2C 07 31 0B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 0B 00 00"),
    "Read 1 Block, starting Block #12": ("Read 1 Block, starting Block #12", "2C 07 31 0C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 0C 00 00"),
    "Read 1 Block, starting Block #13": ("Read 1 Block, starting Block #13", "2C 07 71 0D", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 0D 00 00"),
    "Read 1 Block, starting Block #14": ("Read 1 Block, starting Block #14", "2C 07 71 0E", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 0E 00 00"),
    "Read 1 Block, starting Block #15": ("Read 1 Block, starting Block #15", "2C 07 71 0F", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 0F 00 00"),
    "Read 1 Block, starting Block #16": ("Read 1 Block, starting Block #16", "2C 07 71 10", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 10 00 00"),
    "Read 1 Block, starting Block #17": ("Read 1 Block, starting Block #17", "2C 07 71 11", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 11 00 00"),
    "Read 1 Block, starting Block #18": ("Read 1 Block, starting Block #18", "2C 07 71 12", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 12 00 00"),
    "Read Block": ("Read Block", "2C 07 31 ??", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 ?? 00 00"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05",
    "MiFare Auth Sector 1": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Mifare Read Block 0-F": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 F0 E2 F4 B7 51 28 04 00 00 00 00 00 21 05 13 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 58",
    "MiFare Write Accepted": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Activate Transaction ": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "Read Block OK": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "Read Block FAILED (Failed/Nak)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
RX_ORDER = ["PT command (OK)", "Antenna Enable (OK)", "Poll for Token (OK)", "MiFare Auth Sector 1", "Mifare Read Block 0-F", "MiFare Write Accepted", "Pass Through Stop", "Activate Transaction ", "Read Block OK", "Read Block FAILED (Failed/Nak)"]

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

# TIMEOUT of each TID, copied from MF000100.txt (used when SendCommand fails)
TID_TIMEOUT = {
    'PT Start': 3000,
    'Antenna Enable': 3000,
    'Poll for Token (10 sec)': 11000,
    'Antenna Disable': 5000,
    'PT Stop': 5000,
    'd) PT ISO APDU - SELECT PPSE': 5000,
    'm) MiFare Read Block 0 to 5': 5000,
    'Mifare auth - Sector 0': 5000,
    'Mifare Auth - Sector 1': 5000,
    'Mifare Auth - Sector 2': 5000,
    'Mifare Auth - Sector 3': 5000,
    'Mifare Auth - Sector 4': 5000,
    'Mifare Auth - Sector 5': 5000,
    'Mifare Auth - Sector 6': 5000,
    'Mifare Auth - Sector 7': 5000,
    'Mifare Auth - Sector 8': 5000,
    'Mifare Auth - Sector 9': 5000,
    'Mifare Auth - Sector 10': 5000,
    'Mifare Auth - Sector 11': 5000,
    'Mifare Auth - Sector 12': 5000,
    'Mifare Auth - Sector 13': 5000,
    'Mifare Auth - Sector 14': 5000,
    'Mifare Auth - Sector 15': 5000,
    'Mifare auth - Sector (INCORRECT)': 5000,
    'm) MiFare Read Block 0 to F': 5000,
    "n) MiFare Write Sector 0 Block 2 ('11 . . . 11')": 5000,
    "o) MiFare Write Sector 0 Block 2 ('00 . . . 00')": 5000,
    'Read 1 Block, starting Block #0': 5000,
    'Read 1 Block, starting Block #1': 5000,
    'Read 1 Block, starting Block #2': 5000,
    'Read 1 Block, starting Block #3': 5000,
    'Read 1 Block, starting Block #4': 5000,
    'Read 1 Block, starting Block #5': 5000,
    'Read 1 Block, starting Block #6': 5000,
    'Read 1 Block, starting Block #7': 5000,
    'Read 1 Block, starting Block #8': 5000,
    'Read 1 Block, starting Block #9': 5000,
    'Read 1 Block, starting Block #10': 5000,
    'Read 1 Block, starting Block #11': 5000,
    'Read 1 Block, starting Block #12': 5000,
    'Read 1 Block, starting Block #13': 5000,
    'Read 1 Block, starting Block #14': 5000,
    'Read 1 Block, starting Block #15': 5000,
    'Read 1 Block, starting Block #16': 5000,
    'Read 1 Block, starting Block #17': 5000,
    'Read 1 Block, starting Block #18': 5000,
    'Read Block': 1000,
    'Raw 2C 01 00': 5000,
}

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
    used_io = (body != tmpl)
    if body != tmpl:
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        try:
            ok = DL.SendCommand(tid)
        except Exception as e:
            used_io = True
            # NGAT sometimes cannot run a TID that IS in the .txt ("not found" / null
            # reference error): send the same command directly instead
            DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "): command sent directly")
            t0 = _now_ms()
            DL.SendIOCommand("IDG", body, TID_TIMEOUT.get(tid, 5000), 1)
            ok = len(_resp_list()) > 0
    ms = _now_ms() - t0
    # Use NGAT's own TX -> RX time (the "Time Spent" in the log). The stopwatch above also
    # counts NGAT's work after the RX (logging etc., ~20 ms). 0 is a valid value: NGAT
    # prints "Time Spent:0MS" when the reply comes in < 1 ms. Keep the stopwatch value
    # only if NGAT gives no usable time.
    try:
        ns = int(DL.nSpentTime)
        if ok and not used_io and 0 <= ns <= ms:   # NGAT time is only known for SendCommand
            ms = ns
    except Exception:
        pass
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
#  Converted from MF000100.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "MF000100"
auth = EMPTY
cmd = EMPTY
Fail = EMPTY
i = EMPTY
Pass = EMPTY
POLL_LIMIT_MS = EMPTY
pollMs = EMPTY
t0 = EMPTY
t1 = EMPTY

def The_Test():
    global Fail, Pass, auth, cmd, i, result
    log("---------- READ ALL BLOCKS ----------")
    i = 0
    _t1_end = vb_num(63)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(i, 0):
            auth = 0
        if vb_eq(i, auth):
            if vb_eq(auth, 0):
                cmd = "Sector 0"
            if vb_eq(i, 4):
                cmd = "Sector 1"
            if vb_eq(i, 8):
                cmd = "Sector 2"
            if vb_eq(i, 12):
                cmd = "Sector 3"
            if vb_eq(i, 16):
                cmd = "Sector 4"
            if vb_eq(i, 20):
                cmd = "Sector 5"
            if vb_eq(i, 24):
                cmd = "Sector 6"
            if vb_eq(i, 28):
                cmd = "Sector 7"
            if vb_eq(i, 32):
                cmd = "Sector 8"
            if vb_eq(i, 36):
                cmd = "Sector 9"
            if vb_eq(i, 40):
                cmd = "Sector 10"
            if vb_eq(i, 44):
                cmd = "Sector 11"
            if vb_eq(i, 48):
                cmd = "Sector 12"
            if vb_eq(i, 52):
                cmd = "Sector 13"
            if vb_eq(i, 56):
                cmd = "Sector 14"
            if vb_eq(i, 60):
                cmd = "Sector 15"
            if vb_ne(result, 0):
                reset()
                log(cat("\r\n", "Mifare auth - ", cmd, "\r\n"))
                send(cat("Mifare auth - ", cmd), tmo=25)
                result = wait("PT command (OK)", 1, 25)
                if vb_eq(result, 0):
                    log("=> FAIL! check RX or RX respond time...")
            auth = vb_add(auth, 4)
        log(cat("\r\n", "--- Read Block #", i, " ---", "\r\n"))
        if vb_le(i, 9):
            i = cat("00", i)
        else:
            i = cat("0", i)
        log("\r\n")
        reset()
        send("Read Block", i, "D", tmo=25)
        result = wait("Read Block OK", 1, 25)
        if vb_eq(result, 0):
            log("=> FAIL! check RX or RX respond time...")
        if vb_ne(result, 0):
            Pass = vb_add(Pass, 1)
        else:
            Fail = vb_add(Fail, 1)
        i = vb_num(i) + _t1_step
    log(cat("\r\n", "PASSED = ", Pass, "\r\n", "FAILED = ", Fail))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000100")
try:
    Pass = 0
    Fail = 0
    result = 1
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(300)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "PT Start", "\r\n"))
        send("PT Start", tmo=3000)
        result = wait("PT command (OK)", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "Antenna Enable", "\r\n"))
        send("Antenna Enable", tmo=3000)
        result = wait("Antenna Enable (OK)", 1, 3000)
    POLL_LIMIT_MS = 125
    if vb_ne(result, 0):
        msgbox("Place your card on landing zone and leave it there, then press OK.", 0, "Test step")
        reset()
        log(cat("\r\n", "Poll for Token (10 sec)", "\r\n"))
        t0 = vb_timer()
        send("Poll for Token (10 sec)", tmo=10500)
        result = wait("Poll for Token (OK)", 1, 10500)
        t1 = vb_timer()
        if vb_lt(t1, t0):
            t1 = vb_add(t1, 86400)
        pollMs = vb_int((vb_num((vb_sub(t1, t0))) * vb_num(1000)))
        if vb_eq(result, 0):
            log("=> FAIL! No card response within 10 sec")
            Fail = vb_add(Fail, 1)
        elif vb_gt(pollMs, POLL_LIMIT_MS):
            log(cat("=> FAIL! Card read time = ", pollMs, " ms (limit ", POLL_LIMIT_MS, " ms)"))
            Fail = vb_add(Fail, 1)
        else:
            log(cat("=> Card read time = ", pollMs, " ms (limit ", POLL_LIMIT_MS, " ms) OK"))
    The_Test()
    if vb_ne(Fail, 0):
        result = 0
    else:
        result = 1
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(500)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
