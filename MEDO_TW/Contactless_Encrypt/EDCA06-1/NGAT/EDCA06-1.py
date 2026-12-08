import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in EDCA06-1.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "0-use TDES to encrypt (C7-32)": ("0-use TDES to encrypt (C7-32)", "C7 32 00", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 00 6D FE"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 DF 7D"),
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext Key - command 1 (80-00)": ("Load Plaintext Key - command 1 (80-00)", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 12 43"),
    "Load Plaintext Key - command 2  (80-00)": ("Load Plaintext Key - command 2 (80-00)", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 35 7F"),
    "Load Encrypted KPK (80-01)": ("Load Encrypted KPK (80-01)", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39 97 D5"),
    "Enter DUKPT Key (81-00)": ("Enter DUKPT Key (81-00)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33 47 AE"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "burst mode off": ("burst mode off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "02-01": ("02-01", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 30 12"),
    "02-40": ("02-40", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 5E 34"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Data Encryption disable  (C7-36)": ("Data Encryption disable (C7-36)", "C7 36 00", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 00 A7 0F"),
    "TTQ 20 00 40 00": ("TTQ 20 00 40 00", "04 00 9F 66 04 20 00 40 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 20 00 40 00 EC D0"),
    "04-00-----DFEF4B 1": ("04-00-----DFEF4B 1", "04 00 DF EF 4B 03 A4 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 A4 00 00 51 25"),
    "04-00-----DFEF4B 2": ("04-00-----DFEF4B 2", "04 00 DF EF 4B 03 92 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 92 00 00 54 52"),
    "04-00-----DFEF4B 3": ("04-00-----DFEF4B 3", "04 00 DF EF 4B 03 89 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 89 00 00 C6 E1"),
    "04-00-----DFEF4B 4": ("04-00-----DFEF4B 4", "04 00 DF EF 4B 03 B6 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 B6 00 00 52 08"),
    "04-00-----DFEF4B 5": ("04-00-----DFEF4B 5", "04 00 DF EF 4B 03 AD 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 AD 00 00 C0 BB"),
    "04-00-----DFEF4B 6": ("04-00-----DFEF4B 6", "04 00 DF EF 4B 03 9B 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 9B 00 00 C5 CC"),
    "04-00-----DFEF4B 7": ("04-00-----DFEF4B 7", "04 00 DF EF 4B 03 BF 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EF 4B 03 BF 00 00 C3 96"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00 79 7E",
    "set ttq resp ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? C3 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 E1",
    "02-01 resp enc": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? C1 FF EE 12 0A FF FF 98 76 54 32 10 E0 ?? ?? E1",
    "02-01 resp - plaintext": "56 69 56 4F 74 65 63 68 32 00 02 23 00 E7 00 00 01 E1 7C 9F 66 04 20 00 40 00 82 02 20 00 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 10 00 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 B9 59 47 E9 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 07 11 21 9C 01 00 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 5F 24 03 20 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 21 03 10 15 20 9F 5D 06 00 00 00 01 00 00 9F 39 01 07 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08 DF EE 26 01 01 6F B1",
    "Tag FFEE12": "FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01",
    "CR": "E1",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 57": "57 A1 13 47 61 CC CC CC CC 00 10 D2 01 21 20 CC CC CC CC CC CC CC",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Tag 82": "82 02 20 00",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9C": "9C 01 00",
    "Tag 5F24": "5F 24 03 20 12 31",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 04 65 73 65 6E",
    "Tag 5F34": "5F 34 01 01",
    "Tag 9F02": "9F 02 06 00 00 00 00 10 00",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F10": "9F 10 07 06 01 11 03 90 00 00",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F21": "9F 21 03 10 15",
    "Tag 9F26": "9F 26 08 AA BB CC DD EE FF 11 22",
    "Tag 9F27": "9F 27 01 40",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02 00 03",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 07",
    "Tag 9F5D": "9F 5D 06 00 00 00 01 00 00",
    "Tag 9F66": "9F 66 04 20 00 40 00",
    "Tag 9F6C": "9F 6C 02 20 00",
    "Tag FFEE01": "EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Tag DFEE26": "DF EE 26 01 C3",
    "Tag 5A - mask": "5A A1 08 47 61 CC CC CC CC 00 10",
    "Tag 5A - Enc dukpt": "5A C1 10 58 77 2E BE FC 4E E2 45 E5 BD F1 2E 70 13 42 5B",
    "Tag 57 - mask": "57 A1 13 47 61 CC CC CC CC 00 10 D2 01 21 20 CC CC CC CC CC CC CC 57 C1",
    "Tag 57 - Enc dukpt": "57 C1 20 DB 56 7C CE 98 19 99 52 25 60 A3 26 1B B6 88 0D 0B 23 43 3A 62 4F DE 78 BB 47 99 5B CE B4 8B 86",
    "FFEE13": "FF EE 13",
    "FFEE14": "FF EE 14",
    "DFEF4C 1": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 3": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 4": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 5": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 7": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
}
RX_ORDER = ["02 0B", "set ttq resp ok", "erase key ok", "set dukpt type", "get dukpt type", "enc on", "burst off", "load kpk ok", "dukpt ok", "bc off ok", "Poll Response", "02-01 resp", "02-01 resp enc", "02-01 resp - plaintext", "Tag FFEE12", "CR", "Tag 50", "Tag 57", "Tag 5A", "Tag 82", "Tag 84", "Tag 95", "Tag 9A", "Tag 9C", "Tag 5F24", "Tag 5F2A", "Tag 5F2D", "Tag 5F34", "Tag 9F02", "Tag 9F03", "Tag 9F06", "Tag 9F09", "Tag 9F10", "Tag 9F1A", "Tag 9F21", "Tag 9F26", "Tag 9F27", "Tag 9F35", "Tag 9F36", "Tag 9F37", "Tag 9F39", "Tag 9F5D", "Tag 9F66", "Tag 9F6C", "Tag FFEE01", "Tag DFEE26", "Tag 5A - mask", "Tag 5A - Enc dukpt", "Tag 57 - mask", "Tag 57 - Enc dukpt", "FFEE13", "FFEE14", "DFEF4C 1", "DFEF4D 1", "DFEF4C 2", "DFEF4D 2", "DFEF4C 3", "DFEF4D 3", "DFEF4C 4", "DFEF4D 4", "DFEF4C 5", "DFEF4D 5", "DFEF4C 6", "DFEF4D 6", "DFEF4C 7", "DFEF4D 7"]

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
    if flags in (3, 4):
        text = text + "\r\n\r\n(OK = Yes, Cancel = No)"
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
        ok = DL.SendCommand_ReplaceCommand(tid, body)
    elif tmo is not None:
        ok = DL.SendCommand(tid, max(int(vb_num(tmo)), MIN_TIMEOUT))
    else:
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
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
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?\r\nOK = Yes, Cancel = No", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nOK = GR, Cancel = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from EDCA06-1.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "EDCA06-1"
countf = EMPTY
i = EMPTY
j = EMPTY
r = []
t1 = EMPTY
t2 = EMPTY
r = vb_dim(37)

def countfail():
    global countf, j
    j = 0
    _t1_end = vb_num(37)
    _t1_step = vb_num(1)
    while (vb_num(j) <= _t1_end) if _t1_step >= 0 else (vb_num(j) >= _t1_end):
        if vb_eq(r[vb_int(j)], 0):
            countf = vb_add(countf, 1)
        j = vb_num(j) + _t1_step

def precondition():
    global result
    reset()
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
    send("Load Plaintext Key - command 1 (80-00)", tmo=2000)
    result = wait("load kpk ok", 1, 2000)
    pause(500)
    if vb_ne(result, 0):
        reset()
        send("Load Plaintext Key - command 2  (80-00)", tmo=2000)
        result = wait("load kpk ok", 1, 2000)
        pause(500)
        if vb_ne(result, 0):
            reset()
            send("Load Encrypted KPK (80-01)", tmo=2000)
            result = wait("load kpk ok", 1, 2000)
            pause(500)
            if vb_ne(result, 0):
                reset()
                send("Enter DUKPT Key (81-00)", tmo=2000)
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

def at():
    global countf, i, result, t1, t2
    if vb_ne(result, 0):
        i = 1
        _t1_end = vb_num(7)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            if vb_ne(result, 0):
                precondition()
                if vb_ne(result, 0):
                    loadkey_D()
                else:
                    countf = vb_add(countf, 1)
            else:
                countf = vb_add(countf, 1)
            reset()
            log("\r\n")
            if vb_eq(i, 1):
                log("--- 04-00-----DFEF4B = A4 T1+T1 Sentinel+Only First Element Found")
            if vb_eq(i, 2):
                log("--- 04-00-----DFEF4B = 92 T2+T2 Sentinel+Only First Element Found")
            if vb_eq(i, 3):
                log("--- 04-00-----DFEF4B = 89 T3+T3 Sentinel+Only First Element Found")
            if vb_eq(i, 4):
                log("--- 04-00-----DFEF4B = B6 T1+T2+T1 Sentinel+T2 Sentinel+Only First Element Found")
            if vb_eq(i, 5):
                log("--- 04-00-----DFEF4B = AD T1+T3+T1 Sentinel+T3 Sentinel+Only First Element Found")
            if vb_eq(i, 6):
                log("--- 04-00-----DFEF4B = 9B T2+T3+T2 Sentinel+T3 Sentinel+Only First Element Found")
            if vb_eq(i, 7):
                log("--- 04-00-----DFEF4B = BF T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel+Only First Element Found")
            send(cat("04-00-----DFEF4B ", i), tmo=10000)
            result = wait("burst off", 1, 10000)
            msgbox("Click OK and then Tap VISA qVSDC", 0)
            reset()
            log("\r\n")
            log("--- 02-40 Activate Transaction")
            send("02-40", tmo=10000)
            result = wait("02-01 resp", 1, 10000)
            if vb_ne(result, 0):
                r[vb_int(0)] = wait("Tag FFEE12", 1, 2000)
                if vb_eq(r[vb_int(0)], 0):
                    log(cat("\r\n", "Tag FFEE12...FAIL!"))
                r[vb_int(1)] = wait("CR", 1, 1000)
                if vb_eq(r[vb_int(1)], 0):
                    log(cat("\r\n", "Clearing Record...FAIL!"))
                r[vb_int(2)] = wait("Tag 50", 1, 1000)
                if vb_eq(r[vb_int(2)], 0):
                    log(cat("\r\n", "Tag 50...FAIL!"))
                r[vb_int(3)] = wait("Tag 57 - Enc dukpt", 1, 1000)
                if vb_eq(r[vb_int(3)], 0):
                    log(cat("\r\n", "Tag 57...FAIL!"))
                r[vb_int(4)] = wait("Tag 5A - Enc dukpt", 1, 1000)
                if vb_eq(r[vb_int(4)], 0):
                    log(cat("\r\n", "Tag 5A...FAIL!"))
                r[vb_int(5)] = wait("Tag 82", 1, 1000)
                if vb_eq(r[vb_int(5)], 0):
                    log(cat("\r\n", "Tag 82...FAIL!"))
                r[vb_int(6)] = wait("Tag 84", 1, 1000)
                if vb_eq(r[vb_int(6)], 0):
                    log(cat("\r\n", "Tag 84...FAIL!"))
                r[vb_int(32)] = wait("Tag 95", 1, 1000)
                if vb_eq(r[vb_int(32)], 0):
                    log(cat("\r\n", "Tag 95...FAIL!"))
                r[vb_int(7)] = wait("Tag 9A", 1, 1000)
                if vb_eq(r[vb_int(7)], 0):
                    log(cat("\r\n", "Tag 9A...FAIL!"))
                r[vb_int(8)] = wait("Tag 9C", 1, 1000)
                if vb_eq(r[vb_int(8)], 0):
                    log(cat("\r\n", "Tag 9C...FAIL!"))
                r[vb_int(9)] = wait("Tag 5F24", 1, 1000)
                if vb_eq(r[vb_int(9)], 0):
                    log(cat("\r\n", "Tag 5F24...FAIL!"))
                r[vb_int(10)] = wait("Tag 5F2A", 1, 1000)
                if vb_eq(r[vb_int(10)], 0):
                    log(cat("\r\n", "Tag 5F2A...FAIL!"))
                r[vb_int(11)] = wait("Tag 5F2D", 1, 1000)
                if vb_eq(r[vb_int(11)], 0):
                    log(cat("\r\n", "Tag 5F2D...FAIL!"))
                r[vb_int(12)] = wait("Tag 5F34", 1, 1000)
                if vb_eq(r[vb_int(12)], 0):
                    log(cat("\r\n", "Tag 5F34...FAIL!"))
                r[vb_int(13)] = wait("Tag 9F02", 1, 1000)
                if vb_eq(r[vb_int(13)], 0):
                    log(cat("\r\n", "Tag 9F02...FAIL!"))
                r[vb_int(14)] = wait("Tag 9F03", 1, 1000)
                if vb_eq(r[vb_int(14)], 0):
                    log(cat("\r\n", "Tag 9F03...FAIL!"))
                r[vb_int(15)] = wait("Tag 9F06", 1, 1000)
                if vb_eq(r[vb_int(15)], 0):
                    log(cat("\r\n", "Tag 9F06...FAIL!"))
                r[vb_int(16)] = wait("Tag 9F09", 1, 1000)
                if vb_eq(r[vb_int(16)], 0):
                    log(cat("\r\n", "Tag 9F09...FAIL!"))
                r[vb_int(17)] = wait("Tag 9F10", 1, 1000)
                if vb_eq(r[vb_int(17)], 0):
                    log(cat("\r\n", "Tag 9F10...FAIL!"))
                r[vb_int(18)] = wait("Tag 9F1A", 1, 1000)
                if vb_eq(r[vb_int(18)], 0):
                    log(cat("\r\n", "Tag 9F1A...FAIL!"))
                r[vb_int(19)] = wait("Tag 9F21", 1, 1000)
                if vb_eq(r[vb_int(19)], 0):
                    log(cat("\r\n", "Tag 9F21...FAIL!"))
                r[vb_int(20)] = wait("Tag 9F26", 1, 1000)
                if vb_eq(r[vb_int(20)], 0):
                    log(cat("\r\n", "Tag 9F26...FAIL!"))
                r[vb_int(21)] = wait("Tag 9F27", 1, 1000)
                if vb_eq(r[vb_int(21)], 0):
                    log(cat("\r\n", "Tag 9F27...FAIL!"))
                r[vb_int(22)] = wait("Tag 9F35", 1, 1000)
                if vb_eq(r[vb_int(22)], 0):
                    log(cat("\r\n", "Tag 9F35...FAIL!"))
                r[vb_int(23)] = wait("Tag 9F36", 1, 1000)
                if vb_eq(r[vb_int(23)], 0):
                    log(cat("\r\n", "Tag 9F36...FAIL!"))
                r[vb_int(24)] = wait("Tag 9F37", 1, 1000)
                if vb_eq(r[vb_int(24)], 0):
                    log(cat("\r\n", "Tag 9F37...FAIL!"))
                r[vb_int(25)] = wait("Tag 9F39", 1, 1000)
                if vb_eq(r[vb_int(25)], 0):
                    log(cat("\r\n", "Tag 9F39...FAIL!"))
                r[vb_int(26)] = wait("Tag 9F5D", 1, 1000)
                if vb_eq(r[vb_int(26)], 0):
                    log(cat("\r\n", "Tag 9F5D...FAIL!"))
                r[vb_int(27)] = wait("Tag 9F66", 1, 1000)
                if vb_eq(r[vb_int(27)], 0):
                    log(cat("\r\n", "Tag 9F66...FAIL!"))
                r[vb_int(28)] = wait("Tag 9F6C", 1, 1000)
                if vb_eq(r[vb_int(28)], 0):
                    log(cat("\r\n", "Tag 9F6C...FAIL!"))
                r[vb_int(29)] = wait("Tag FFEE01", 1, 1000)
                if vb_eq(r[vb_int(29)], 0):
                    log(cat("\r\n", "Tag FFEE01...FAIL!"))
                r[vb_int(30)] = wait("Tag 5A - mask", 1, 1000)
                if vb_eq(r[vb_int(30)], 0):
                    log(cat("\r\n", "Tag 5A - mask...FAIL!"))
                r[vb_int(31)] = wait("Tag DFEE26", 1, 1000)
                if vb_eq(r[vb_int(31)], 0):
                    log(cat("\r\n", "Tag DFEE26...FAIL!"))
                t1 = wait("FFEE13", 1, 1000)
                if vb_eq(t1, 1):
                    r[vb_int(33)] = 0
                    log(cat("\r\n", "FFEE13...FAIL!"))
                else:
                    r[vb_int(33)] = 1
                t2 = wait("FFEE14", 1, 1000)
                if vb_eq(t2, 1):
                    r[vb_int(34)] = 0
                    log(cat("\r\n", "FFEE14...FAIL!"))
                else:
                    r[vb_int(34)] = 1
                r[vb_int(35)] = wait("Tag 57 - mask", 1, 1000)
                if vb_eq(r[vb_int(35)], 0):
                    log(cat("\r\n", "Tag 57 - mask...FAIL!"))
                r[vb_int(36)] = wait(cat("DFEF4C ", i), 1, 1000)
                if vb_eq(r[vb_int(36)], 0):
                    log(cat("\r\n", "DFEF4C...FAIL!"))
                r[vb_int(37)] = wait(cat("DFEF4D ", i), 1, 1000)
                if vb_eq(r[vb_int(37)], 0):
                    log(cat("\r\n", "DFEF4D...FAIL!"))
                countfail()
            else:
                countf = vb_add(countf, 1)
            pause(500)
            i = vb_num(i) + _t1_step

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDCA06-1")
try:
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)", tmo=2000)
        result = wait("enc on", 1, 2000)
    else:
        countf = vb_add(countf, 1)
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
        reset()
        log("\r\n")
        log("--- Set TTQ (9F66) = 20 00 40 00")
        send("TTQ 20 00 40 00", tmo=2000)
        result = wait("set ttq resp ok", 1, 2000)
        pause(500)
    else:
        countf = vb_add(countf, 1)
    at()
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
