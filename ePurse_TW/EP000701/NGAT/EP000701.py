import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EP000701.txt, command body, original frame)
SEQ = {
    "Turn On Antenna": ("Turn On Antenna", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "Start PT Mode": ("Start PT Mode", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Stop PT Mode": ("Stop PT Mode", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 00 00"),
    "Poll for Token": ("Poll for Token", "2C 02 0A 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0A 00 B1 E4"),
    "Get PCD&PICC Parameters": ("Get PCD&PICC Parameters", "2C 05", "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00 F7 6B"),
    "Authenticate Block 10h = 16d": ("Authenticate Block 10h = 16d", "2C 06 10 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 10 01 FF FF FF FF FF FF 31 AF"),
    # Docklight sends the FIRST sequence named "Initialize Blocks" (.ptp has two with this name)
    "Initialize Blocks": ("Initialize Blocks", "2C 08 33 10 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 32 33 10 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 00 00"),
    "Initialize Sector trailer for sector 04h": ("Initialize Sector trailer for sector 04h", "2C 08 31 13 FF FF FF FF FF FF FF 07 80 69 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 31 13 FF FF FF FF FF FF FF 07 80 69 FF FF FF FF FF FF 49 B4"),
    "Read 3 Initialized Blocks": ("Read 3 Initialized Blocks", "2C 07 33 10", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 10 3F 8F"),
    "Decrement Block *Original - minus 1 @ block 16 with BACKUP": ("Decrement Block *Original - minus 1 @ block 16 with BACKUP", "2C 0A 32 10 04 01 00 00 00 12 01 10", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 0A 32 10 04 01 00 00 00 12 01 10 83 5E"),
    "Increment Block *Original - plus 1 @ block 16 with BACKUP": ("Increment Block *Original - plus 1 @ block 16 with BACKUP", "2C 0A B2 10 04 01 00 00 00 12 01 10", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 0A B2 10 04 01 00 00 00 12 01 10 00 00"),
    "Increment Block - plus 2 @ block 17": ("Increment Block - plus 2 @ block 17", "2C 0A B2 11 04 02 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 B2 11 04 02 00 00 00 00 00"),
    "Decrement Block - minus 2 @ block 17": ("Decrement Block - minus 2 @ block 17", "2C 0A 32 11 04 02 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 32 11 04 02 00 00 00 00 00"),
    "Read 3 Blocks again": ("Read 3 Blocks again", "2C 07 33 10", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 10 3F 8F"),
    "Increment Block *": ("Increment Block *", "2C 0A 32 10 04 01 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 32 10 04 01 00 00 00 00 00"),
    "Decrement Block *Original - minus \"19h 78h\" @ block 16": ("Decrement Block *Original - minus \"19h 78h\" @ block 16", "2C 0A 32 10 04 87 19 00 00 12 01 10", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 0A 32 10 04 87 19 00 00 12 01 10 00 00"),
    "Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1": ("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1", "2C 0A 31 10 04 01 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 31 10 04 01 00 00 00 00 00"),
    "Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1": ("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1", "2C 0A B1 10 04 01 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 B1 10 04 01 00 00 00 00 00"),
    "Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1": ("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1", "2C 0A 32 10 04 01 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 32 10 04 01 00 00 00 00 00"),
    "Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1": ("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1", "2C 0A B2 10 04 01 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 B2 10 04 01 00 00 00 00 00"),
    "Decrement Block * with no Key": ("Decrement Block * with no Key", "2C 0A 04 01 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 32 10 04 01 00 00 00 00 00"),
    "Decrement Block * with Key": ("Decrement Block * with Key", "2C 0A 0B 01 00 00 00 01 FF FF FF FF FF FF 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 32 10 0B 01 00 00 00 01 FF FF FF FF FF FF 00 00"),
    "Write Block #20": ("Write Block #20", "2C 08 71 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
    "Read Block #20": ("Read Block #20", "2C 07 71 14", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 71 14 00 00"),
    "Debit Operation": ("Debit Operation", "2C 0A 31 14 04 D0 07 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 31 14 04 D0 07 00 00 00 00"),
    "Credit Operation": ("Credit Operation", "2C 0A B1 14 0B 64 00 00 00 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 0E B1 14 0B 64 00 00 00 01 FF FF FF FF FF FF 00 00"),
    "Write Block #20 - Reverse": ("Write Block #20 - Reverse", "2C 08 71 14 27 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 14 27 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
    "Overwrite backup block 18": ("Overwrite backup block 18", "2C 08 31 12 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 31 12 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF 00 00"),
    "32 to 34: Read Blocks": ("32 to 34 - Read Blocks", "2C 07 33 20", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 33 20 00 00"),
    "32 to 34: Initialize to default": ("32 to 34 - Initialize to default", "2C 08 33 20 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 32 33 20 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 00 00"),
    "32 to 34: Initialize Blocks": ("32 to 34 - Initialize Blocks", "2C 08 33 20 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 32 33 20 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 00 00"),
    "32: Subtract 2000 from 20H": ("32 - Subtract 2000 from 20H", "2C 0A 31 20 04 D0 07 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 07 31 20 04 D0 07 00 00 00 00"),
    "32: Increment with specified Key A": ("32 - Increment with specified Key A", "2C 0A B1 20 0B 64 00 00 00 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 0E B1 20 0B 64 00 00 00 01 FF FF FF FF FF FF 00 00"),
    "32: Decrement with specified Key A and BACKUP": ("32 - Decrement with specified Key A and BACKUP", "2C 0A 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 11 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20 00 00"),
    "32: 2 Decrement with specified Key A and 1 BACKUP": ("32 - 2 Decrement with specified Key A and 1 BACKUP", "2C 0A 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20 31 21 0B 2C 01 00 00 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 1F 32 20 0B 2C 01 00 00 01 FF FF FF FF FF FF 21 01 20 31 21 0B 2C 01 00 00 01 FF FF FF FF FF FF 00 00"),
    "2c-06": ("2c-06", "2C 06 10 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 10 01 FF FF FF FF FF FF 00 00"),
    "2c-06 0x20": ("2c-06 0x20", "2C 06 20 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 20 01 FF FF FF FF FF FF 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Turn On Antenna (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 24 4E 4B 52 AA B0",
    "Get PCD&PICC Parameters (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 0F 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 D2 DA",
    "Read Initialized Blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "Read Block Decremented (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF 50 C2",
    "BACKUP block updated (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF FF E9",
    "Operation Blocks defined less than received ERROR message (FAILED)": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00 F7 6B",
    "Overwrite backup block 18 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 86 19 00 00 79 E6 FF FF 86 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 99 99 00 00 88 88 FF FF 99 99 00 00 00 FF 00 FF 81 FE",
    "32: Read Block - Subtract 2000 from 20H (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 B7 11 00 00 48 EE FF FF B7 11 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 8C 7A",
    "32 to 34: Read Blocks - Initialize to default (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 6A 55",
    "32 to 34: Read Blocks - Initialize blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "32: Increment with specified Key A (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 EB 19 00 00 14 E6 FF FF EB 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 63 04",
    "32: Decrement with specified Key A and BACKUP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 7C 42",
}
RX_ORDER = ["Turn On Antenna (OK)", "PT Command (OK)", "Poll for Token (OK)", "Get PCD&PICC Parameters (OK)", "Read Initialized Blocks (OK)", "Read Block Decremented (OK)", "BACKUP block updated (OK)", "Operation Blocks defined less than received ERROR message (FAILED)", "Overwrite backup block 18 (OK)", "32: Read Block - Subtract 2000 from 20H (OK)", "32 to 34: Read Blocks - Initialize to default (OK)", "32 to 34: Read Blocks - Initialize blocks (OK)", "32: Increment with specified Key A (OK)", "32: Decrement with specified Key A and BACKUP (OK)"]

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
#  Converted from EP000701.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EP000701"
esult = EMPTY

def TestEP000700():
    global result
    log(cat("\r\n", "--- 2C-06 0x20"))
    send("2c-06 0x20")
    pause(200)
    log("--- 32 to 34: Initialize to default")
    send("32 to 34: Initialize to default", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    reset()
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34: Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32: Subtract 2000 from 20H")
    send("32: Subtract 2000 from 20H", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32: Read Block - Subtract 2000 from 20H (OK)", 1, 5000)
    PrintMyResult(result)

def TestEP000700a():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34: Initialize to default", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34: Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32: Increment with specified Key A")
    send("32: Increment with specified Key A", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32: Increment with specified Key A (OK)", 1, 5000)
    PrintMyResult(result)

def TestEP000700b():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34: Initialize to default", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    reset()
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34: Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32: Decrement with specified Key A and BACKUP")
    send("32: Decrement with specified Key A and BACKUP", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32: Decrement with specified Key A and BACKUP (OK)", 1, 5000)
    PrintMyResult(result)

def TestEP000700c():
    global result
    log("--- 32 to 34: Initialize to default")
    send("32 to 34: Initialize to default", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    reset()
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("32 to 34: Read Blocks - Initialize to default (OK)", 1, 5000)
    PrintMyResult(result)
    log("--- 32 to 34: Initialize Blocks")
    send("32 to 34: Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    PrintMyResult(result)
    reset("PT Command (OK)")
    pause(200)
    log("--- 32 to 34: Read Blocks")
    send("32 to 34: Read Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    send("Stop PT Mode")
    pause(200)

def Test1():
    global result
    log(cat("\r\n", "========== TEST1 ==============================================", "\r\n"))
    log(cat("\r\n", "--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1"))
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 1 send 1", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1"))
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 1 send 1", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read Blocks 3 again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)

def Test2():
    global result
    log(cat("\r\n", "========== TEST2 ==============================================", "\r\n"))
    log(cat("\r\n", "--- Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1"))
    send("Decrement Block *Original - minus 1 @ block 16 without BACKUP - Define 2 send 1", tmo=5000)
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 1, 5000)
    reset("Operation Blocks defined less than received ERROR message (FAILED)")
    log(cat("\r\n", "--- Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1"))
    send("Increment Block *Original - plus 1 @ block 16 without BACKUP - Define 2 send 1", tmo=5000)
    result = wait("Operation Blocks defined less than received ERROR message (FAILED)", 1, 5000)
    reset("Operation Blocks defined less than received ERROR message (FAILED)")
    log(cat("\r\n", "--- Read Blocks 3 again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)

def Test3():
    global esult, result
    log(cat("\r\n", "========== TEST3 ==============================================", "\r\n"))
    log(cat("\r\n", "--- Decrement Block *Original - minus 1 @ block 16 with BACKUP"))
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("Read Block Decremented (OK)", 1, 5000)
    log(cat("\r\n", "--- Increment Block *Original - plus 1 @ block 16 with BACKUP"))
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP", tmo=5000)
    esult = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("BACKUP block updated (OK)", 1, 5000)
    log(cat("\r\n", "--- Initialize Blocks"))
    send("Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Initialized Blocks"))
    send("Read 3 Initialized Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    reset("Read Initialized Blocks (OK)")
    log(cat("\r\n", "--- Increment Block *Original - plus 1 @ block 16 with BACKUP"))
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP", tmo=5000)
    esult = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("BACKUP block updated (OK)", 1, 5000)

def Test4():
    global result
    log(cat("\r\n", "========== TEST4 ==============================================", "\r\n"))
    log(cat("\r\n", "--- Decrement Block *Original - minus 1 @ block 16 with BACKUP"))
    send("Decrement Block *Original - minus 1 @ block 16 with BACKUP", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("Read Block Decremented (OK)", 1, 5000)
    log(cat("\r\n", "--- Write Block 18"))
    send("Overwrite backup block 18", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("Overwrite backup block 18 (OK)", 1, 5000)
    send("Increment Block *Original - plus 1 @ block 16 with BACKUP", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Blocks again"))
    send("Read 3 Blocks again", tmo=5000)
    result = wait("BACKUP block updated (OK)", 1, 5000)

def Initialize_Reader():
    global result
    msgbox("Please place MiFare Sample card 308-001 on reader", 0, "Test Step")
    log(cat("\r\n", "--- Turn On Antenna"))
    send("Turn On Antenna", tmo=3000)
    result = wait("Turn On Antenna (OK)", 1, 3000)
    log(cat("\r\n", "--- Start PT Mode"))
    send("Start PT Mode", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Poll for Token"))
    send("Poll for Token")
    pause(200)
    reset()
    log(cat("\r\n", "--- 2C-06"))
    send("2c-06")
    pause(200)
    log(cat("\r\n", "--- Get PCD&PICC Parameters"))
    send("Get PCD&PICC Parameters")
    pause(200)
    reset()
    log(cat("\r\n", "--- Initialize Blocks"))
    send("Initialize Blocks", tmo=5000)
    result = wait("PT Command (OK)", 1, 5000)
    reset("PT Command (OK)")
    log(cat("\r\n", "--- Read 3 Initialized Blocks"))
    send("Read 3 Initialized Blocks", tmo=5000)
    result = wait("Read Initialized Blocks (OK)", 1, 5000)
    reset("Read Initialized Blocks (OK)")

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EP000701")
try:
    Initialize_Reader()
    TestEP000700()
    TestEP000700b()
    TestEP000700c()
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
