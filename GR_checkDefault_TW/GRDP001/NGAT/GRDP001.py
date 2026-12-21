import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in GRDP001.txt, command body, original frame)
SEQ = {
    "One beep with LED All On": ("One beep with LED All On", "01 02 FF 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 01 FF 01 F9 77"),
    "Double beep with All LED Off": ("Double beep with All LED Off", "01 02 FF 02 FF 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 02 FF 00 88 3E"),
    "Four short beep with LED 3 On": ("Four short beep with LED 3 On", "01 02 FF 04 03 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 04 03 01 A5 CA"),
    "One long beep (800ms) with LED All On": ("One long beep (800ms) with LED All On", "01 02 FF 08 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 08 FF 01 00 00"),
    "Get memory": ("Get memory", "82 04", "56 69 56 4F 74 65 63 68 32 00 82 04 00 00 77 88"),
    "Three short beep with LED 1 On": ("Three short beep with LED 1 On", "01 02 FF 03 01 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 03 01 01 57 29"),
    "Ping": ("Ping", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "Get AR Module Versions": ("Get AR Module Versions", "09 20", "56 69 56 4F 74 65 63 68 32 00 09 20 00 00 56 11"),
    "Get GR reader variables": ("Get GR reader variables", "09 00", "56 69 56 4F 74 65 63 68 32 00 09 00 00 00 56 11"),
    "--- misc ---": ("--- misc ---", "83 01", "56 69 56 4F 74 65 63 68 32 00 83 01 00 00 33 15"),
    "Cancel Transactions (05-01)": ("Cancel Transactions (05-01)", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "Reset to Initial State (83-01)": ("Reset to Initial State (83-01)", "83 01", "56 69 56 4F 74 65 63 68 32 00 83 01 00 00 33 15"),
    "Check Master Key Present (80-02)": ("Check Master Key Present (80-02)", "80 02", "56 69 56 4F 74 65 63 68 32 00 80 02 00 00 BF D7"),
    "Set Param to Default (04-09)": ("Set Param to Default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Get Params (03-02)": ("Get Params (03-02)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Get all AIDs (03-05)": ("Get all AIDs (03-05)", "03 05", "56 69 56 4F 74 65 63 68 32 00 03 05 00 00 CB 14"),
    "Get all Groups (03-07)": ("Get all Groups (03-07)", "03 07", "56 69 56 4F 74 65 63 68 32 00 03 07 00 00 AB 7A"),
    "Get all Groups (03-06) Group0": ("Get all Groups (03-06) Group0", "03 06 FF E4 01 00", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 00 B7 52"),
    "Get all Groups (03-06) Group1": ("Get all Groups (03-06) Group1", "03 06 FF E4 01 01", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 01 96 42"),
    "Get all Groups (03-06) Group2": ("Get all Groups (03-06) Group2", "03 06 FF E4 01 02", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 02 F5 72"),
    "Get all Groups (03-06) Group6": ("Get all Groups (03-06) Group6", "03 06 FF E4 01 06", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 06 71 32"),
    "Set Params (04-00) on 5F2A": ("Set Params (04-00) on 5F2A", "04 00 5F 2A 02 08 26", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 5F 2A 02 08 26 00 00"),
    "Set Params (04-00) on 5F36": ("Set Params (04-00) on 5F36", "04 00 5F 36 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 5F 36 01 03 00 00"),
    "Set Params (04-00) on 9C": ("Set Params (04-00) on 9C", "04 00 9C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 03 9C 01 01 00 00"),
    "Set Params (04-00) on 9F02": ("Set Params (04-00) on 9F02", "04 00 9F 02 06 00 00 00 00 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 02 06 00 00 00 00 01 00 00 00"),
    "Set Params (04-00) on 9F03": ("Set Params (04-00) on 9F03", "04 00 9F 03 06 00 00 00 00 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 03 06 00 00 00 00 01 00 00 00"),
    "Set Params (04-00) on 9F09": ("Set Params (04-00) on 9F09", "04 00 9F 09 02 00 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 09 02 00 03 00 00"),
    "Set Params (04-00) on 9F15": ("Set Params (04-00) on 9F15", "04 00 9F 15 02 00 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 15 02 00 02 00 00"),
    "Set Params (04-00) on 9F1A": ("Set Params (04-00) on 9F1A", "04 00 9F 1A 02 08 26", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 1A 02 08 26 00 00"),
    "Set Params (04-00) on 9F1B": ("Set Params (04-00) on 9F1B", "04 00 9F 1B 04 00 10 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 1B 04 00 10 00 00 00 00"),
    "Set Params (04-00) on 9F33": ("Set Params (04-00) on 9F33", "04 00 9F 33 03 00 00 A8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 9F 33 03 00 00 A8 00 00"),
    "Set Params (04-00) on 9F35": ("Set Params (04-00) on 9F35", "04 00 9F 35 01 23", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 35 01 23 00 00"),
    "Set Params (04-00) on 9F40": ("Set Params (04-00) on 9F40", "04 00 9F 40 05 70 00 00 30 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 9F 40 05 70 00 00 30 00 00 00"),
    "Set Params (04-00) on 9F4E": ("Set Params (04-00) on 9F4E", "04 00 9F 4E 1E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 21 9F 4E 1E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 00 00 00"),
    "Set Params (04-00) on 9F53": ("Set Params (04-00) on 9F53", "04 00 9F 53 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 53 01 01 00 00"),
    "Set Params (04-00) on 9F58": ("Set Params (04-00) on 9F58", "04 00 9F 58 01 04", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 58 01 04 00 00"),
    "Set Params (04-00) on 9F59": ("Set Params (04-00) on 9F59", "04 00 9F 59 03 DC 90 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 9F 59 03 DC 90 00 00 00"),
    "Set Params (04-00) on 9F5A": ("Set Params (04-00) on 9F5A", "04 00 9F 5A 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 5A 01 01 00 00"),
    "Set Params (04-00) on 9F5D": ("Set Params (04-00) on 9F5D", "04 00 9F 5D 06 00 00 00 00 70 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 5D 06 00 00 00 00 70 00 00 00"),
    "Set Params (04-00) on 9F5E": ("Set Params (04-00) on 9F5E", "04 00 9F 5E 02 F0 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 5E 02 F0 00 00 00"),
    "Set Params (04-00) on 9F5F": ("Set Params (04-00) on 9F5F", "04 00 9F 5F 06 00 00 00 00 90 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 5F 06 00 00 00 00 90 00 00 00"),
    "Set Params (04-00) on 9F66": ("Set Params (04-00) on 9F66", "04 00 9F 66 04 80 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 80 00 00 00 00 00"),
    "Set Params (04-00) on 9F6D": ("Set Params (04-00) on 9F6D", "04 00 9F 6D 02 00 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 6D 02 00 02 00 00"),
    "Set Params (04-00) on 9F7C": ("Set Params (04-00) on 9F7C", "04 00 9F 7C 14 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14", "56 69 56 4F 74 65 63 68 32 00 04 00 00 17 9F 7C 14 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 00 00"),
    "Set Params (04-00) on DF28": ("Set Params (04-00) on DF28", "04 00 DF 28 03 00 09 E8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF 28 03 00 09 E8 00 00"),
    "Set Params (04-00) on DF29": ("Set Params (04-00) on DF29", "04 00 DF 29 03 00 69 E8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF 29 03 00 69 E8 00 00"),
    "Set Params (04-00) on DF2A": ("Set Params (04-00) on DF2A", "04 00 DF 2A 06 00 00 00 00 70 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 DF 2A 06 00 00 00 00 70 00 00 00"),
    "Set Params (04-00) on DF2B": ("Set Params (04-00) on DF2B", "04 00 DF 2B 01 36", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 2B 01 36 00 00"),
    "Set Params (04-00) on DF2C": ("Set Params (04-00) on DF2C", "04 00 DF 2C 01 0B", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 2C 01 0B 00 00"),
    "Set Params (04-00) on DF51": ("Set Params (04-00) on DF51", "04 00 DF 51 01 90", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 51 01 90 00 00"),
    "Set Params (04-00) on DF63": ("Set Params (04-00) on DF63", "04 00 DF 63 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 63 01 01 00 00"),
    "Set Params (04-00) on DF64": ("Set Params (04-00) on DF64", "04 00 DF 64 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 64 01 01 00 00"),
    "Set Params (04-00) on DF65": ("Set Params (04-00) on DF65", "04 00 DF 65 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 65 01 01 00 00"),
    "Set Params (04-00) on DF66": ("Set Params (04-00) on DF66", "04 00 DF 66 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 66 01 01 00 00"),
    "Set Params (04-00) on DF7C": ("Set Params (04-00) on DF7C", "04 00 DF 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7C 01 01 00 00"),
    "Set Params (04-00) on DF7D": ("Set Params (04-00) on DF7D", "04 00 DF 7D 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7D 01 01 00 00"),
    "Set Params (04-00) on DF7E": ("Set Params (04-00) on DF7E", "04 00 DF 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7E 01 00 00 00"),
    "Set Params (04-00) on FFF0": ("Set Params (04-00) on FFF0", "04 00 FF F0 03 0F 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F0 03 0F 00 00 00 00"),
    "Set Params (04-00) on FFF1": ("Set Params (04-00) on FFF1", "04 00 FF F1 06 00 00 00 03 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF F1 06 00 00 00 03 00 00 00 00"),
    "Set Params (04-00) on FFF2": ("Set Params (04-00) on FFF2", "04 00 FF F2 08 31 32 33 34 35 36 37 38", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0B FF F2 08 31 32 33 34 35 36 37 38 00 00"),
    "Set Params (04-00) on FFF3": ("Set Params (04-00) on FFF3", "04 00 FF F3 02 03 FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 03 FF 00 00"),
    "Set Params (04-00) on FFF4": ("Set Params (04-00) on FFF4", "04 00 FF F4 03 01 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 01 00 01 00 00"),
    "Set Params (04-00) on FFF5": ("Set Params (04-00) on FFF5", "04 00 FF F5 06 00 00 00 00 90 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF F5 06 00 00 00 00 90 00 00 00"),
    "Set Params (04-00) on FFF7": ("Set Params (04-00) on FFF7", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 00 00"),
    "Set Params (04-00) on FFF8": ("Set Params (04-00) on FFF8", "04 00 FF F8 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 03 00 00"),
    "Set Params (04-00) on FFF9": ("Set Params (04-00) on FFF9", "04 00 FF F9 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F9 01 02 00 00"),
    "Set Params (04-00) on FFFA": ("Set Params (04-00) on FFFA", "04 00 FF FA 02 03 E9", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF FA 02 03 E9 00 00"),
    "Set Params (04-00) on FFFB": ("Set Params (04-00) on FFFB", "04 00 FF FB 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FB 01 01 00 00"),
    "Set Params (04-00) on FFFC": ("Set Params (04-00) on FFFC", "04 00 FF FC 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FC 01 00 00 00"),
    "Set Params (04-00) on FFFD": ("Set Params (04-00) on FFFD", "04 00 FF FD 05 F8 50 AC A0 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FD 05 F8 50 AC A0 00 00 00"),
    "Set Params (04-00) on FFFE": ("Set Params (04-00) on FFFE", "04 00 FF FE 05 F8 50 AC F8 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FE 05 F8 50 AC F8 00 00 00"),
    "Set Params (04-00) on FFFF": ("Set Params (04-00) on FFFF", "04 00 FF FF 05 00 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FF 05 00 00 00 00 01 00 00"),
    "Set Params (04-00) on 9A": ("Set Params (04-00) on 9A", "04 00 9A 03 14 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9A 03 14 01 01 00 00"),
    "Set Params (04-00) on 9F21": ("Set Params (04-00) on 9F21", "04 00 9F 21 03 01 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 9F 21 03 01 01 01 00 00"),
    "Set Params (04-00) on DF26": ("Set Params (04-00) on DF26", "04 00 DF 26 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 26 01 01 00 00"),
    "Set Params (04-00) on DF68": ("Set Params (04-00) on DF68", "04 00 DF 68 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 68 01 00 00 00"),
    "Set Params (04-00) on DF6A": ("Set Params (04-00) on DF6A", "04 00 DF 6A 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 6A 01 01 00 00"),
    "Set Params (04-00) on DF75": ("Set Params (04-00) on DF75", "04 00 DF 75 03 00 30 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF 75 03 00 30 00 00 00"),
    "Set Params (04-00) on DF7F": ("Set Params (04-00) on DF7F", "04 00 DF 7F 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 7F 01 00 00 00"),
    "Get Groups 7 (03-06) ": ("Get Groups 7 (03-06)", "03 06 FF E4 01 07", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 07 50 22"),
    "Set (04-03) on 97": ("Set (04-03) on 97", "04 03 FF E4 01 07 97 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 06 FF E4 01 07 97 00 00 00"),
    "Set (04-03) on 9C": ("Set (04-03) on 9C", "04 03 FF E4 01 07 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 07 FF E4 01 07 9C 01 00 00 00"),
    "Set (04-03) on 9F09": ("Set (04-03) on 9F09", "04 03 FF E4 01 07 9F 09 02 00 02", "56 69 56 4F 74 65 63 68 32 00 04 03 00 09 FF E4 01 07 9F 09 02 00 02 00 00"),
    "Set (04-03) on 9F40": ("Set (04-03) on 9F40", "04 03 FF E4 01 07 9F 40 05 60 00 00 30 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 0C FF E4 01 07 9F 40 05 60 00 00 30 00 00 00"),
    "Set (04-03) on 9F66": ("Set (04-03) on 9F66", "04 03 FF E4 01 07 9F 66 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 07 FF E4 01 07 9F 66 00 00 00"),
    "Set (04-03) on 9F6D": ("Set (04-03) on 9F6D", "04 03 FF E4 01 07 9F 6D 02 00 01", "56 69 56 4F 74 65 63 68 32 00 04 03 00 09 FF E4 01 07 9F 6D 02 00 01 00 00"),
    "Set (04-03) on 9F7C": ("Set (04-03) on 9F7C", "04 03 FF E4 01 07 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 1B FF E4 01 07 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
    "Set (04-03) on 9F1E": ("Set (04-03) on 9F1E", "04 03 FF E4 01 07 9F 1E 08 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 04 03 00 0F FF E4 01 07 9F 1E 08 30 30 30 30 30 30 30 30 00 00"),
    "Set (04-03) on 9F6E": ("Set (04-03) on 9F6E", "04 03 FF E4 01 07 9F 6E 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 07 FF E4 01 07 9F 6E 00 00 00"),
    "Set (04-03) on DF8104": ("Set (04-03) on DF8104", "04 03 FF E4 01 07 DF 81 04 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 08 FF E4 01 07 DF 81 04 00 00 00"),
    "Set (04-03) on DF8105": ("Set (04-03) on DF8105", "04 03 FF E4 01 07 DF 81 05 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 08 FF E4 01 07 DF 81 05 00 00 00"),
    "Set (04-03) on DF811A": ("Set (04-03) on DF811A", "04 03 FF E4 01 07 DF 81 1A 03 9F 6A 04", "56 69 56 4F 74 65 63 68 32 00 04 03 00 0B FF E4 01 07 DF 81 1A 03 9F 6A 04 00 00"),
    "Set (04-03) on DF812D": ("Set (04-03) on DF812D", "04 03 FF E4 01 07 DF 81 2D 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 08 FF E4 01 07 DF 81 2D 00 00 00"),
    "Set (04-03) on DF8130": ("Set (04-03) on DF8130", "04 03 FF E4 01 07 DF 81 30 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 08 FF E4 01 07 DF 81 30 00 00 00"),
    "Set (04-03) on DF8131": ("Set (04-03) on DF8131", "04 03 FF E4 01 07 DF 81 31 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 08 FF E4 01 07 DF 81 31 00 00 00"),
    "Set (04-03) on FF69": ("Set (04-03) on FF69", "04 03 FF E4 01 07 FF 69 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 07 FF E4 01 07 FF 69 00 00 00"),
    "Enable Backwards Compatibility": ("Enable Backwards Compatibility", "04 00 DF 59 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 59 01 01 4B AF"),
    "Disable Backwards Compatibility": ("Disable Backwards Compatibility", "04 00 DF 59 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 59 01 00 6A BF"),
    "Auto Poll": ("Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst On": ("Burst On", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "Burst Off": ("Burst Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Auto": ("Burst Auto", "04 00 FF F7 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 02 98 3E"),
    "Create group 1 for vivoComm test": ("Create group 1 for vivoComm test", "04 03 FF E4 01 01 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 18 FF E4 01 01 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00 53 9F"),
    "Creat AID for vivoComm": ("Creat AID for vivoComm", "04 02 FF E4 01 01 9F 06 09 A0 00 00 02 99 56 43 32 01 FF E2 01 14", "56 69 56 4F 74 65 63 68 32 00 04 02 00 14 FF E4 01 01 9F 06 09 A0 00 00 02 99 56 43 32 01 FF E2 01 14 83 57"),
    "Write 16 byte to vivoComm card": ("Write 16 byte to vivoComm card", "02 08 00 0F 00 00 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 13 DF 56 10 00 11 22 33 44 55 66 77 88 99 AA BB CC DD EE FF", "56 69 56 4F 74 65 63 68 32 00 02 08 00 27 00 0F 00 00 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 13 DF 56 10 00 11 22 33 44 55 66 77 88 99 AA BB CC DD EE FF C3 BD"),
    "Get vivoComm data": ("Get vivoComm data", "02 08 00 0F 00 00 9F 02 06 00 00 00 00 00 01 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 08 00 10 00 0F 00 00 9F 02 06 00 00 00 00 00 01 9C 01 00 3E 7E"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "buzzLed Resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Get Mem Resp": "56 69 56 4F 74 65 63 68 32 00 82 00 00 2F 54 6F 74 61 6C 20 6D 65 6D 3D ?? ?? ?? ?? ?? ?? ?? 75 73 65 64 20 6D 65 6D 3D ?? ?? ?? ?? ?? ?? 66 72 65 65 20 6D 65 6D 3D",
    "PONG Resp": "50 4F 4E 47",
    "get module version Resp": "56 69 56 4F 74 65 63 68 32 00 09 00",
    "positive 04-00 resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00",
    "Ping Resp": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "Cancel Transaction Resp": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
    "Check Master Key Present Resp": "56 69 56 4F 74 65 63 68 32 00 80 00",
    "set backwards compatibility resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get param byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 01 5E",
    "Tag 5F2A resp": "5F 2A 02 08 40",
    "Tag 5F36 resp": "5F 36 01 02",
    "Tag 9C resp": "9C 01 00",
    "Tag 9F02 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 resp": "9F 09 02 00 02",
    "Tag 9F15 resp": "9F 15 02 00 00",
    "Tag 9F1B resp": "9F 1B 04 00 00 17 70",
    "Tag 9F1A resp": "9F 1A 02 08 40",
    "Tag 9F33 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 resp": "9F 35 01 22",
    "Tag 9F40 resp": "9F 40 05 60 00 00 30 00",
    "Tag 9F4E resp": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F53 resp": "9F 53 01 00",
    "Tag 9F58 resp": "9F 58 01 03",
    "Tag 9F59 resp": "9F 59 03 DC 80 00",
    "Tag 9F5A resp": "9F 5A 01 00",
    "Tag 9F5D resp": "9F 5D 06 00 00 00 00 50 00",
    "Tag 9F5E resp": "9F 5E 02 E0 00",
    "Tag 9F5F resp": "9F 5F 06 00 00 00 00 80 00",
    "Tag 9F66 resp": "9F 66 04 80 00 40 00",
    "Tag 9F6D resp": "9F 6D 02 00 01",
    "Tag 9F7C resp": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag DF28 resp": "DF 28 03 00 08 E8",
    "Tag DF29 resp": "DF 29 03 00 68 E8",
    "Tag DF2A resp": "DF 2A 06 00 00 00 00 50 00",
    "Tag DF2B resp": "DF 2B 01 32",
    "Tag DF2C resp": "DF 2C 01 0A",
    "Tag DF51 resp": "DF 51 01 80",
    "Tag DF63 resp": "DF 63 01 00",
    "Tag DF64 resp": "DF 64 01 00",
    "Tag DF65 resp": "DF 65 01 00",
    "Tag DF66 resp": "DF 66 01 00",
    "Tag DF7C resp": "DF 7C 01 00",
    "Tag DF7D resp": "DF 7D 01 00",
    "Tag DF7E resp": "DF 7E 01 01",
    "Tag FFF0 resp": "FF F0 03 0E 00 00",
    "Tag FFF1 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF2 resp": "FF F2 08 30 30 30 30 30 30 30 30",
    "Tag FFF3 resp": "FF F3 02 07 FF",
    "Tag FFF4 resp": "FF F4 03 00 06 01",
    "Tag FFF5 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFF7 resp": "FF F7 01 02",
    "Tag FFF8 resp": "FF F8 01 00",
    "Tag FFF9 resp": "FF F9 01 03",
    "Tag FFFA resp": "FF FA 02 03 E8",
    "Tag FFFB resp": "FF FB 01 00",
    "Tag FFFC resp": "FF FC 01 01",
    "Tag FFFD resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF resp": "FF FF 05 00 00 00 00 00",
    "get all AIDs default byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 01 54",
    "Mc AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10",
    "Star AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 04 17 01 01 FF E2 01 0F FF E1 01 01 FF E5 01",
    "Maestro AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 30 60 FF E2 01 03 FF E1 01 01 FF E5 01 10",
    "Visa AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Electron AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 20 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Vintr AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 30 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Vplus AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 80 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Speed AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "QuicPay (JCB App) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 90 01 FF E2 01 0E FF E1 01 01 FF E5 01 08",
    "Interac resp": "FF E4 01 00 9F 06 07 A0 00 00 02 77 10 10 FF E2 01 15 FF E1 01 01 FF E5 01 10",
    "Disc AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 03 24 10 10 FF E2 01 0D FF E1 01 01 FF E5 01 08",
    "Amex AID (CL) resp": "FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E2 01 02 FF E5 01 10",
    "Desfire AID (CL) resp": "FF E4 01 00 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E2 01 02 FF E5 01 10",
    "Mc (CT EMV) resp": "FF E4 01 08 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E2 01 01 FF E7 01 02",
    "Visa (CT EMV) resp": "FF E4 01 08 9F 06 07 A0 00 00 00 03 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10 FF E7 01 02",
    "Gmad (CL) resp": "FF E4 01 00 9F 06 06 A0 00 00 04 76 6C FF E1 01 01 FF E2 01 16 FF E5 01 10 FF E7 01 01",
    "get all group default byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 00 E9",
    "default group 0 (CL) resp": "FF E4 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 40 05 60 00 00 30 00 9F 66 04 80 00 40 00 FF F1 06 00 00 00 01 00 00 FF F4 03 00 06 01 FF F5 06 00 00 00 00 80 00 FF F8 01 00 FF FB 01 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 9F 15 02 00 00 DF 28 03 00 08 E8 DF 29 03 00 68 E8 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "default group 1 (CL) resp": "FF E4 01 01 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00",
    "default group 2 (CL) resp": "FF E4 01 02 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00",
    "default group 6 (CL) resp": "FF E4 01 06 5F 2A 02 08 26 9F 1A 02 02 50 FF F8 01 03 FF FB 01 02",
    "default group 8 (CT) resp": "FF E4 01 08 9F 09 02 00 8C 5F 2A 02 08 40 5F 36 01 02 9F 1A 02 08 40 9F 1B 04 00 00 27 10 9F 1C 08 30 30 30 30 30 30 30 30 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 03 60 F8 C8 9F 35 01 22 9F 40 05 70 00 90 A0 01 DF 10 02 45 4E DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 17 04 00 00 13 88 DF 18 01 01 DF 19 01 01 DF 22 01 00 DF 26 01 01 DF 27 01 01 DF 25 09 9F 02 06 9F 03 06 9F 37 04 DF 28 08 9F 02 06 9F 03 06 8A 02 DF 40 16 50 49 4E 20 54 52 59 20 4C 49 4D 49 54 20 45 58 43 45 45 44 45 44 DF 41 0C 4C 41 53 54 20 50 49 4E 20 54 52 59 DF 42 10 50 4C 45 41 53 45 20 54 52 59 20 41 47 41 49 4E DF 43 0E 43 41 4C 4C 20 59 4F 55 52 20 42 41 4E 4B",
    "--------------------": "** 9A 03 14 01 01 ** 9F 21 03 01 01 01 ** DF 26 01 01 ** DF 68 01 00 ** DF 6A 01 01 ** DF 75 03 00 30 00 ** DF 7F 01 00",
    "9A": "9A 03 14 01 01",
    "9F21": "9F 21 03 01 01",
    "DF26": "DF 26 01 01",
    "DF68": "DF 68 01 00",
    "DF6A": "DF 6A 01 01",
    "DF75": "DF 75 03 00 30 00",
    "DF7F": "DF 7F 01 00",
    "97": "97 00",
    "9C": "9C 01 00",
    "9F09": "9F 09 02 00 02",
    "9F40": "9F 40 05 60 00 00 30 00",
    "9F66": "9F 66 00",
    "9F6D": "9F 6D 02 00 01",
    "9F7C": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "9F6E": "9F 6E 00",
    "DF8104": "DF 81 04 00",
    "DF8105": "DF 81 05 00",
    "DF811A": "DF 81 1A 03 9F 6A 04",
    "DF812D": "DF 81 2D 00",
    "DF8130": "DF 81 30 00",
    "DF8131": "DF 81 31 00",
    "FF69": "FF 69 00",
}
RX_ORDER = ["buzzLed Resp", "Get Mem Resp", "PONG Resp", "get module version Resp", "positive 04-00 resp", "Ping Resp", "Cancel Transaction Resp", "Check Master Key Present Resp", "set backwards compatibility resp", "Get param byte count", "Tag 5F2A resp", "Tag 5F36 resp", "Tag 9C resp", "Tag 9F02 resp", "Tag 9F03 resp", "Tag 9F09 resp", "Tag 9F15 resp", "Tag 9F1B resp", "Tag 9F1A resp", "Tag 9F33 resp", "Tag 9F35 resp", "Tag 9F40 resp", "Tag 9F4E resp", "Tag 9F53 resp", "Tag 9F58 resp", "Tag 9F59 resp", "Tag 9F5A resp", "Tag 9F5D resp", "Tag 9F5E resp", "Tag 9F5F resp", "Tag 9F66 resp", "Tag 9F6D resp", "Tag 9F7C resp", "Tag DF28 resp", "Tag DF29 resp", "Tag DF2A resp", "Tag DF2B resp", "Tag DF2C resp", "Tag DF51 resp", "Tag DF63 resp", "Tag DF64 resp", "Tag DF65 resp", "Tag DF66 resp", "Tag DF7C resp", "Tag DF7D resp", "Tag DF7E resp", "Tag FFF0 resp", "Tag FFF1 resp", "Tag FFF2 resp", "Tag FFF3 resp", "Tag FFF4 resp", "Tag FFF5 resp", "Tag FFF7 resp", "Tag FFF8 resp", "Tag FFF9 resp", "Tag FFFA resp", "Tag FFFB resp", "Tag FFFC resp", "Tag FFFD resp", "Tag FFFE resp", "Tag FFFF resp", "get all AIDs default byte count", "Mc AID (CL) resp", "Star AID (CL) resp", "Maestro AID (CL) resp", "Visa AID (CL) resp", "Electron AID (CL) resp", "Vintr AID (CL) resp", "Vplus AID (CL) resp", "Speed AID (CL) resp", "QuicPay (JCB App) resp", "Interac resp", "Disc AID (CL) resp", "Amex AID (CL) resp", "Desfire AID (CL) resp", "Mc (CT EMV) resp", "Visa (CT EMV) resp", "Gmad (CL) resp", "get all group default byte count", "default group 0 (CL) resp", "default group 1 (CL) resp", "default group 2 (CL) resp", "default group 6 (CL) resp", "default group 8 (CT) resp", "--------------------", "9A", "9F21", "DF26", "DF68", "DF6A", "DF75", "DF7F", "97", "9C", "9F09", "9F40", "9F66", "9F6D", "9F7C", "9F1E", "9F6E", "DF8104", "DF8105", "DF811A", "DF812D", "DF8130", "DF8131", "FF69"]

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
#  Converted from GRDP001.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "GRDP001"
cbCrLf = EMPTY
errorCounter = EMPTY
NO = EMPTY
YES = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP001")
try:
    YES = 6
    NO = 7
    errorCounter = 0
    reset()
    log("--- Set Params (04-00) on 5F2A")
    send("Set Params (04-00) on 5F2A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 5F2A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 5F36")
    send("Set Params (04-00) on 5F36", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 5F36.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9C")
    send("Set Params (04-00) on 9C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F02")
    send("Set Params (04-00) on 9F02", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F02.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F03")
    send("Set Params (04-00) on 9F03", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F03.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F09")
    send("Set Params (04-00) on 9F09", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F09.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F15")
    send("Set Params (04-00) on 9F15", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F15.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F1A")
    send("Set Params (04-00) on 9F1A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F1A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F1B")
    send("Set Params (04-00) on 9F1B", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F1B.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F33")
    send("Set Params (04-00) on 9F33", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F33.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F35")
    send("Set Params (04-00) on 9F35", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F35.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F40")
    send("Set Params (04-00) on 9F40", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F40.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F4E")
    send("Set Params (04-00) on 9F4E", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F4E.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F53")
    send("Set Params (04-00) on 9F53", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F53.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F58")
    send("Set Params (04-00) on 9F58", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 5F58.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F59")
    send("Set Params (04-00) on 9F59", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 59F59.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F5A")
    send("Set Params (04-00) on 9F5A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F5A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F5D")
    send("Set Params (04-00) on 9F5D", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F5D.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F5E")
    send("Set Params (04-00) on 9F5E", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F5E.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F5F")
    send("Set Params (04-00) on 9F5F", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F5F.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F66")
    send("Set Params (04-00) on 9F66", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F66.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F6D")
    send("Set Params (04-00) on 9F6D", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F6D.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F7C")
    send("Set Params (04-00) on 9F7C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F7C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF28")
    send("Set Params (04-00) on DF28", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF28.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF29")
    send("Set Params (04-00) on DF29", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF29.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF2A")
    send("Set Params (04-00) on DF2A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF2A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF2B")
    send("Set Params (04-00) on DF2B", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF2B.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF2C")
    send("Set Params (04-00) on DF2C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF2C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF51")
    send("Set Params (04-00) on DF51", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF51.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF63")
    send("Set Params (04-00) on DF63", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF63.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF64")
    send("Set Params (04-00) on DF64", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF64.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF65")
    send("Set Params (04-00) on DF65", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF65.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF66")
    send("Set Params (04-00) on DF66", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF66.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF7C")
    send("Set Params (04-00) on DF7C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF7C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF7D")
    send("Set Params (04-00) on DF7D", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF7D.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF7E")
    send("Set Params (04-00) on DF7E", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF7E.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF0")
    send("Set Params (04-00) on FFF0", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF0.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF1")
    send("Set Params (04-00) on FFF1", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF1.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF2")
    send("Set Params (04-00) on FFF2", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF2.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF3")
    send("Set Params (04-00) on FFF3", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF3.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF4")
    send("Set Params (04-00) on FFF4", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF4.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF5")
    send("Set Params (04-00) on FFF5", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF5.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF7")
    send("Set Params (04-00) on FFF7", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF7.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF8")
    send("Set Params (04-00) on FFF8", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF8.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFF9")
    send("Set Params (04-00) on FFF9", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFF9.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFA")
    send("Set Params (04-00) on FFFA", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFA.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFB")
    send("Set Params (04-00) on FFFB", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFB.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFC")
    send("Set Params (04-00) on FFFC", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFC.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFD")
    send("Set Params (04-00) on FFFD", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFD.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFE")
    send("Set Params (04-00) on FFFE", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFE.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on FFFF")
    send("Set Params (04-00) on FFFF", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FFFF.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9A")
    send("Set Params (04-00) on 9A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("9A", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on 9F21")
    send("Set Params (04-00) on 9F21", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F21.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("9F21", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F21 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF26")
    send("Set Params (04-00) on DF26", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF26.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("DF26", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF26 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF68")
    send("Set Params (04-00) on DF68", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF68.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("DF68", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF68 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF6A")
    send("Set Params (04-00) on DF6A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF6A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("DF6A", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF6A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF75")
    send("Set Params (04-00) on DF75", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF75.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("DF75", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF75 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Params (04-00) on DF7F")
    send("Set Params (04-00) on DF7F", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF7F.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Params (03-02)", tmo=3000)
    result = wait("DF7F", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF7F is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 97")
    send("Set (04-03) on 97", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 97.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("97", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 97 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9C")
    send("Set (04-03) on 9C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9C", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F09")
    send("Set (04-03) on 9F09", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F09.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F09", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F09 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F40")
    send("Set (04-03) on 9F40", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F40.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F40", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F40 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F66")
    send("Set (04-03) on 9F66", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F66.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F66", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F66 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F6D")
    send("Set (04-03) on 9F6D", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F6D.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F6D", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F6D is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F7C")
    send("Set (04-03) on 9F7C", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F7C.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F7C", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F7C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F1E")
    send("Set (04-03) on 9F1E", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F1E.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F1E", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F1E is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on 9F6E")
    send("Set (04-03) on 9F6E", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag 9F6E.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("9F6E", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag 9F6E is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF8104")
    send("Set (04-03) on DF8104", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF8104.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF8104", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF8104 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF8105")
    send("Set (04-03) on DF8105", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF8105.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF8105", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF8105 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF811A")
    send("Set (04-03) on DF811A", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF811A.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF811A", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF811A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF812D")
    send("Set (04-03) on DF812D", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF812D.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF812D", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF812D is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF8130")
    send("Set (04-03) on DF8130", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF8130.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF8130", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF8130 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on DF8131")
    send("Set (04-03) on DF8131", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag DF8131.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("DF8131", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag DF8131 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set (04-03) on FF69")
    send("Set (04-03) on FF69", tmo=3000)
    result = wait("positive 04-00 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set tag FF69.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    send("Get Groups 7 (03-06) ", tmo=3000)
    result = wait("FF69", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Tag FF69 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Set Param to Default (04-09)")
    send("Set Param to Default (04-09)", tmo=12000)
    result = wait("positive 04-00 resp", 1, 12000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Failed to set param to default. Test aborted ...", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Get param byte count", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Get param byte count is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 5F2A resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 5F2A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 5F36 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 5F36 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9C resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F02 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F02 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F03 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F03 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F09 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F09 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F15 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F15 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F1A resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F1A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F1B resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F1B is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F33 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F33 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F35 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F35 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F40 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F40 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F4E resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F4E is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F53 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F53 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F58 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F58 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F59 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F59 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F5A resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F5A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F5D resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F5D is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F5E resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F5E is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F5F resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F5F is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F66 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F66 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F6D resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F6D is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag 9F7C resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag 9F7C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF28 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF28 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF29 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF29 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF2A resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF2A is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF2B resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF2B is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF2C resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF2C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF51 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF51 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF63 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF63 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF64 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF64 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF65 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF65 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF66 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF66 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF7C resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF7C is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF7D resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF7D is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag DF7E resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag DF7E is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF0 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF0 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF1 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF1 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF2 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF2 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF3 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF3 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF4 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF4 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF5 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF5 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF7 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF7 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF8 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF8 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFF9 resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFF9 is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFA resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFA is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFB resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFB is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFC resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFC is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFD resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFD is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFE resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFE is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=3000)
    result = wait("Tag FFFF resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Parameter Tag FFFF is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("get all AIDs default byte count", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "get all AIDs default byte count is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Mc AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Mc AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Star AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Star AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Maestro AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Maestro AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Visa AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Visa AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Electron AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Electron AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Vintr AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Vintr AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Vplus AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Vplus AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Speed AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Speed AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Disc AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Disc AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Amex AID (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Amex AID (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("QuicPay (JCB App) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "QuicPay (JCB App) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=3000)
    result = wait("Interac resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "Interac resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)", tmo=3000)
    result = wait("get all group default byte count", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "get all group default byte count is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)", tmo=3000)
    result = wait("default group 0 (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "default group 0 (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)", tmo=3000)
    result = wait("default group 1 (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "default group 1 (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)", tmo=3000)
    result = wait("default group 2 (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "default group 2 (CL) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    reset()
    log("\r\n")
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)", tmo=3000)
    result = wait("default group 6 (CL) resp", 1, 3000)
    if vb_eq(result, 0):
        log(cat("\r\n", "default group 6 (CT) resp is missing match.", cbCrLf))
        errorCounter = vb_add(errorCounter, 1)
        result = 1
    if vb_ne(errorCounter, 0):
        log(cat("\r\n", "\r\n", "Found ", errorCounter, " errors in testing. Please check the log file for details."))
        result = 0
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
