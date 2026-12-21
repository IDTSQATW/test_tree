import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ICD007.txt, command body, original frame)
SEQ = {
    "CLT 02-01": ("CLT 02-01", "02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 0C E0"),
    "CLT 02-40": ("CLT 02-40", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 00 C4"),
    "set ICD (3 attempts) (NEO2)": ("set ICD (3 attempts) (NEO2)", "04 00 DF EE 7F 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7F 01 03 00 00"),
    "set ICD (3 attempts)": ("set ICD (3 attempts)", "04 00 DF 7F 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7F 01 03 6F BB"),
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": (">>>>> Set PT mode ON >>>>>>>>>>>>>>>", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Set Configuration Global On (NEO2)": ("Set Configuration Global On (NEO2)", "04 00 DF EE 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 01 00 00"),
    "Set Configuration Global Off (NEO2)": ("Set Configuration Global Off (NEO2)", "04 00 DF EE 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 00 00 00"),
    "Step 2. Poll for token": ("Step 2. Poll for token", "2C 02 00 C8", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 00 C8 06 6B"),
    "Step 3. GetVersion 1": ("Step 3. GetVersion 1", "2C 03 90 60 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 60 00 00 00 A3 DD"),
    "Step 4. GetVersion 2": ("Step 4. GetVersion 2", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "Step 5. GetVersion 3": ("Step 5. GetVersion 3", "2C 03 90 AF 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 AF 00 00 00 C4 97"),
    "Step 6. Select default AID": ("Step 6. Select default AID", "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0C 00 A4 04 00 07 D2 76 00 00 85 01 00 D8 CC"),
    "Step 7. Auth 1 Get RandA": ("Step 7. Auth 1 Get RandA", "2C 03 90 0A 00 00 01 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 07 90 0A 00 00 01 00 00 33 71"),
    "Step 8. Authenticate": ("Step 8. Authenticate", "2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 16 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00 74 FD"),
    "Step 9. Select APP 000000": ("Step 9. Select APP 000000", "2C 03 90 5A 00 00 03 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 09 90 5A 00 00 03 00 00 00 00 88 63"),
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": ("Step 10. Create App 000111 with KeySetting 0F and 01 Key", "2C 03 90 CA 00 00 05 00 01 11 0F 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0B 90 CA 00 00 05 00 01 11 0F 01 00 C1 DB"),
    "*** Get List of APP": ("*** Get List of APP", "2C 03 90 6A 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 6A 00 00 00 CB 76"),
    "Step 11. Select APP 000111": ("Step 11. Select APP 000111", "2C 03 90 5A 00 00 03 00 01 11 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 09 90 5A 00 00 03 00 01 11 00 8F 11"),
    "Step 12. Create a Plain Text with ID 01, size 100000": ("Step 12. Create a Plain Text with ID 01, size 100000", "2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0D 90 CD 00 00 07 01 00 EE EE 10 00 00 00 CD 7B"),
    "*** Get File ID.": ("*** Get File ID.", "2C 03 90 6F 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 05 90 6F 00 00 00 77 33"),
    "Step 13. Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": ("Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD", "2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 1D 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00 ED 67"),
    "Step 14. Read file 01, no offset , no size": ("Step 14. Read file 01, no offset , no size", "2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 0D 90 BD 00 00 07 01 00 00 00 00 00 00 00 AD 53"),
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": (">>>>> Set PT mode OFF >>>>>>>>>>>>>>>", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 01",
    "poll token resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 0E",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "write data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 91 00 31 76",
    "read data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C",
    "Tag DFEC0F (01)": "DF EC 0F ?? 01 44 03 20 07 04 9B 4C FA 22 2A 80 75 77 81 02 80",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "02-40 resp (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "Tag DFEC0F (01) any": "DF EC 0F ?? 01 44 03 20 07",
    "Collision detected resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 21 00 00 00",
    "Collision detected resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 21 00 00 00",
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
RX_ORDER = ["04 00", "pt resp", "poll token resp", "poll token resp (NEO2)", "2c cmd 00 resp", "write data resp", "read data resp", "Tag DFEC0F (01)", "02-01 resp", "02-40 resp", "02-40 resp (NEO3)", "02-40 resp (NEO4)", "Tag DFEC0F (01) any", "Collision detected resp", "Collision detected resp (NEO2)", "generic 04-xx positive resp"]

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
#  Converted from ICD007.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ICD007"
i = EMPTY
readercheck = EMPTY
resultignore = EMPTY
vbyesonly = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ICD007")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Is this NEO4 project?", 4)
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(1000)
    send("Set Configuration Global On (NEO2)", tmo=2000)
    result = wait("04 00", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("set ICD (3 attempts) ")
        if vb_ne(readerType, "NEO2"):
            send("set ICD (3 attempts)", tmo=6000)
        if vb_eq(readerType, "NEO2"):
            send("set ICD (3 attempts) (NEO2)", tmo=6000)
        result = wait("generic 04-xx positive resp", 1, 6000)
    i = 1
    _t1_end = vb_num(3)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_ne(result, 0):
            msgbox("Place 2 Mifare DESFire EV1 2K cards on reader --> Click OK", vbyesonly)
            reset()
            log("\r\n")
            log("--- cmd 02-40")
            send("CLT 02-40", tmo=5000)
            pause(3000)
            if vb_ne(readerType, "NEO2"):
                result = wait("Collision detected resp", 1, 5000)
            if vb_eq(readerType, "NEO2"):
                result = wait("Collision detected resp (NEO2)", 1, 5000)
            msgbox("Remove 2 cards --> Click OK --> Tap 1 card", vbyesonly)
            log("--- cmd 02-40")
            send("CLT 02-40", tmo=6000)
            if vb_eq(readercheck, 7):
                if vb_ne(readerType, "NEO2"):
                    result = wait("02-40 resp", 1, 6000)
                if vb_eq(readerType, "NEO2"):
                    result = wait("02-40 resp (NEO3)", 1, 6000)
            elif vb_eq(readercheck, 6):
                result = wait("02-40 resp (NEO4)", 1, 6000)
            if vb_ne(result, 0):
                result = wait("Tag DFEC0F (01) any", 1, 6000)
            pause(100)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- PassThrough Stop")
            send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>", tmo=10000)
            result = wait("pt resp", 1, 10000)
            msgbox("Remove the card", vbyesonly)
        else:
            reset()
            log("\r\n")
            log("--- PassThrough Stop")
            send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
            pause(1000)
            msgbox("Remove the card", vbyesonly)
        i = vb_num(i) + _t1_step
    send("Set Configuration Global Off (NEO2)", tmo=2000)
    resultignore = wait("04 00", 1, 2000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
