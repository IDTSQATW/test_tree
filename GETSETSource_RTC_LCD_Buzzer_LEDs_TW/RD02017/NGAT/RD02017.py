import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in RD02017.txt, command body, original frame)
SEQ = {
    "Get Source": ("Get Source", "01 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 00 A3 F9"),
    "Set Source - RTC_None - All Internal": ("Set Source - RTC_None - All Internal", "01 05 05 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 05 05 E0 ED"),
    "Set Source - LCD_None - All Internal": ("Set Source - LCD_None - All Internal", "01 05 11 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 11 05 57 22"),
    "Set Source - Buzzer_None - All Internal": ("Set Source - Buzzer_None - All Internal", "01 05 14 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 14 05 A2 DD"),
    "Set Source - Power LED_None - All Internal": ("Set Source - Power LED_None - All Internal", "01 05 15 01", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 15 01 17 AE"),
    "Set Source - Transaction LED_None - All Internal": ("Set Source - Transaction LED_None - All Internal", "01 05 15 04", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 15 04 B2 FE"),
    "Set Source - NONE - All Not allowed": ("Set Source - NONE - All Not allowed", "01 05 25 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 25 05 06 EB"),
    "Set Source - RTC_Internal - All Internal": ("Set Source - RTC_Internal - All Internal", "01 05 15 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 15 05 93 EE"),
    "Set Source - RTC_External - All Internal": ("Set Source - RTC_External - All Internal", "01 05 25 05", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 25 05 06 EB"),
    "Set Source - RTC Internal and All external": ("Set Source - RTC Internal and All external", "01 05 1A 0A", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 1A 0A 42 0F"),
    "Set Source - RTC External and All external": ("Set Source - RTC External and All external", "01 05 2A 0A", "56 69 56 4F 74 65 63 68 32 00 01 05 00 02 2A 0A D7 0A"),
    "One beep with LED All On (01-02)": ("One beep with LED All On (01-02)", "01 02 FF 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 01 FF 01 F9 77"),
    "Double beeps with LED All Off (01-02)": ("Double beeps with LED All Off (01-02)", "01 02 FF 02 FF 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 02 FF 00 88 3E"),
    "Three beeps with LED 1 On (01-02)": ("Three beeps with LED 1 On (01-02)", "01 02 FF 03 01 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 03 01 01 57 29"),
    "Three beeps with LED 1 Off (01-02)": ("Three beeps with LED 1 Off (01-02)", "01 02 FF 03 01 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 03 01 00 76 39"),
    "Four beeps with LED 2 On (01-02)": ("Four beeps with LED 2 On (01-02)", "01 02 FF 04 02 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 04 02 01 94 F9"),
    "Four beeps with LED 2 Off (01-02)": ("Four beeps with LED 2 Off (01-02)", "01 02 FF 04 02 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 04 02 00 B5 E9"),
    "One 200ms beep with LED 3 On (01-02)": ("One 200ms beep with LED 3 On (01-02)", "01 02 FF 05 03 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 05 03 01 95 FD"),
    "One 400ms beep with LED 3 Off (01-02)": ("One 400ms beep with LED 3 Off (01-02)", "01 02 FF 06 03 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 06 03 00 E4 B4"),
    "One 600ms beep with LED 0 On (01-02)": ("One 600ms beep with LED 0 On (01-02)", "01 02 FF 07 00 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 07 00 01 A6 C6"),
    "One 800ms beep with LED 0 Off (01-02)": ("One 800ms beep with LED 0 Off (01-02)", "01 02 FF 08 00 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 08 00 00 B6 FA"),
    "Set Params (04-00) on FFF8 to 00 (UI: VivoTech)": ("Set Params (04-00) on FFF8 to 00 (UI - VivoTech)", "04 00 FF F8 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 00 88 02"),
    "Set Params (04-00) on FFF8 to 00 (UI: VivoTech) (NEO2)": ("Set Params (04-00) on FFF8 to 00 (UI - VivoTech) (NEO2)", "04 00 DF EE 37 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 00 00 00"),
    "One beep with LED All On and LCD Index 00  (01-02)": ("One beep with LED All On and LCD Index 00 (01-02)", "01 02 00 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 00 01 FF 01 5A 3C"),
    "Double beeps with LED All On and LCD Index 01 (01-02)": ("Double beeps with LED All On and LCD Index 01 (01-02)", "01 02 01 02 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 01 02 FF 01 BE 13"),
    "One beep with LED All On and LCD Index 02  (01-02)": ("One beep with LED All On and LCD Index 02 (01-02)", "01 02 02 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 02 01 FF 01 32 D1"),
    "Double beeps with LED All On and LCD Index 03 (01-02)": ("Double beeps with LED All On and LCD Index 03 (01-02)", "01 02 03 02 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 03 02 FF 01 D6 FE"),
    "One beep with LED All On and LCD Index 04  (01-02)": ("One beep with LED All On and LCD Index 04 (01-02)", "01 02 04 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 04 01 FF 01 AB F6"),
    "Double beeps with LED All On and LCD Index 05 (01-02)": ("Double beeps with LED All On and LCD Index 05 (01-02)", "01 02 05 02 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 05 02 FF 01 4F D9"),
    "One beep with LED All On and LCD Index 06  (01-02)": ("One beep with LED All On and LCD Index 06 (01-02)", "01 02 06 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 06 01 FF 01 C3 1B"),
    "Double beeps with LED All On and LCD Index 07 (01-02)": ("Double beeps with LED All On and LCD Index 07 (01-02)", "01 02 07 02 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 07 02 FF 01 27 34"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "VP8xxx - Get Source reject acknowledged (OK)": "56 69 56 4F 74 65 63 68 32 00 01 02 00 00 7C 33",
    "Generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "GR - Set Source success (OK)": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "Asyn msg for one short beep": "45 00 55 00 04 02 11",
    "Asyn msg for double short beeps": "45 00 55 00 04 02 12",
    "Asyn msg for three short beeps": "45 00 55 00 04 02 13",
    "Asyn msg for four short beeps": "45 00 55 00 04 02 14",
    "Asyn msg for 200ms  long  beep": "45 00 55 00 04 02 20",
    "Asyn msg for 400ms  long  beep": "45 00 55 00 04 02 21",
    "Asyn msg for 600ms  long  beep": "45 00 55 00 04 02 22",
    "Asyn msg for 800ms  long  beep": "45 00 55 00 04 02 23",
    "Asyn msg for LED 0 On": "45 00 55 00 04 01 01",
    "Asyn msg for LED 0 On": "45 00 55 00 04 01 01",
    "Asyn msg for LED 0 Off": "45 00 55 00 04 01 00",
    "Asyn msg for LED 1 On": "45 00 55 00 04 01 11",
    "Asyn msg for LED 1 Off": "45 00 55 00 04 01 10",
    "Asyn msg for LED 2 On": "45 00 55 00 04 01 21",
    "Asyn msg for LED 2 Off": "45 00 55 00 04 01 20",
    "Asyn msg for LED 3 On": "45 00 55 00 04 01 31",
    "Asyn msg for LED 3 Off": "45 00 55 00 04 01 30",
    "Asyn msg All LEDs on for LED0": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 01 00 00",
    "Asyn msg All LEDs off for LED0": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 00 00 00",
    "Asyn msg All LEDs on for LED1": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 11 00 00",
    "Asyn msg All LEDs off for LED1": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 10 00 00",
    "Asyn msg All LEDs on for LED2": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 21 00 00",
    "Asyn msg All LEDs off for LED2": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 20 00 00",
    "Asyn msg All LEDs on for LED3": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 31 00 00",
    "Asyn msg All LEDs off for LED3": "45 00 55 00 0F ** ** ** ** ** ** ** ** ** ** ** ** 01 30 00 00",
    "Asyn msg for LCD Index 00": "45 00 55 00 04 03 00",
    "Asyn msg for LCD Index 01": "45 00 55 00 04 03 01",
    "Asyn msg for LCD Index 02": "45 00 55 00 04 03 02",
    "Asyn msg for LCD Index 03": "45 00 55 00 04 03 03",
    "Asyn msg for LCD Index 04": "45 00 55 00 04 03 04",
    "Asyn msg for LCD Index 05": "45 00 55 00 04 03 05",
    "Asyn msg for LCD Index 06": "45 00 55 00 04 03 06",
    "Asyn msg for LCD Index 07": "45 00 55 00 04 03 07",
}
RX_ORDER = ["VP8xxx - Get Source reject acknowledged (OK)", "Generic 04-xx positive resp", "GR - Set Source success (OK)", "Asyn msg for one short beep", "Asyn msg for double short beeps", "Asyn msg for three short beeps", "Asyn msg for four short beeps", "Asyn msg for 200ms  long  beep", "Asyn msg for 400ms  long  beep", "Asyn msg for 600ms  long  beep", "Asyn msg for 800ms  long  beep", "Asyn msg for LED 0 On", "Asyn msg for LED 0 On", "Asyn msg for LED 0 Off", "Asyn msg for LED 1 On", "Asyn msg for LED 1 Off", "Asyn msg for LED 2 On", "Asyn msg for LED 2 Off", "Asyn msg for LED 3 On", "Asyn msg for LED 3 Off", "Asyn msg All LEDs on for LED0", "Asyn msg All LEDs off for LED0", "Asyn msg All LEDs on for LED1", "Asyn msg All LEDs off for LED1", "Asyn msg All LEDs on for LED2", "Asyn msg All LEDs off for LED2", "Asyn msg All LEDs on for LED3", "Asyn msg All LEDs off for LED3", "Asyn msg for LCD Index 00", "Asyn msg for LCD Index 01", "Asyn msg for LCD Index 02", "Asyn msg for LCD Index 03", "Asyn msg for LCD Index 04", "Asyn msg for LCD Index 05", "Asyn msg for LCD Index 06", "Asyn msg for LCD Index 07"]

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
#  Converted from RD02017.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "RD02017"
CheckSpot = EMPTY
MyInput = EMPTY
resultIgnore = EMPTY

def CheckResult(CheckSpot):
    global errCnt, result
    if vb_eq(result, 0):
        errCnt = vb_add(errCnt, 1)
        log(cat("\r\n", "*** Error found at the spot of ", CheckSpot, " *** ", "\r\n"))
        result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD02017")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    result = 1
    MyInput = msgbox("Are you testing VP8xxx reader?", 4, "Test Step")
    if vb_eq(MyInput, 6):
        log(cat("\r\n", "User selected 'Yes'", "\r\n"))
        send("Set Source - Power LED_None - All Internal", tmo=5000)
        result = wait("VP8xxx - Get Source reject acknowledged (OK)", 1, 5000)
        reset("VP8xxx - Get Source reject acknowledged (OK)")
        PrintMyResult(result)
    elif vb_eq(MyInput, 7):
        log(cat("\r\n", "User selected 'No'", "\r\n"))
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "Set Params (04-00) on FFF8 to 00 (UI: VivoTech)", "\r\n"))
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                send("Set Params (04-00) on FFF8 to 00 (UI: VivoTech)", tmo=5000)
            if vb_eq(readerType, "NEO2"):
                send("Set Params (04-00) on FFF8 to 00 (UI: VivoTech) (NEO2)", tmo=5000)
            result = wait("Generic 04-xx positive resp", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "Set Source - RTC Internal and All external", "\r\n"))
            send("Set Source - RTC Internal and All external", tmo=5000)
            result = wait("GR - Set Source success (OK)", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "One beep with LED All On and LCD Index 00  (01-02)", "\r\n"))
            send("One beep with LED All On and LCD Index 00  (01-02)")
            pause(3000)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "Double beeps with LED All On and LCD Index 07 (01-02)", "\r\n"))
            send("Double beeps with LED All On and LCD Index 07 (01-02)", tmo=5000)
            result = wait("Asyn msg for LCD Index 07", 1, 5000)
        if vb_ne(result, 0):
            result = wait("Asyn msg for double short beeps", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log(cat("\r\n", "Set Source - RTC_Internal - All Internal", "\r\n"))
            send("Set Source - RTC_Internal - All Internal", tmo=5000)
            resultIgnore = wait("GR - Set Source success (OK)", 1, 5000)
    pause(1500)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
