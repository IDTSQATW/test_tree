import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in PAD001.txt, command body, original frame)
SEQ = {
    "03-02 Get Config": ("03-02 Get Config", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "04-00 Set DFED5A_random PIN PAD": ("04-00 Set DFED5A_random PIN PAD", "04 00 DF ED 5A 08 00 00 10 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF ED 5A 08 00 00 10 00 00 00 00 00 48 20"),
    "04-00 Set DFED5A_normal PIN PAD": ("04-00 Set DFED5A_normal PIN PAD", "04 00 DF ED 5A 08 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF ED 5A 08 00 00 00 00 00 00 00 00 CC 3A"),
    "62-00 Cancel PIN or Key Entry": ("62-00 Cancel PIN or Key Entry", "62 00", "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 00 00"),
    "62-01": ("62-01", "62 01 11 10 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38 0C 04 00", "56 69 56 4F 74 65 63 68 32 00 62 01 00 15 11 10 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38 0C 04 00 70 EC"),
    "62-03": ("62-03", "62 03 01 10 01 53 4F 4E 49 43 2B 51 4A DE A6 7E 7B 00 05 FD F1 4A B9 BF 4D 87 0E 0E 71 B2 0B 74 38 22 7E AB 2E D8 C1 4C D5 81 63 CC 68 29 0D 16 C7 FB 50 B0 4B 77 B8 9A E3 EE A6 F5 69 5F 1C CB D9 9D F0 23 6A 13 85 D7 98 3B 0C 41 3E FF 9C 44 73 07 B3 A8 B9 43 60 40 9A 42 60 24 78 37 CE 3A 54 F9 99 C7 34 A8 42 09 5A 2F DA FC E7 24 23 F2 13 A7 BB 5F A0 65 92 0F D5 7A 7B 5A 4E 38 7B CA 43 A9 27 CC 21 6E A0 B8 3E 56 B0 63 56 25 33 45 2C AF 99 B9 E8 ED B7 01 FF 76 B6 B4 88 55 D2 AA F3 B1 A8 E3 17 7F 62 31 96 ED 9C B4 A7 F2 37 14 00 B6 A2 F0 A2 64 11 6A B5 BD 67 F9 42 5A 85 A3 4C 2F 8D EC 34 A5 10 35 05 3D 13 1A 2C 7D 16 15 84 C1 CB 59 9B E5 28 C1 0F F6 16 1B 3F 98 37 E1 AB 37 7C 00 3F 4E B7 4F C2 2E 6B 74 DF 95 48 9A 3B BF FE 28 47 CE EF 42 51 DD 73 50 EF FA 47 FC E0 22 92 77 66 14 E6 53 B1 1E", "56 69 56 4F 74 65 63 68 32 00 62 03 01 08 01 10 01 53 4F 4E 49 43 2B 51 4A DE A6 7E 7B 00 05 FD F1 4A B9 BF 4D 87 0E 0E 71 B2 0B 74 38 22 7E AB 2E D8 C1 4C D5 81 63 CC 68 29 0D 16 C7 FB 50 B0 4B 77 B8 9A E3 EE A6 F5 69 5F 1C CB D9 9D F0 23 6A 13 85 D7 98 3B 0C 41 3E FF 9C 44 73 07 B3 A8 B9 43 60 40 9A 42 60 24 78 37 CE 3A 54 F9 99 C7 34 A8 42 09 5A 2F DA FC E7 24 23 F2 13 A7 BB 5F A0 65 92 0F D5 7A 7B 5A 4E 38 7B CA 43 A9 27 CC 21 6E A0 B8 3E 56 B0 63 56 25 33 45 2C AF 99 B9 E8 ED B7 01 FF 76 B6 B4 88 55 D2 AA F3 B1 A8 E3 17 7F 62 31 96 ED 9C B4 A7 F2 37 14 00 B6 A2 F0 A2 64 11 6A B5 BD 67 F9 42 5A 85 A3 4C 2F 8D EC 34 A5 10 35 05 3D 13 1A 2C 7D 16 15 84 C1 CB 59 9B E5 28 C1 0F F6 16 1B 3F 98 37 E1 AB 37 7C 00 3F 4E B7 4F C2 2E 6B 74 DF 95 48 9A 3B BF FE 28 47 CE EF 42 51 DD 73 50 EF FA 47 FC E0 22 92 77 66 14 E6 53 B1 1E 8C 44"),
    "62-04": ("62-04", "62 04 00 08 04 44 56 54 47 72 6F 75 70 57 61 72 6E 69 6E 67 52 D2 FD AF 65 70 C2 29 6A 6E 91 3D F6 DD BD 5C B3 4C BF 87 75 C5 84 AA 36 49 C4 E5 32 74 9E 28 67 8E 26 D0 06 EC D6 31 64 EC 34 50 30 72 4C 9D DD 5E 21 77 CD B4 C7 9E BC 7F 67 82 72 06 5C 21 38 8C D7 A9 4E D3 32 2C 79 7F 03 B4 49 78 7A 92 02 7D 67 90 46 AC D4 4F 19 F2 DE 14 FD C4 A5 2B 69 B1 44 C8 75 25 F5 C2 0F 81 E4 41 B8 5B 4F 1F 84 D2 EE 65 9F 87 2E 03 81 8C AC 66 A1 5D 90 A8 F4 BC 0D 3B 54 7D 6B 82 6E 18 17 A1 EA 4A 2A 4A 2D 61 0B 1E FA C7 D0 10 41 39 9C 92 36 F0 FE 67 F3 16 0E 7D A3 A7 EF 0E DA D0 B4 DF 1B 49 9D 08 00 BF B5 E1 8C DF 9A 55 89 CE 32 66 07 E9 FE 09 00 BC 96 8F 0A FE DB D3 F2 4B 09 1E 01 A8 E5 D1 32 E9 E4 5C DE 7D 1F 9D 15 C4 DC C3 E4 4E FE 29 4A 50 6A A4 35 3B 6F 80 CE 60 E0 00 77 89 3D FF BA 92 F0 B3 ED 7B 54 F0 6C 0E FA 80 C5 1B BF E2", "56 69 56 4F 74 65 63 68 32 00 62 04 01 12 00 08 04 44 56 54 47 72 6F 75 70 57 61 72 6E 69 6E 67 52 D2 FD AF 65 70 C2 29 6A 6E 91 3D F6 DD BD 5C B3 4C BF 87 75 C5 84 AA 36 49 C4 E5 32 74 9E 28 67 8E 26 D0 06 EC D6 31 64 EC 34 50 30 72 4C 9D DD 5E 21 77 CD B4 C7 9E BC 7F 67 82 72 06 5C 21 38 8C D7 A9 4E D3 32 2C 79 7F 03 B4 49 78 7A 92 02 7D 67 90 46 AC D4 4F 19 F2 DE 14 FD C4 A5 2B 69 B1 44 C8 75 25 F5 C2 0F 81 E4 41 B8 5B 4F 1F 84 D2 EE 65 9F 87 2E 03 81 8C AC 66 A1 5D 90 A8 F4 BC 0D 3B 54 7D 6B 82 6E 18 17 A1 EA 4A 2A 4A 2D 61 0B 1E FA C7 D0 10 41 39 9C 92 36 F0 FE 67 F3 16 0E 7D A3 A7 EF 0E DA D0 B4 DF 1B 49 9D 08 00 BF B5 E1 8C DF 9A 55 89 CE 32 66 07 E9 FE 09 00 BC 96 8F 0A FE DB D3 F2 4B 09 1E 01 A8 E5 D1 32 E9 E4 5C DE 7D 1F 9D 15 C4 DC C3 E4 4E FE 29 4A 50 6A A4 35 3B 6F 80 CE 60 E0 00 77 89 3D FF BA 92 F0 B3 ED 7B 54 F0 6C 0E FA 80 C5 1B BF E2 15 78"),
    "62-05": ("62-05", "62 05 12 10 01 1F 50 6C 65 61 73 65 20 53 77 69 70 65 20 4F 72 00 4B 65 79 20 45 6D 70 6C 6F 79 65 65 20 49 44 B6 D8 0E 9D 7D 56 86 C7 01 02 15 E0 BA CF 95 DC 7F 1F 5A 38 D8 06 AC 9F B8 1B FB 23 68 FE 2F 8A 03 6A 4F 5A C8 5E 81 C5 D0 31 3B 6E 54 72 CF ED 9B 6E 8F A0 2B 95 E2 42 76 93 E0 D0 D2 71 E9 A3 B1 13 4F 3F 4C 36 3E 90 6E 45 F0 3A 52 93 7C 59 37 5E CB 17 B7 55 65 DA 92 98 63 9B F5 01 EF BE 88 46 18 AF 13 A1 0D A8 EA DB 73 CD B7 44 06 D1 5C 22 4F BC 8E 68 5B 1A 1C 67 26 64 F1 A8 E0 89 AD 2C E6 7C 69 E8 4B 5B 6B 5B 94 77 41 05 E8 71 EF 1E 2A 15 35 91 B1 9F BD 9B 3E 5C 9D 45 A4 47 40 33 9B 09 E2 50 FD 36 20 30 A7 26 DD 9A 41 78 4E D1 08 E5 B9 6C 1B 91 16 44 39 89 0C 7F 26 16 29 3C 97 30 8F 0E B7 E4 3B 2C E2 AC 8E 09 FE BC 1A 5B 81 A9 56 87 22 B1 9A 3B 70 32 49 73 42 98 24 4B C5 B4 7D 32 75 09 56 E5 67 27 E4 5A 8B FA 9C 17 CA 78 03 24 5F 8C 8E E3 61 86 4F B9 E8 9E 00 3C", "56 69 56 4F 74 65 63 68 32 00 62 05 01 25 12 10 01 1F 50 6C 65 61 73 65 20 53 77 69 70 65 20 4F 72 00 4B 65 79 20 45 6D 70 6C 6F 79 65 65 20 49 44 B6 D8 0E 9D 7D 56 86 C7 01 02 15 E0 BA CF 95 DC 7F 1F 5A 38 D8 06 AC 9F B8 1B FB 23 68 FE 2F 8A 03 6A 4F 5A C8 5E 81 C5 D0 31 3B 6E 54 72 CF ED 9B 6E 8F A0 2B 95 E2 42 76 93 E0 D0 D2 71 E9 A3 B1 13 4F 3F 4C 36 3E 90 6E 45 F0 3A 52 93 7C 59 37 5E CB 17 B7 55 65 DA 92 98 63 9B F5 01 EF BE 88 46 18 AF 13 A1 0D A8 EA DB 73 CD B7 44 06 D1 5C 22 4F BC 8E 68 5B 1A 1C 67 26 64 F1 A8 E0 89 AD 2C E6 7C 69 E8 4B 5B 6B 5B 94 77 41 05 E8 71 EF 1E 2A 15 35 91 B1 9F BD 9B 3E 5C 9D 45 A4 47 40 33 9B 09 E2 50 FD 36 20 30 A7 26 DD 9A 41 78 4E D1 08 E5 B9 6C 1B 91 16 44 39 89 0C 7F 26 16 29 3C 97 30 8F 0E B7 E4 3B 2C E2 AC 8E 09 FE BC 1A 5B 81 A9 56 87 22 B1 9A 3B 70 32 49 73 42 98 24 4B C5 B4 7D 32 75 09 56 E5 67 27 E4 5A 8B FA 9C 17 CA 78 03 24 5F 8C 8E E3 61 86 4F B9 E8 9E 00 3C 29 5C"),
    "83-41": ("83-41", "83 41 64 00 1F 00", "56 69 56 4F 74 65 63 68 32 00 83 41 00 04 64 00 1F 00 93 EF"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "62 00 (ACK)": "56 69 56 4F 74 65 63 68 32 00 62 00 00 00 D0 5D",
    "62 0B (NACK)": "56 69 56 4F 74 65 63 68 32 00 62 0B",
    "62 0A w/ 02 = Fail, External Command Cancel": "56 69 56 4F 74 65 63 68 32 00 62 0A 00 01 02 ED A5",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFED5A_Random_PINPAD": "DF ED 5A 08 ?? ?? 01",
    "DFED5A_Normal_PINPAD": "DF ED 5A 08 ?? ?? 00",
}
RX_ORDER = ["62 00 (ACK)", "62 0B (NACK)", "62 0A w/ 02 = Fail, External Command Cancel", "04 00", "DFED5A_Random_PINPAD", "DFED5A_Normal_PINPAD"]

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
#  Converted from PAD001.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "PAD001"
cmd = EMPTY
errorCounter = EMPTY
i = EMPTY
result1 = EMPTY
uicheck = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PAD001")
try:
    if vb_ne(result, 0):
        reset()
        log("--- 62-00 Cancel PIN or Key Entry")
        send("62-00 Cancel PIN or Key Entry", tmo=2000)
        result = wait("62 0B (NACK)", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-00 Set DFED5A_random PIN PAD")
        send("04-00 Set DFED5A_random PIN PAD", tmo=2000)
        result = wait("04 00", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 03-02 Get Config")
        send("03-02 Get Config", tmo=2000)
        result = wait("DFED5A_Random_PINPAD", 1, 2000)
    i = 2
    _t1_end = vb_num(5)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(i, 2):
            cmd = "01"
        if vb_eq(i, 3):
            cmd = "03"
        if vb_eq(i, 4):
            cmd = "04"
        if vb_eq(i, 5):
            cmd = "05"
        if vb_eq(i, 6):
            cmd = "06"
        log("\r\n")
        log(cat("--- 62-", cmd))
        send(cat("62-", cmd))
        pause(200)
        uicheck = msgbox("Does PIN PAD ramdomize ?", 4)
        if vb_eq(uicheck, 6):
            result = 1
        if vb_eq(uicheck, 7):
            result = 0
        if vb_eq(result, 0):
            log(cat("\r\n", " ==> FAIL: 62-", cmd, " PIN PAD should randomize"))
            errorCounter = vb_add(errorCounter, 1)
            pause(300)
        log("\r\n")
        reset()
        log("--- 62-00 Cancel PIN or Key Entry")
        send("62-00 Cancel PIN or Key Entry", tmo=3000)
        result1 = wait("62 00 (ACK)", 1, 3000)
        if vb_ne(result1, 0):
            result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 1, 3000)
        pause(300)
        i = vb_num(i) + _t1_step
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-00 Set DFED5A_normal PIN PAD")
        send("04-00 Set DFED5A_normal PIN PAD", tmo=2000)
        result = wait("04 00", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 03-02 Get Config")
        send("03-02 Get Config", tmo=2000)
        result = wait("DFED5A_Normal_PINPAD", 1, 2000)
    i = 2
    _t2_end = vb_num(5)
    _t2_step = vb_num(1)
    while (vb_num(i) <= _t2_end) if _t2_step >= 0 else (vb_num(i) >= _t2_end):
        if vb_eq(i, 2):
            cmd = "01"
        if vb_eq(i, 3):
            cmd = "03"
        if vb_eq(i, 4):
            cmd = "04"
        if vb_eq(i, 5):
            cmd = "05"
        if vb_eq(i, 6):
            cmd = "06"
        log("\r\n")
        log(cat("--- 62-", cmd))
        send(cat("62-", cmd))
        pause(200)
        uicheck = msgbox("Does PIN PAD non-ramdomize ?", 4)
        if vb_eq(uicheck, 6):
            result = 1
        if vb_eq(uicheck, 7):
            result = 0
        if vb_eq(result, 0):
            log(cat("\r\n", " ==> FAIL: 62-", cmd, " PIN PAD should non-randomize"))
            errorCounter = vb_add(errorCounter, 1)
            pause(300)
        log("\r\n")
        reset()
        log("--- 62-00 Cancel PIN or Key Entry")
        send("62-00 Cancel PIN or Key Entry", tmo=3000)
        result1 = wait("62 00 (ACK)", 1, 3000)
        if vb_ne(result1, 0):
            result1 = wait("62 0A w/ 02 = Fail, External Command Cancel", 1, 3000)
        pause(300)
        i = vb_num(i) + _t2_step
    if vb_ne(errorCounter, 0):
        log(cat("\r\n", "\r\n", "Found ", errorCounter, " FAIL in testing. Please check the log file for details."))
        result = 0
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
