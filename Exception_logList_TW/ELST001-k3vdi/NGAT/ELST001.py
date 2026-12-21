import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ELST001.txt, command body, original frame)
SEQ = {
    "Act Trans Normal (enable trans log)": ("Act Trans Normal (enable trans log)", "02 01 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 00 DF 11 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 24 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 00 DF 11 01 01 8A 70"),
    "Act Trans Force online  (enable trans log)": ("Act Trans Force online (enable trans log)", "02 01 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 01 DF 11 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 24 0F 9F 02 06 00 00 00 00 01 00 9C 01 00 9A 03 09 02 11 9F 21 03 10 20 30 5F 57 01 00 DF 22 01 01 DF 11 01 01 DB DA"),
    "Continued Trans for online Authn (Approved)": ("Continued Trans for online Authn (Approved)", "02 06 00 8A 02 30 30", "56 69 56 4F 74 65 63 68 32 00 02 06 00 05 00 8A 02 30 30 85 A8"),
    "Continued Trans for online Authn (declined)": ("Continued Trans for online Authn (declined)", "02 06 00 8A 02 30 35", "56 69 56 4F 74 65 63 68 32 00 02 06 00 05 00 8A 02 30 35 20 F8"),
    "Continued Trans for online verification (successful online pin request)": ("Continued Trans for online verification (successful online pin request)", "02 07 00 27 71 1C 16 CB 25 7F 8E", "56 69 56 4F 74 65 63 68 32 00 02 07 00 09 00 27 71 1C 16 CB 25 7F 8E 0C 84"),
    "Continued Trans for online verification (pin request cancelled)": ("Continued Trans for online verification (pin request cancelled)", "02 07 01", "56 69 56 4F 74 65 63 68 32 00 02 07 00 01 01 9C FD"),
    "Cancel transaction (05-01)": ("Cancel transaction (05-01)", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "Get EMV Transaction Log Status (84-00)": ("Get EMV Transaction Log Status (84-00)", "84 00", "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 2E 73"),
    "Delete All Entries from EMV Transaction Log (84-01)": ("Delete All Entries from EMV Transaction Log (84-01)", "84 01", "56 69 56 4F 74 65 63 68 32 00 84 01 00 00 1E 44"),
    "Get EMV Transaction Log (84-02)": ("Get EMV Transaction Log (84-02)", "84 02 40 80", "56 69 56 4F 74 65 63 68 32 00 84 02 00 02 40 80 01 2E"),
    "Add Entry to EMV Revocation List (84-04) - TEST": ("Add Entry to EMV Revocation List (84-04) - TEST", "84 04 A0 00 00 99 99 E1 01 43 94", "56 69 56 4F 74 65 63 68 32 00 84 04 00 09 A0 00 00 99 99 E1 01 43 94 0E 05"),
    "Add Entry to EMV Revocation List (84-04) - VISA": ("Add Entry to EMV Revocation List (84-04) - VISA", "84 04 A0 00 00 00 03 50 01 44 55", "56 69 56 4F 74 65 63 68 32 00 84 04 00 09 A0 00 00 00 03 50 01 44 55 F3 34"),
    "Add Entry to EMV Revocation List (84-04) - MC": ("Add Entry to EMV Revocation List (84-04) - MC", "84 04 A0 00 00 00 04 FE 09 23 55", "56 69 56 4F 74 65 63 68 32 00 84 04 00 09 A0 00 00 00 04 FE 09 23 55 17 20"),
    "Get EMV Revocation Log Status (84-03)": ("Get EMV Revocation Log Status (84-03)", "84 03", "56 69 56 4F 74 65 63 68 32 00 84 03 00 00 7E 2A"),
    "Delete Entry from EMV Revocation List (84-05) TEST": ("Delete Entry from EMV Revocation List (84-05) TEST", "84 05 A0 00 00 99 99 E1", "56 69 56 4F 74 65 63 68 32 00 84 05 00 06 A0 00 00 99 99 E1 75 D2"),
    "Delete Entry from EMV Revocation List (84-05) VISA": ("Delete Entry from EMV Revocation List (84-05) VISA", "84 05 A0 00 00 00 03 50", "56 69 56 4F 74 65 63 68 32 00 84 05 00 06 A0 00 00 00 03 50 07 74"),
    "Delete Entry from EMV Revocation List (84-05) MC": ("Delete Entry from EMV Revocation List (84-05) MC", "84 05 A0 00 00 00 04 FE", "56 69 56 4F 74 65 63 68 32 00 84 05 00 06 A0 00 00 00 04 FE B4 B9"),
    "Delete All Entries from EMV Revocation List (84-06)": ("Delete All Entries from EMV Revocation List (84-06)", "84 06", "56 69 56 4F 74 65 63 68 32 00 84 06 00 00 8E C1"),
    "Get EMV Revocation List (84-07)": ("Get EMV Revocation List (84-07)", "84 07 40 80 00 00", "56 69 56 4F 74 65 63 68 32 00 84 07 00 04 40 80 00 00 EA 81"),
    "Get EMV Exception Log Status (84-08)": ("Get EMV Exception Log Status (84-08)", "84 08", "56 69 56 4F 74 65 63 68 32 00 84 08 00 00 8F DA"),
    "Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b": ("Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b", "84 09 08 47 61 73 90 01 01 00 10 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1"),
    "Add Entry to EMV Exception List (84-09) - HSIEN VISA": ("Add Entry to EMV Exception List (84-09) - HSIEN VISA", "84 09 08 40 05 57 80 00 03 86 63 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 67 1D"),
    "Add Entry to EMV Exception List (84-09) - CUBIC VISA": ("Add Entry to EMV Exception List (84-09) - CUBIC VISA", "84 09 08 41 76 66 22 20 00 01 91 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 39 2A"),
    "Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b": ("Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b", "84 0A 08 47 61 73 90 01 01 00 10 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 0A 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 A7 32"),
    "Delete Entry from EMV Exception List (84-0A) - HSIEN VISA": ("Delete Entry from EMV Exception List (84-0A) - HSIEN VISA", "84 0A 08 40 05 57 80 00 03 86 63 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 0A 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 42 FE"),
    "Delete Entry from EMV Exception List (84-0A) - CUBIC VISA": ("Delete Entry from EMV Exception List (84-0A) - CUBIC VISA", "84 0A 08 41 76 66 22 20 00 01 91 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 0A 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 1C C9"),
    "Delete All Entries from EMV Exception List (84-0B)": ("Delete All Entries from EMV Exception List (84-0B)", "84 0B", "56 69 56 4F 74 65 63 68 32 00 84 0B 00 00 DF 83"),
    "Get EMV Exception List (84-0C)": ("Get EMV Exception List (84-0C)", "84 0C 40 80 00 00", "56 69 56 4F 74 65 63 68 32 00 84 0C 00 04 40 80 00 00 C5 CA"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1": ("Raw 84 09 08 47 61 73 90 01 01 00 10 FF FF 01", "84 09 08 47 61 73 90 01 01 00 10 FF FF 01", "56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Add or Del Entry of EMV R or E List resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 00 73 2E",
    "Get R or E log status with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 00 0C 1D 05",
    "Get R or E log status with 2 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 00 0C F3 D7",
    "Get R or E log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 00 0C 59 86",
    "Get R or E list with no record resp": "56 69 56 4F 74 65 63 68 32 00 84 0A 00 04 00 08 00 03 A7 E4",
    "Get R or E list with no record resp for K3vdi": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 00 00 00 00 0C B7 54",
    "Get R or E list with no record resp for K3vdi (NEO2)": "56 69 56 4F 74 65 63 68 32 00 84 60 00 00",
    "Get R list with record TESTand VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 03 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 03 00 00 00 50 01 44 55 A0 00 00 00 04 00 00 00 FE 09 23 55 52 16",
    "Get R list with record TEST and VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 03 00 00 00 50 01 44 55 88 B9",
    "Get R list with record TEST resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 4E F5",
    "Get R list with record TEST and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 99 99 00 00 00 E1 01 43 94 A0 00 00 00 04 00 00 00 FE 09 23 55 3C 91",
    "Get R list with record VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 00 03 00 00 00 50 01 44 55 E6 B3",
    "Get R list with record VISA and MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 02 00 00 00 0C A0 00 00 00 03 00 00 00 50 01 44 55 A0 00 00 00 04 00 00 00 FE 09 23 55 56 19",
    "Get R list with record MC resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 01 00 00 00 0C A0 00 00 00 04 00 00 00 FE 09 23 55 52 9B",
    "Get E list with record EMV Contact V2CA0160100v4.1b resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 30 00 00 00 03 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 08 47 61 73 90 01 01 00 10 FF FF 01",
    "Get E list with record EMV Contact HSIEN VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact HSIEN VISA and CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 24 00 00 00 02 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01 08 40 05 57 80 00 03 86 63 FF FF 01",
    "Get E list with record EMV Contact CUBIC VISA resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 18 00 00 00 01 00 00 00 00 00 00 00 0C 08 41 76 66 22 20 00 01 91 FF FF 01",
    "Trans resp with request online authn": "56 69 56 4F 74 65 63 68 32 00 02 30",
    "Continued Trans resp with status code 00h (approved)": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "Continued Trans resp with status code 36h (declined)": "56 69 56 4F 74 65 63 68 32 00 02 36",
    "Get trans log status with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 01 00 00 01 58 34 45",
    "Get trans log status with 2 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 02 00 00 01 58 DA 97",
    "Get trans log status with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 00 0C 00 00 00 00 00 00 00 03 00 00 01 58 70 C6",
    "Get trans log list with 1 record resp": "56 69 56 4F 74 65 63 68 32 00 84 00 01 64 00 00 00 01 00 00 00 00 00 00 01 58",
    "Get trans log list with 2 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 02 BC 00 00 00 02 00 00 00 00 00 00 01 58",
    "Get trans log list with 3 records resp": "56 69 56 4F 74 65 63 68 32 00 84 00 04 14 00 00 00 03 00 00 00 00 00 00 01 58",
}
RX_ORDER = ["Add or Del Entry of EMV R or E List resp", "Get R or E log status with no record resp", "Get R or E log status with 1 record resp", "Get R or E log status with 2 record resp", "Get R or E log status with 3 records resp", "Get R or E list with no record resp", "Get R or E list with no record resp for K3vdi", "Get R or E list with no record resp for K3vdi (NEO2)", "Get R list with record TESTand VISA and MC resp", "Get R list with record TEST and VISA resp", "Get R list with record TEST resp", "Get R list with record TEST and MC resp", "Get R list with record VISA resp", "Get R list with record VISA and MC resp", "Get R list with record MC resp", "Get E list with record EMV Contact V2CA0160100v4.1b resp", "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp", "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2", "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp", "Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2", "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp", "Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2", "Get E list with record EMV Contact HSIEN VISA resp", "Get E list with record EMV Contact HSIEN VISA and CUBIC VISA resp", "Get E list with record EMV Contact CUBIC VISA resp", "Trans resp with request online authn", "Continued Trans resp with status code 00h (approved)", "Continued Trans resp with status code 36h (declined)", "Get trans log status with 1 record resp", "Get trans log status with 2 records resp", "Get trans log status with 3 records resp", "Get trans log list with 1 record resp", "Get trans log list with 2 records resp", "Get trans log list with 3 records resp"]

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
#  Converted from ELST001.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ELST001"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ELST001")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    result = 1
    log("Add an entry to initiate the exception log list")
    send("", "56 69 56 4F 74 65 63 68 32 00 84 09 00 0C 08 47 61 73 90 01 01 00 10 FF FF 01 82 D1", "H")
    pause(1200)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Delete All Entries from EMV Exception List (84-0B)"))
        send("Delete All Entries from EMV Exception List (84-0B)", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with no record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("Get R or E list with no record resp for K3vdi", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b"))
        send("Add Entry to EMV Exception List (84-09) - EMV Contact V2CA0160100v4.1b", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with 1 record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=10000)
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Add Entry to EMV Exception List (84-09) - HSIEN VISA"))
        send("Add Entry to EMV Exception List (84-09) - HSIEN VISA", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with 2 record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=1200)
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp", 1, 1200)
        if vb_eq(result, 0):
            result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA resp 2", 1, 1200)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Add Entry to EMV Exception List (84-09) - CUBIC VISA"))
        send("Add Entry to EMV Exception List (84-09) - CUBIC VISA", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with 3 records resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=1200)
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp", 1, 1200)
        if vb_eq(result, 0):
            result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and HSIEN VISA and CUBIC VISA resp 2", 1, 1200)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Delete Entry from EMV Exception List (84-0A) - HSIEN VISA"))
        send("Delete Entry from EMV Exception List (84-0A) - HSIEN VISA", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with 2 record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=1200)
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp", 1, 1200)
        if vb_eq(result, 0):
            result = wait("Get E list with record EMV Contact V2CA0160100v4.1b and CUBIC VISA resp 2", 1, 1200)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Delete Entry from EMV Exception List (84-0A) - CUBIC VISA"))
        send("Delete Entry from EMV Exception List (84-0A) - CUBIC VISA", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with 1 record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=10000)
        result = wait("Get E list with record EMV Contact V2CA0160100v4.1b resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b"))
        send("Delete Entry from EMV Exception List (84-0A) - EMV Contact V2CA0160100v4.1b", tmo=10000)
        result = wait("Add or Del Entry of EMV R or E List resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception Log Status (84-08)"))
        send("Get EMV Exception Log Status (84-08)", tmo=10000)
        result = wait("Get R or E log status with no record resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "\r\n", "--- Get EMV Exception List (84-0C)"))
        send("Get EMV Exception List (84-0C)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("Get R or E list with no record resp for K3vdi", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("Get R or E list with no record resp for K3vdi (NEO2)", 1, 10000)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
