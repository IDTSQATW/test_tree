import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EMA0501.txt, command body, original frame)
SEQ = {
    "Ping (18-01)": ("Ping (18-01)", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "Get firmware version  Protocol 2 (29-00) ": ("Get firmware version Protocol 2 (29-00)", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "Set Param to Default (04-09)": ("Set Param to Default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Get Params (03-02)": ("Get Params (03-02)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Clean the flash  (04-F0)": ("Clean the flash (04-F0)", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "Encrypted Output Data Parameter Default": ("Encrypted Output Data Parameter Default", "04 00 FF EE 1D 05 06 04 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 0C 31 41 2A"),
    "PrePAN1PosPAN1MaskAscii4FMaskHex0D": ("PrePAN1PosPAN1MaskAscii4FMaskHex0D", "04 00 FF EE 1D 05 01 01 4F 0D 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 01 01 4F 0D 31 7A B2"),
    "PrePAN 00 04 2A 0C 31": ("PrePAN 00 04 2A 0C 31", "04 00 FF EE 1D 05 00 04 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 00 04 2A 0C 31 C4 E7"),
    "PrePAN 02 04 2A 0C 31": ("PrePAN 02 04 2A 0C 31", "04 00 FF EE 1D 05 02 04 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 02 04 2A 0C 31 47 A3"),
    "PrePAN 06 04 2A 0C 31": ("PrePAN 06 04 2A 0C 31", "04 00 FF EE 1D 05 06 04 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 0C 31 41 2A"),
    "Expire date 06 04 2A 0C 31": ("Expire date 06 04 2A 0C 31", "04 00 FF EE 1D 05 06 04 2A 0C 30", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 0C 30 60 3A"),
    "ERROR 07 04 2A 0C 31": ("ERROR 07 04 2A 0C 31", "04 00 FF EE 1D 05 07 04 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 07 04 2A 0C 31 10 80"),
    "PosPAN 06 00 2A 0C 31": ("PosPAN 06 00 2A 0C 31", "04 00 FF EE 1D 05 06 00 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 00 2A 0C 31 B0 E0"),
    "PosPAN 06 02 2A 0C 31": ("PosPAN 06 02 2A 0C 31", "04 00 FF EE 1D 05 06 02 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 02 2A 0C 31 D8 0D"),
    "PosPAN 06 05 2A 0C 31": ("PosPAN 06 05 2A 0C 31", "04 00 FF EE 1D 05 06 05 2A 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 05 2A 0C 31 F5 5C"),
    "MaskAscii 06 04 20 0C 31": ("MaskAscii 06 04 20 0C 31", "04 00 FF EE 1D 05 06 04 20 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 20 0C 31 80 ED"),
    "MaskAscii 06 04 7E 0C 31": ("MaskAscii 06 04 7E 0C 31", "04 00 FF EE 1D 05 06 04 7E 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 7E 0C 31 4F A8"),
    "MaskAscii 06 04 7F 0C 31": ("MaskAscii 06 04 7F 0C 31", "04 00 FF EE 1D 05 06 04 7F 0C 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 7F 0C 31 7F 9F"),
    "MaskHex 06 04 2A 0A 31": ("MaskHex 06 04 2A 0A 31", "04 00 FF EE 1D 05 06 04 2A 0A 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 0A 31 E7 80"),
    "MaskHex 06 04 2A 0F 31": ("MaskHex 06 04 2A 0F 31", "04 00 FF EE 1D 05 06 04 2A 0F 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 0F 31 12 7F"),
    "MaskHex 06 04 2A 4B 31": ("MaskHex 06 04 2A 4B 31", "04 00 FF EE 1D 05 06 04 2A 4B 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF EE 1D 05 06 04 2A 4B 31 1A BE"),
    "Set MSR Secure Parameters (C7-38)- 08": ("Set MSR Secure Parameters (C7-38)- 08", "C7 38 DF DE 04 01 08", "56 69 56 4F 74 65 63 68 32 00 C7 38 00 05 DF DE 04 01 08 61 39"),
    "Get MSR Secure Parameters (C7-39)": ("Get MSR Secure Parameters (C7-39)", "C7 39 DF DE 04", "56 69 56 4F 74 65 63 68 32 00 C7 39 00 03 DF DE 04 64 62"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Erase All Key (83-00)": ("Erase All Key (83-00)", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext Key - command 1 (80-00)": ("Load Plaintext Key - command 1 (80-00)", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext Key - command 2  (80-00)": ("Load Plaintext Key - command 2 (80-00)", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load Encrypted KPK (80-01)": ("Load Encrypted KPK (80-01)", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Enter DUKPT Key (81-00)": ("Enter DUKPT Key (81-00)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "Enable Data Encryption  (C7-36)": ("Enable Data Encryption (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "Dis-able Data Encryption (C7-36)": ("Dis-able Data Encryption (C7-36)", "C7 36 00", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 00 A7 0F"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 C6 5B"),
    "Poll on Demand (01-01)": ("Poll on Demand (01-01)", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst Off (04-00)": ("Burst Off (04-00)", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "60-10": ("60-10", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Set MSR Secure Parameters (C7-38) Default successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set Encrypted Output Data Parameter - Incorrect": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00 45 E6",
    "GET Encrypted Output Data Parameter - 04 04 2A 0C 31": "FF EE 1D 05 04 04 2A 0C 31",
    "GET Encrypted Output Data Parameter - 01 01 4F 0D 31": "FF EE 1D 05 01 01 4F 0D 31",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 10",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 04",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 02",
    "tag 57 pan=12": "57 A1 0F 47 61 73 CC CC CC D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=12": "DF 4C 06 47 61 73 CC CC CC",
    "tag 57 pan=13": "57 A1 10 47 61 73 CC CC CC 0D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=13": "DF 4C 07 47 61 73 CC CC CC 0F",
    "tag 57 pan=14": "57 A1 10 47 61 73 CC CC CC 00 D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=14": "DF 4C 07 47 61 73 CC CC CC 00",
    "tag 57 pan=15": "57 A1 11 47 61 73 CC CC CC 00 1D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=15": "DF 4C 08 47 61 73 CC CC CC 00 1F",
    "tag 57 pan=16": "57 A1 11 47 61 73 CC CC CC 00 10 D2 01 22 01 CC CC CC CC CC",
    "tag DF4C pan=16": "DF 4C 08 47 61 73 CC CC CC 00 10",
    "tag 57 pan=19": "57 A1 13 47 61 73 CC CC CC 00 10 77 7D 20 12 20 1C CC CC CC CC CC",
    "tag DF4C pan=19": "DF 4C 0A 47 61 73 CC CC CC 00 10 77 7F",
}
RX_ORDER = ["Set MSR Secure Parameters (C7-38) Default successfully", "Set Encrypted Output Data Parameter (Default) successfully", "Set Encrypted Output Data Parameter - Incorrect", "GET Encrypted Output Data Parameter - 04 04 2A 0C 31", "GET Encrypted Output Data Parameter - 01 01 4F 0D 31", "Erase all key successfully", "Set encryption type successfully", "Check encryption - TDES", "Check encryption - AES", "Load Plaintext Key successfully", "Load DUKPT Key successfully", "Data Encryption disable", "Data Encryption enable", "Poll mode response", "Burst mode response", "60-xx 63 status", "60-10 00 10", "60-11 00 04", "60-12 00 02", "tag 57 pan=12", "tag DF4C pan=12", "tag 57 pan=13", "tag DF4C pan=13", "tag 57 pan=14", "tag DF4C pan=14", "tag 57 pan=15", "tag DF4C pan=15", "tag 57 pan=16", "tag DF4C pan=16", "tag 57 pan=19", "tag DF4C pan=19"]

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
#  Converted from EMA0501.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EMA0501"
countf = EMPTY
i = EMPTY
r2 = EMPTY
r3 = EMPTY

def precondition():
    global result
    log(cat("\r\n", "\r\n", "--- Erase all Key"))
    send("Erase All Key (83-00)", tmo=10000)
    result = wait("Erase all key successfully", 1, 10000)
    pause(300)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- 1-use AES to encrypt (C7-32)"))
        send("1-use AES to encrypt (C7-32)", tmo=10000)
        result = wait("Set encryption type successfully", 1, 10000)
        pause(300)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Load Plaintext Key - command 1 (80-00)"))
        send("Load Plaintext Key - command 1 (80-00)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 1, 10000)
        pause(400)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Load Plaintext Key - command 2  (80-00)"))
        send("Load Plaintext Key - command 2  (80-00)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 1, 10000)
        pause(400)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Load Encrypted KPK (80-01)"))
        send("Load Encrypted KPK (80-01)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 1, 10000)
        pause(400)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Enter DUKPT Key (81-00)"))
        send("Enter DUKPT Key (81-00)", tmo=10000)
        result = wait("Load DUKPT Key successfully", 1, 10000)
        pause(400)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Enable Data Encryption  (C7-36)"))
        send("Enable Data Encryption  (C7-36)", tmo=10000)
        result = wait("Data Encryption enable", 1, 10000)
        pause(300)
    if vb_ne(result, 0):
        log(cat("\r\n", "--- Set MSR Secure Parameters (C7-38)- 08 (Default)"))
        send("Set MSR Secure Parameters (C7-38)- 08", tmo=10000)
        result = wait("Set MSR Secure Parameters (C7-38) Default successfully", 1, 10000)
        pause(300)

def POM():
    global result
    log(cat("\r\n", "\r\n", "--- Poll on Demand"))
    send("Poll on Demand (01-01)", tmo=10000)
    result = wait("Poll mode response", 1, 10000)
    pause(300)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Burst Off"))
        send("Burst Off (04-00)", tmo=10000)
        result = wait("Burst mode response", 1, 10000)
        pause(300)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0501")
try:
    reset()
    if vb_ne(result, 0):
        reset()
        log("--- Tag FFEE1D = 06 04 2A 0C 31 (Default)")
        send("Encrypted Output Data Parameter Default", tmo=10000)
        result = wait("Set Encrypted Output Data Parameter (Default) successfully", 1, 10000)
    if vb_ne(result, 0):
        POM()
    if vb_ne(result, 0):
        precondition()
    if vb_ne(result, 0):
        countf = 0
        i = 2
        _t1_end = vb_num(9)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            reset()
            log("\r\n")
            log(cat("--- 60-10 Contact Start Transaction >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> ", "PAN = 1", i))
            send("60-10", tmo=10000)
            result = wait("60-xx 63 status", 1, 10000)
            if vb_ne(result, 0):
                msgbox(cat("Click OK, insert card (EMV Test Card, T=0 -- PAN = 1", i, ")"), 0)
                result = wait("60-10 00 10", 1, 20000)
                r2 = wait(cat("tag 57 pan=1", i), 1, 3000)
                r3 = wait(cat("tag DF4C pan=1", i), 1, 3000)
                if truthy(vb_or(vb_or(vb_eq(result, 0), vb_eq(r2, 0)), vb_eq(r3, 0))):
                    countf = vb_add(countf, 1)
                if vb_eq(result, 0):
                    log(cat("\r\n", "** RX format...FAIL"))
                if vb_eq(r2, 0):
                    log(cat("\r\n", "** Tag 57...FAIL"))
                if vb_eq(r3, 0):
                    log(cat("\r\n", "** Tag DF4C...FAIL"))
                pause(1000)
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- 60-11 Contact Authenticate Transaction")
                send("60-11", tmo=10000)
                result = wait("60-xx 63 status", 1, 10000)
                if vb_ne(result, 0):
                    result = wait("60-11 00 04", 1, 20000)
                    r2 = wait(cat("tag DF4C pan=1", i), 1, 3000)
                    if truthy(vb_or(vb_eq(result, 0), vb_eq(r2, 0))):
                        countf = vb_add(countf, 1)
                    if vb_eq(result, 0):
                        log(cat("\r\n", "** RX format...FAIL"))
                    if vb_eq(r2, 0):
                        log(cat("\r\n", "** Tag DF4C...FAIL"))
                    pause(1000)
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log("--- 60-12 Contact Apply Host Response")
                    send("60-12", tmo=10000)
                    result = wait("60-xx 63 status", 1, 10000)
                    if vb_ne(result, 0):
                        result = wait("60-12 00 02", 1, 20000)
                        r2 = wait(cat("tag DF4C pan=1", i), 1, 3000)
                        if truthy(vb_or(vb_eq(result, 0), vb_eq(r2, 0))):
                            countf = vb_add(countf, 1)
                        if vb_eq(result, 0):
                            log(cat("\r\n", "** RX format...FAIL"))
                        if vb_eq(r2, 0):
                            log(cat("\r\n", "** Tag DF4C...FAIL"))
                        pause(1000)
                        msgbox("Remove card, click OK", 0)
            if vb_eq(result, 0):
                send("05-01")
                pause(2000)
                msgbox("Remove card, click OK", 0)
            if vb_eq(i, 6):
                i = 8
            i = vb_num(i) + _t1_step
    if vb_ne(countf, 0):
        result = 0
    log(cat("\r\n", "\r\n", "FAIL items: ", countf))
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
