import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EDMA04-1.txt, command body, original frame)
SEQ = {
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "burst mode off": ("burst mode off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "02-40": ("02-40", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 5E 34"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 DF 7D"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Data Encryption disable  (C7-36)": ("Data Encryption disable (C7-36)", "C7 36 00", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 00 A7 0F"),
    "04-00-----DFEF4B 1": ("04-00-----DFEF4B 1", "04 00 DF EF 4B 03 64 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 64 00 00 A6 03"),
    "04-00-----DFEF4B 2": ("04-00-----DFEF4B 2", "04 00 DF EF 4B 03 52 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 52 00 00 A3 74"),
    "04-00-----DFEF4B 3": ("04-00-----DFEF4B 3", "04 00 DF EF 4B 03 49 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 49 00 00 31 C7"),
    "04-00-----DFEF4B 4": ("04-00-----DFEF4B 4", "04 00 DF EF 4B 03 76 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 76 00 00 A5 2E"),
    "04-00-----DFEF4B 5": ("04-00-----DFEF4B 5", "04 00 DF EF 4B 03 6D 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 6D 00 00 37 9D"),
    "04-00-----DFEF4B 6": ("04-00-----DFEF4B 6", "04 00 DF EF 4B 03 5B 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 5B 00 00 32 EA"),
    "04-00-----DFEF4B 7": ("04-00-----DFEF4B 7", "04 00 DF EF 4B 03 7F 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 7F 00 00 34 B0"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ACT response - iso4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 F5 00 01 50 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 70 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 F6 1F BF 40 DA 13 1E 93 DE 69 61 8C 59 84 AA 75 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 34 35 34 37 35 37 2A 2A 2A 2A 2A 2A 30 30 30 30 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Tag 9F39": "9F 39 01 90",
    "Tag FFEE01": "FF EE 01 ?? DF 30 01 0C",
    "Tag DFEE26": "DF EE 26 01 CA",
    "DFEF4C 1": "DF EF 4C 06 4C 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 50 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 7C 03 87 93 75 85 9B D3 8B FC 81 58 4F 7D EE C6",
    "DFEF4C 2": "DF EF 4C 06 00 26 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 C6 74 07 E1 E7 5A 26 0C 84 30 70 6F 77 B9 7A 45",
    "DFEF4C 3": "DF EF 4C 06 00 00 68 00 00 00",
    "DFEF4D 3": "DF EF 4D 70 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 29 02 AD DF 48 D8 EE 04 0D FD EA 8A CD 29 BC 9C",
    "DFEF4C 4": "DF EF 4C 06 4C 26 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 80 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 00 67 80 8A B5 E4 38 E7 9C 5F 03 1C 54 0B 71 7F 23 B6 29 F8 B1 66 4D 21 BC C0 CC 2A 06 51 62 7D A3 91 8F BB 68 C6 90 8F 7C 0C 24 19 A2 30 B1 AA AC 03 57 96 BE B9 ED EB F1 0A 9D F6 FE D1 72 AF",
    "DFEF4C 5": "DF EF 4C 06 4C 00 68 00 00 00",
    "DFEF4D 5": "DF EF 4D C0 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 C8 7D FE D9 02 41 08 37 A0 32 C0 2E 17 2F CD 3C D5 27 AD 74 C1 CE 99 FB 30 1D A8 32 98 F9 44 12 1B F2 92 41 40 10 2D DA 28 4E 22 83 74 F8 14 A6 61 38 DE 47 A0 7E BB 8D 35 22 53 77 36 3F B2 81 7D 6A 53 17 59 2D 6D 96 ED CB 8F F2 FE C0 92 91 AE 9D 74 A1 39 A2 F6 9B F7 B6 46 16 EC 7C 21 B4 B6 59 BE 4F CA 86 36 C7 FB 7E 82 E3 B0 29 04 38 04 53 CE 0E 9A BD 7E 0D D9 95 2F FE C0 E4 DF 65",
    "DFEF4C 6": "DF EF 4C 06 00 26 68 00 00 00",
    "DFEF4D 6": "DF EF 4D 90 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 70 66 C7 B4 C2 33 B5 D8 9E D7 C4 46 CB 61 1C 26 2A 7B 35 46 05 7A 3F B4 18 9D 88 93 C4 8F B7 58 A9 D2 EF C3 E5 8F 8D 1B DB D0 0C 2A 54 C0 E8 6F 3E 4E CC 39 E8 5C 19 91 04 EA 46 04 8D 87 61 4F 94 4A 0D 93 0A 81 F5 A9 8E 71 99 40 33 30 E2 E1 08 39 6C 0B 37 13 AF 2A A3 4B 89 AB 27 D0 E4 25 56 96 9C 0E 87 6F CA 2F 88 A4 89 43 B0 E9 9E 5D",
    "DFEF4C 7": "DF EF 4C 06 4C 26 68 00 00 00",
    "DFEF4D 7": "DF EF 4D E0 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 00 67 80 8A B5 E4 38 E7 9C 5F 03 1C 54 0B 71 7F 23 B6 29 F8 B1 66 4D 21 BC C0 CC 2A 06 51 62 7D A3 91 8F BB 68 C6 90 8F 7C 0C 24 19 A2 30 B1 AA E0 44 24 84 39 FE C1 BD C0 62 13 34 52 CB D8 68 A2 9A F2 C4 D7 45 8E FA 37 F5 33 5F 06 E0 9C 5B 7E 33 2E 7E 7A 9A A1 8C B8 C7 5C 21 67 05 AF E4 51 ED 79 98 06 0D 57 37 9C D5 CE 3D 3D 10 5E 5D D9 03 32 F2 37 0B 76 3A 43 29 65 E5 83 26 BF 45 53 55 4F FF DF C6 4C 82 A6 10 AF 59 C8 8D 39 D3 63 FB 6A 78 A8 E5 48 8C 83 7C 8F 49 96 9A AD 86",
}
RX_ORDER = ["erase key ok", "set dukpt type", "get dukpt type", "enc on", "burst off", "load kpk ok", "dukpt ok", "bc off ok", "Poll Response", "ACT response - iso4909", "Tag 9F39", "Tag FFEE01", "Tag DFEE26", "DFEF4C 1", "DFEF4D 1", "DFEF4C 2", "DFEF4D 2", "DFEF4C 3", "DFEF4D 3", "DFEF4C 4", "DFEF4D 4", "DFEF4C 5", "DFEF4D 5", "DFEF4C 6", "DFEF4D 6", "DFEF4C 7", "DFEF4D 7"]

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
#  Converted from EDMA04-1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EDMA04-1"
countf = EMPTY
i = EMPTY
j = EMPTY
r = []
r = vb_dim(15)

def countfail():
    global countf, j
    j = 0
    _t1_end = vb_num(4)
    _t1_step = vb_num(1)
    while (vb_num(j) <= _t1_end) if _t1_step >= 0 else (vb_num(j) >= _t1_end):
        if vb_eq(r[vb_int(j)], 0):
            countf = vb_add(countf, 1)
        j = vb_num(j) + _t1_step

def precondition():
    global result
    reset()
    log("\r\n")
    log("Erase All Keys...")
    send("Erase All Keys", tmo=2000)
    result = wait("erase key ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)", tmo=2000)
        result = wait("set dukpt type", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", tmo=2000)
            result = wait("get dukpt type", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                log(cat("\r\n", "OK!"))
            else:
                log(cat("\r\n", "Get DUKPT Key Encryption Type: FAIL!"))
        else:
            log(cat("\r\n", "Set DUKPT Key Encryption Type: FAIL!"))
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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDMA04-1")
try:
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(500)
    else:
        countf = vb_add(countf, 1)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst mode Off")
        send("burst mode off", tmo=2000)
        result = wait("burst off", 1, 2000)
        pause(500)
    else:
        countf = vb_add(countf, 1)
    if vb_ne(result, 0):
        i = 1
        _t1_end = vb_num(7)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            precondition()
            if vb_ne(result, 0):
                loadkey_D()
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- Data Encryption: Enable")
                send("Data Encryption Enable (C7-36)", tmo=2000)
                result = wait("enc on", 1, 2000)
                pause(500)
            else:
                countf = vb_add(countf, 1)
            reset()
            log("\r\n")
            if vb_eq(i, 1):
                log("--- 04-00-----DFEF4B = 64 T1+T1 Sentinel+PAN")
            if vb_eq(i, 2):
                log("--- 04-00-----DFEF4B = 52 T2+T2 Sentinel+PAN")
            if vb_eq(i, 3):
                log("--- 04-00-----DFEF4B = 49 T3+T3 Sentinel+PAN")
            if vb_eq(i, 4):
                log("--- 04-00-----DFEF4B = 76 T1+T2+T1 Sentinel+T2 Sentinel+PAN")
            if vb_eq(i, 5):
                log("--- 04-00-----DFEF4B = 6D T1+T3+T1 Sentinel+T3 Sentinel+PAN")
            if vb_eq(i, 6):
                log("--- 04-00-----DFEF4B = 5B T2+T3+T2 Sentinel+T3 Sentinel+PAN")
            if vb_eq(i, 7):
                log("--- 04-00-----DFEF4B = 7F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel+PAN")
            send(cat("04-00-----DFEF4B ", i), tmo=10000)
            result = wait("burst off", 1, 10000)
            msgbox("Click OK and then Swipe ISO4909", 0)
            reset()
            log("\r\n")
            log("--- 02-40 Activate Transaction")
            send("02-40", tmo=10000)
            result = wait("ACT response - iso4909", 1, 10000)
            if vb_eq(result, 0):
                log(cat("\r\n", "ACT response...FAIL!"))
            if vb_ne(result, 0):
                r[vb_int(0)] = wait("Tag 9F39", 1, 1000)
                if vb_eq(r[vb_int(0)], 0):
                    log(cat("\r\n", "Tag 9F39...FAIL!"))
                r[vb_int(1)] = wait("Tag FFEE01", 1, 1000)
                if vb_eq(r[vb_int(1)], 0):
                    log(cat("\r\n", "Tag FFEE01...FAIL!"))
                r[vb_int(2)] = wait("Tag DFEE26", 1, 1000)
                if vb_eq(r[vb_int(2)], 0):
                    log(cat("\r\n", "Tag DFEE26...FAIL!"))
                r[vb_int(3)] = wait(cat("DFEF4C ", i), 1, 1000)
                if vb_eq(r[vb_int(3)], 0):
                    log(cat("\r\n", "DFEF4C...FAIL!"))
                r[vb_int(4)] = wait(cat("DFEF4D ", i), 1, 1000)
                if vb_eq(r[vb_int(4)], 0):
                    log(cat("\r\n", "DFEF4D...FAIL!"))
                countfail()
            else:
                countf = vb_add(countf, 1)
            pause(500)
            i = vb_num(i) + _t1_step
    if vb_ne(countf, 0):
        result = 0
        log("\r\n")
        log("==============")
        log(cat("FAIL items: ", countf))
        log("==============")
    else:
        result = 1
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
