import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ADPT006.txt, command body, original frame)
SEQ = {
    "Pass-Through, Start": ("Pass-Through, Start", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "PT Atenna Control, Enable ": ("PT Atenna Control, Enable", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "PT Poll for Token ": ("PT Poll for Token", "2C 40 FF 22", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 FF 22 0C 1B"),
    "Pass-Through Mode, Stop ": ("Pass-Through Mode, Stop", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "PT Atenna Control, Disable ": ("PT Atenna Control, Disable", "28 01 00", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 00 84 3E"),
    "MiFare Auth Sector 0, Block 1": ("MiFare Auth Sector 0, Block 1", "2C 06 01 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8"),
    "MiFare  - Read Sector 0, Blocks 1 & 2": ("MiFare - Read Sector 0, Blocks 1 & 2", "2C 07 72 01", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 72 01 03 62"),
    "MiFare Auth Sector 4, Block 16": ("MiFare Auth Sector 4, Block 16", "2C 06 10 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 10 01 FF FF FF FF FF FF 31 AF"),
    "MiFare  - Read Sector 4, Blocks 16 to 18": ("MiFare - Read Sector 4, Blocks 16 to 18", "2C 07 73 10", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 73 10 00 00"),
    "MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("MiFare Write Sector 0 Block 2 ('00 . . . 00')", "2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 D5 76"),
    "MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("MiFare Write Sector 0 Block 2 ('11 . . . 11')", "2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 85 70"),
    "MiFare 4k - Auth Sector 15, Block 60": ("MiFare 4k - Auth Sector 15, Block 60", "2C 06 3C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 3C 01 FF FF FF FF FF FF 5B 70"),
    "MiFare 4k - Read Sector 15, Blocks 60 to 63": ("MiFare 4k - Read Sector 15, Blocks 60 to 63", "2C 07 74 3C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 74 3C 4E 3A"),
    "MiFare 4k - Read Sector 15, Max Blocks": ("MiFare 4k - Read Sector 15, Max Blocks", "2C 07 7F 3C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 7F 3C 92 C0"),
    "MiFare 4k - Auth Sector 16, Block 64": ("MiFare 4k - Auth Sector 16, Block 64", "2C 06 40 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 40 01 FF FF FF FF FF FF FA CB"),
    "MiFare 4k - Auth Sector 31, Block 124": ("MiFare 4k - Auth Sector 31, Block 124", "2C 06 7C 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 7C 01 FF FF FF FF FF FF AD A0"),
    "MirFare 4k -  Read Sector 38, 15 blocks ": ("MirFare 4k - Read Sector 38, 15 blocks", "2C 07 3F 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 3F 00 D3 68"),
    "Block 242": ("Block 242", "2C 07 31 F2", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 F2 81 84"),
    "Mifare Classic (CT = '03') Read Block 01": ("Mifare Classic (CT = '03') Read Block 01", "2C 07 31 01", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 01 5B FD"),
    "Mifare Ultralight (CT = '04') Read Blcok 01": ("Mifare Ultralight (CT = '04') Read Blcok 01", "2C 07 41 01", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 01 53 A4"),
    "Tag1 Static Get All Data": ("Tag1 Static Get All Data", "2C 40 11", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 01 11 17 00"),
    "Tag1 Static Read a byte 01": ("Tag1 Static Read a byte 01", "2C 40 12 01", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 12 01 7E F4"),
    "Tag1 Static Read a byte 02": ("Tag1 Static Read a byte 02", "2C 40 12 02", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 12 02 4E 97"),
    "Tag1 Static Read a byte 0A": ("Tag1 Static Read a byte 0A", "2C 40 12 0A", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 12 0A CF 9F"),
    "Tag1 Static Read a byte 09": ("Tag1 Static Read a byte 09", "2C 40 12 09", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 12 09 FF FC"),
    "Tag1 Static Write a byte": ("Tag1 Static Write a byte", "2C 40 13 09 F2", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 03 13 09 F2 6C 29"),
    "Tag1 Static Write a byte NE": ("Tag1 Static Write a byte NE", "2C 40 14 0A FF", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 03 14 0A FF 6D 47"),
    "Tag1 Dynamic Read a segment": ("Tag1 Dynamic Read a segment", "2C 40 15 12", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 15 12 C5 31"),
    "Tag1 Dynamic Read 8 bytes": ("Tag1 Dynamic Read 8 bytes", "2C 40 16 01", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 16 01 B2 30"),
    "Tag1 Dynamic Write 8 bytes": ("Tag1 Dynamic Write 8 bytes", "2C 40 17 01 00 01 02 03 04 05 06 07", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 0A 17 01 00 01 02 03 04 05 06 07 86 0E"),
    "Tag1 Dynamic Write 8 bytes NE": ("Tag1 Dynamic Write 8 bytes NE", "2C 40 18 01 00 01 02 03 04 05 06 07", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 0A 18 01 00 01 02 03 04 05 06 07 D0 BF"),
    "Tag2 Read Data(16 bytes)": ("Tag2 Read Data(16 bytes)", "2C 40 21 09", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 21 09 AF 3A"),
    "Tag2 Write Data(4 bytes)": ("Tag2 Write Data(4 bytes)", "2C 40 22 09 11 32 33 35", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 06 22 09 11 32 33 35 C3 3C"),
    "Tag2 Select sect": ("Tag2 Select sect", "2C 40 23 09", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 23 09 C9 58"),
    "Tag3 Read Data": ("Tag3 Read Data", "2C 40 41 01 09 00 01 80 08", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 07 41 01 09 00 01 80 08 F8 E5"),
    "Tag3 Write Data": ("Tag3 Write Data", "2C 40 42 01 09 00 01 80 08 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 17 42 01 09 00 01 80 08 31 32 33 34 35 36 37 38 31 32 33 34 35 36 37 38 D7 31"),
    "Tag4 Command": ("Tag4 Command", "2C 40 81 81 33 44 55 66", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 06 81 81 33 44 55 66 B7 9D"),
    "Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through": ("Pass-Through Mode Start/Stop (2C-01)0 = Stop Pass-Through", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "Poll tag 2": ("Poll tag 2", "2C 40 FF 22", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 FF 22 0C 1B"),
    "Poll tag 3": ("Poll tag 3", "2C 40 FF 22", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 FF 22 0C 1B"),
    "Poll tag 4": ("Poll tag 4", "2C 40 FF 22", "56 69 56 4F 74 65 63 68 32 00 2C 40 00 02 FF 22 0C 1B"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Pass-Through, Start": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "PT Atenna, Enable": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "PT Poll for Token": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 07 0A 11 48 C2 F1 56 01 2E B7",
    "Mifare Read Success": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "MiFare Auth Sector 1": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Mifare Read Block 0-F": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 F0 E2 F4 B7 51 28 04 00 00 00 00 00 21 05 13 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 58",
    "MiFare Write Accepted": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Activate Transaction ": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "Tag1 Static Get All Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 7A 11 48 C2 F1 56 01 00 02 25 00 00 01 02 03 04 05 06 07 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 55 55 AA AA 11 48 06 00 01 60 00 00 00 00 00 00",
    "Tag1 Static Get All Data res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 7A",
    "Tag1 Static Read a byte 01 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 01 F1",
    "Tag1 Static Read a byte 01 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 01",
    "Tag1 Static Read a byte 02 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 02",
    "Tag1 Static Read a byte 02 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 02",
    "Tag1 Static Read a byte 0A Res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 0A",
    "Tag1 Static Read a byte 0A Res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 0A",
    "Tag1 Static Read a byte 09 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 09",
    "Tag1 Static Read a byte 09 res-TW": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 09",
    "Tag1 Static Write a byte res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 09",
    "Tag1 Static Write a byte NE res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 0A",
    "Tag1 Dynamic Read a segment res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 81 12 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag1 Dynamic Write 8 bytes res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 01 00 01 02 03 04 05 06 07",
    "Tag1 Dynamic Write 8 bytes NE res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 01 00 01 02 03 04 05 06 07",
    "Tag1 Dynamic Read 8 bytes res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 09 01 00 F2 FF 03 04 05 06 07",
    "Tag2 Read Data(16 bytes) res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 11 32 33 35 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag2 Write Data(4 bytes) res": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "Tag2 Select sect res": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00",
    "Tag3 Read Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 00 00 01 31 32 33 34 35 36 37 38 31 32 33 34 35",
    "Tag3 Write Data res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00",
    "Tag4 Command res": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 1C",
    "Poll tag 1 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0A",
    "Poll tag 2 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0B",
    "Poll tag 2 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 04",
    "Poll tag 3 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0C",
    "Poll tag 3 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 08",
    "Poll tag 4 res": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 0D",
    "Poll tag 4 res (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
}
RX_ORDER = ["Pass-Through, Start", "PT Atenna, Enable", "PT Poll for Token", "Mifare Read Success", "MiFare Auth Sector 1", "Mifare Read Block 0-F", "MiFare Write Accepted", "Pass Through Stop", "Activate Transaction ", "Tag1 Static Get All Data res", "Tag1 Static Get All Data res-TW", "Tag1 Static Read a byte 01 res", "Tag1 Static Read a byte 01 res-TW", "Tag1 Static Read a byte 02 res", "Tag1 Static Read a byte 02 res-TW", "Tag1 Static Read a byte 0A Res", "Tag1 Static Read a byte 0A Res-TW", "Tag1 Static Read a byte 09 res", "Tag1 Static Read a byte 09 res-TW", "Tag1 Static Write a byte res", "Tag1 Static Write a byte NE res", "Tag1 Dynamic Read a segment res", "Tag1 Dynamic Write 8 bytes res", "Tag1 Dynamic Write 8 bytes NE res", "Tag1 Dynamic Read 8 bytes res", "Tag2 Read Data(16 bytes) res", "Tag2 Write Data(4 bytes) res", "Tag2 Select sect res", "Tag3 Read Data res", "Tag3 Write Data res", "Tag4 Command res", "Poll tag 1 res", "Poll tag 2 res", "Poll tag 2 res (NEO2)", "Poll tag 3 res", "Poll tag 3 res (NEO2)", "Poll tag 4 res", "Poll tag 4 res (NEO2)"]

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
#  Converted from ADPT006.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ADPT006"
resultIgnore = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT006")
try:
    reset()
    log("--- Pass-Through, Start")
    send(" Pass-Through, Start", tmo=10000)
    result = wait("Pass-Through, Start", 1, 10000)
    if vb_ne(result, 0):
        msgbox("Place tag 1 card on reader before pressing OK", 0, "Advanced PassThrough")
        pause(200)
        log("\r\n")
        reset()
        log("--- Poll tag 1")
        send(" PT Poll for Token ", tmo=10000)
        result = wait("Poll tag 1 res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Get All Data")
        send(" Tag1 Static Get All Data", tmo=10000)
        result = wait("Tag1 Static Get All Data res-TW", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Read a byte 01 ")
        send(" Tag1 Static Read a byte 01 ", tmo=10000)
        result = wait("Tag1 Static Read a byte 01 res-TW", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Read a byte 02")
        send(" Tag1 Static Read a byte 02", tmo=10000)
        result = wait("Tag1 Static Read a byte 02 res-TW", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Read a byte 0A")
        send(" Tag1 Static Read a byte 0A", tmo=10000)
        result = wait("Tag1 Static Read a byte 0A res-TW", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Read a byte 09")
        send(" Tag1 Static Read a byte 09", tmo=10000)
        result = wait("Tag1 Static Read a byte 09 res-TW", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Write a byte")
        send(" Tag1 Static Write a byte", tmo=10000)
        result = wait("Tag1 Static Write a byte res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Static Write a byte NE")
        send(" Tag1 Static Write a byte NE", tmo=10000)
        result = wait("Tag1 Static Write a byte NE res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Dynamic Read a segment")
        send(" Tag1 Dynamic Read a segment", tmo=10000)
        result = wait("Tag1 Dynamic Read a segment res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Dynamic Write 8 bytes")
        send(" Tag1 Dynamic Write 8 bytes", tmo=10000)
        result = wait("Tag1 Dynamic Write 8 bytes res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        log("\r\n")
        reset()
        log("--- Tag1 Dynamic Write 8 bytes NE")
        send(" Tag1 Dynamic Write 8 bytes NE", tmo=10000)
        result = wait("Tag1 Dynamic Write 8 bytes NE res", 1, 10000)
    if vb_ne(result, 0):
        msgbox("Place tag 2 card on reader before pressing OK", 0, "Advanced PassThrough")
        pause(200)
        reset()
        log("\r\n")
        log("--- Poll tag 2")
        send(" Poll tag 2 ", tmo=10000)
        result = wait("Poll tag 2 res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag2 Write Data(4 bytes)")
        send(" Tag2 Write Data(4 bytes)", tmo=10000)
        result = wait("Tag2 Write Data(4 bytes) res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag2 Read Data(16 bytes)")
        send(" Tag2 Read Data(16 bytes)", tmo=10000)
        result = wait("Tag2 Read Data(16 bytes) res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag2 Select sect")
        send(" Tag2 Select sect", tmo=10000)
        result = wait("Tag2 Select sect res", 1, 10000)
    if vb_ne(result, 0):
        msgbox("Place tag 3 card on reader before pressing OK", 0, "Advanced PassThrough")
        pause(200)
        reset()
        log("\r\n")
        log("--- Poll tag 3 ")
        send(" Poll tag 3 ", tmo=10000)
        result = wait("Poll tag 3 res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag3 Write Data")
        send(" Tag3 Write Data", tmo=10000)
        result = wait("Tag3 Write Data res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag3 Read Data")
        send(" Tag3 Read Data", tmo=10000)
        result = wait("Tag3 Read Data res", 1, 10000)
    if vb_ne(result, 0):
        msgbox("Place tag 4 card on reader before pressing OK", 0, "Advanced PassThrough")
        pause(200)
        reset()
        log("\r\n")
        log("--- Poll tag 4 ")
        send(" Poll tag 4 ", tmo=10000)
        result = wait("Poll tag 4 res", 1, 10000)
    if vb_ne(result, 0):
        pause(200)
        reset()
        log("\r\n")
        log("--- Tag4 Command")
        send(" Tag4 Command", tmo=10000)
        result = wait("Tag4 Command res", 1, 10000)
    pause(200)
    reset()
    log("\r\n")
    log("--- Pass-Through Mode, Stop ")
    send(" Pass-Through Mode, Stop ", tmo=10000)
    resultIgnore = wait("Pass-Through, Start", 1, 10000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
