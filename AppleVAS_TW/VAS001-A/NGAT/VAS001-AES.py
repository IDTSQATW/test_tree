import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in VAS001-AES.txt, command body, original frame)
SEQ = {
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 5B C6"),
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 9C 1B"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 30 E6"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43 B8 FE"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46 76 88"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Set AID (ISIS)": ("Set AID (ISIS)", "04 02 FF E4 01 00 9F 06 09 A0 00 00 04 85 10 01 01 01 FF E1 01 00 FF E5 01 10 FF E2 01 17 FF E7 01 00 FF E8 01 03", "56 69 56 4F 74 65 63 68 32 00 04 02 00 24 FF E4 01 00 9F 06 09 A0 00 00 04 85 10 01 01 01 FF E1 01 00 FF E5 01 10 FF E2 01 17 FF E7 01 00 FF E8 01 03 73 D8"),
    "Get AID (ISIS)": ("Get AID (ISIS)", "03 04 9F 06 09 A0 00 00 04 85 10 01 01 01", "56 69 56 4F 74 65 63 68 32 00 03 04 00 0C 9F 06 09 A0 00 00 04 85 10 01 01 01 83 C7"),
    "Turn On ISIS": ("Turn On ISIS", "04 00 FF F3 02 1B FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 1B FF D4 6B"),
    "------- Misc -----------------------": ("------- Misc -----------------------", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "reset to default": ("reset to default", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Ping": ("Ping", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "One beep all led on": ("One beep all led on", "01 02 FF 01 FF 01", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 FF 01 FF 01 F9 77"),
    "Cancel Transaction": ("Cancel Transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "Get Transaction Result": ("Get Transaction Result", "03 00", "56 69 56 4F 74 65 63 68 32 00 03 00 00 00 3B FF"),
    "ACT- VAS Only, Non Ex": ("ACT- VAS Only, Non Ex", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 00 00"),
    "ACT- VAS and Pay, Non Ex": ("ACT- VAS and Pay, Non Ex", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01 00 00"),
    "ACT- VAS or Pay, Non Ex": ("ACT- VAS or Pay, Non Ex", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00 00 00"),
    "ACT- Pay only, Non Ex": ("ACT- Pay only, Non Ex (2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03 00 00"),
    "ACT- VAS Only, Ex set": ("ACT- VAS Only, Ex set", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 00 00"),
    "ACT- VAS and Pay,  Ex set": ("ACT- VAS and Pay, Ex set", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01 00 00"),
    "ACT- VAS or Pay, Ex set": ("ACT- VAS or Pay, Ex set", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00 00 00"),
    "ACT- Pay only, Ex set": ("ACT- Pay only, Ex set", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 28 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03 00 00"),
    "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment": ("ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 3F DF 50 08 18 0B 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 21 DF 11 07 20 11 05 19 08 00 30 DF 12 02 01 00 DF 31 04 55 66 77 01 DF 32 04 88 77 66 55 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 40 00 50 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 3F DF 50 08 18 0B 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 21 DF 11 07 20 11 05 19 08 00 30 DF 12 02 01 00 DF 31 04 55 66 77 01 DF 32 04 88 77 66 55 DF 33 01 F0 00 00"),
    "E-ACT- VAS Only ": ("E-ACT- VAS Only", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", "56 69 56 4F 74 65 63 68 32 00 02 20 00 2D 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 8A 3A"),
    "E-ACT (SMART TAP only)": ("E-ACT (SMART TAP only)", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 03 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 48 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 03 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 DF 58"),
    "E-ACT (SMART TAP only, NO Pay)": ("E-ACT (SMART TAP only, NO Pay)", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 02 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 48 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 02 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 26 F0"),
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 0B 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 5C 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 0B 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 45 CC"),
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.": ("E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0A 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 5C 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0A 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 85 15"),
    "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 5C 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 1E AD"),
    "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.", "02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", "56 69 56 4F 74 65 63 68 32 00 02 20 00 5C 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0 F2 EA"),
    "--------------------------------------------------------------------------------------------------------------": ("--------------------------------------------------------------------------------------------------------------", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "-----------------------------------------------Apple Vas-----------------------------------------------": ("-----------------------------------------------Apple Vas-----------------------------------------------", "18 01", "56 69 56 4F 74 65 63 68 32 00 18 01 00 00 B3 CD"),
    "Activate Transaction w/ Amt Auth = 0.01": ("Activate Transaction w/ Amt Auth = 0.01", "02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0D 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 00 00"),
    "ACTAmt= 0.01 FFEE06 9F22 9F26": ("ACTAmt= 0.01 FFEE06 9F22 9F26", "02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1D 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 00 00"),
    "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B": ("ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B", "02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 14 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 25 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 14 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 00 00"),
    "ACT - VAS Only": ("ACT - VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS Only (NEO2)": ("ACT - VAS Only (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 00 00"),
    "ACT - VAS OR Pay": ("ACT - VAS OR Pay", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS AND Pay": ("ACT - VAS AND Pay", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - Pay Only": ("ACT - Pay Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS URL Only Protocol": ("ACT - VAS URL Only Protocol", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 00 00"),
    "ACT - VAS Only - Beeps & Silent CommErr": ("ACT - VAS Only - Beeps & Silent CommErr", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07 00 00"),
    "ACT - VAS OR Pay - Beeps & Silent CommErr": ("ACT - VAS OR Pay - Beeps & Silent CommErr", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS AND Pay - Beeps & Silent CommErr": ("ACT - VAS AND Pay - Beeps & Silent CommErr", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - Pay Only -  Beeps & Silent CommErr": ("ACT - Pay Only - Beeps & Silent CommErr", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS Only URL Protocol -  Beeps & Silent CommErr": ("ACT - VAS Only URL Protocol - Beeps & Silent CommErr", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 00 00"),
    "Clear Merchant 1": ("Clear Merchant 1", "04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D EC"),
    "Clear Merchant 2": ("Clear Merchant 2", "04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6B 09"),
    "Clear Merchant 3": ("Clear Merchant 3", "04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 96 A5"),
    "Clear Merchant 4": ("Clear Merchant 4", "04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 06 D3"),
    "Clear Merchant 5": ("Clear Merchant 5", "04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FB 7F"),
    "Clear Merchant 6": ("Clear Merchant 6", "04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DD 9A"),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": ("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest", "04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 25 B1"),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL": ("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL", "04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 91 0C"),
    "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is": ("Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is", "04 11 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E1 9C"),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks": ("Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks", "04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 06 00"),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL": ("Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL", "04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E7 6F"),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 BD 5C"),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1": ("Set Merchant 5 - pass.com.coke.mycokerewards.test1", "04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 73 AC"),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL": ("Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL", "04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
    "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest": ("Set Merchant 6 - pass.com.apple.wallet.vas.prodtest", "04 11 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B5 C7"),
    "Get Merchant 1 ": ("Get Merchant 1", "03 11 01", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 01 F3 6B"),
    "Get Merchant 2 ": ("Get Merchant 2", "03 11 02", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 02 90 5B"),
    "Get Merchant 3 ": ("Get Merchant 3", "03 11 03", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 03 B1 4B"),
    "Get Merchant 4 ": ("Get Merchant 4", "03 11 04", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 04 56 3B"),
    "Get Merchant 5 ": ("Get Merchant 5", "03 11 05", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 05 77 2B"),
    "Get Merchant 6 ": ("Get Merchant 6", "03 11 06", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 06 14 1B"),
    "Set Baudrate to 115200": ("Set Baudrate to 115200", "30 01 05", "56 69 56 4F 74 65 63 68 32 00 30 01 00 01 05 00 00"),
    "BC Enable": ("BC Enable", "04 00 DF 59 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 59 01 01 4B AF"),
    "BC Disable": ("BC Disable", "04 00 DF 59 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 59 01 00 6A BF"),
    "Get ViVOpay Module Version ": ("Get ViVOpay Module Version", "09 20", "56 69 56 4F 74 65 63 68 32 00 09 20 00 00 56 11"),
    "Reset All Parameters Default (04-09)": ("Reset All Parameters Default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Set Poll Mode - Auto Poll": ("Set Poll Mode - Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Set Poll Mode - Poll On Demand": ("Set Poll Mode - Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Set EMV Parameters - Disable Burst FF F7 01 00": ("Set EMV Parameters - Disable Burst FF F7 01 00", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Set EMV Parameters - Enable Burst FF F7 01 01": ("Set EMV Parameters - Enable Burst FF F7 01 01", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "Get Parameters": ("Get Parameters", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Generic 04-xx + resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get pass.com.apple.wallet.vas.test_Starbucks resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
    "Get pass.com.apple.wallet.panera resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get pass.com.apple.wallet.panera w/URL resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "Vas only resp": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "9F25 - Panera Bread": "9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "9F27 - Vas data generic resp": "9F 27",
    "Payment resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Amazon visa pan in track 1 resp": "42 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Amazon visa pan in track 2 resp": "25 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Visa AID resp": "84 07 A0 00 00 00 03 10 10",
    "9F39 CL MSD resp": "9F 39 01 91",
    "Payment AID tag 84 generic resp": "84 ?? A0 00 00",
    "DFEE26": "DF EE 26 01 C3",
    "DFEE26 (NEO2)": "DF EE 26",
}
RX_ORDER = ["C7-37 resp", "erase key ok", "set dukpt type", "get dukpt type", "enc on", "load kpk ok", "dukpt ok", "Generic 04-xx + resp", "Get pass.com.apple.wallet.vas.test_Starbucks resp", "Get pass.com.apple.wallet.panera resp", "Get pass.com.apple.wallet.panera w/URL resp", "Vas only resp", "9F25 - Panera Bread", "9F27 - Vas data generic resp", "Payment resp", "Amazon visa pan in track 1 resp", "Amazon visa pan in track 2 resp", "Visa AID resp", "9F39 CL MSD resp", "Payment AID tag 84 generic resp", "DFEE26", "DFEE26 (NEO2)"]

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
#  Converted from VAS001-AES.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "VAS001-AES"
countf = EMPTY
errFlg = EMPTY
prompt2 = EMPTY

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
DL.SetWindowText("Blue", "TEST CASE: VAS001-AES")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(readerType, "NEO2"):
        precondition()
        if vb_ne(result, 0):
            loadkey_D()
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Get DUKPT Key Encryption Type... (AES)")
            send("Get account DUKPT encryption type (C7-33)", tmo=1000)
            result = wait("get dukpt type", 1, 1000)
    if vb_ne(result, 0):
        reset()
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", tmo=2000)
        result = wait("C7-37 resp", 1, 2000)
    else:
        countf = vb_add(countf, 1)
    errFlg = 0
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks ")
        send("Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks", tmo=10000)
        result = wait("Generic 04-xx + resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
        send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", tmo=10000)
        result = wait("Generic 04-xx + resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Merchant 3  ")
        send("Get Merchant 3 ", tmo=10000)
        result = wait("Get pass.com.apple.wallet.vas.test_Starbucks resp", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Merchant 4  ")
        send("Get Merchant 4 ", tmo=10000)
        result = wait("Get pass.com.apple.wallet.panera w/URL resp", 1, 10000)
    if vb_ne(result, 0):
        prompt2 = "Click OK --> Present iPhone w/ pass for Panera Bread..."
        result = msgbox(prompt2, 0, "Acivate Transaction")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- ACT - VAS Only *** ", readerType))
        if vb_ne(readerType, "NEO2"):
            send(" ACT - VAS Only", tmo=32000)
        if vb_eq(readerType, "NEO2"):
            send(" ACT - VAS Only (NEO2)", tmo=32000)
        result = wait("Vas only resp", 1, 32000)
        pause(1000)
        if vb_ne(result, 0):
            result = wait("9F25 - Panera Bread", 1, 2000)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F25 is either missing or having a wrong value", "\r\n"))
                errFlg = vb_add(errFlg, 1)
                result = 1
        if vb_ne(result, 0):
            result = wait("9F27 - Vas data generic resp", 1, 2000)
            if vb_eq(result, 0):
                log(cat("\r\n", "9F27 is either missing or having a wrong value", "\r\n"))
                errFlg = vb_add(errFlg, 1)
                result = 1
        if vb_ne(result, 0):
            if vb_ne(readerType, "NEO2"):
                result = wait("DFEE26", 1, 2000)
            if vb_eq(readerType, "NEO2"):
                result = wait("DFEE26 (NEO2)", 1, 2000)
            if vb_eq(result, 0):
                log(cat("\r\n", "DFEE26 is either missing or having a wrong value", "\r\n"))
                errFlg = vb_add(errFlg, 1)
                result = 1
        if vb_ne(result, 0):
            result = wait("Payment AID tag 84 generic resp", 1, 1000)
            if vb_ne(result, 0):
                log(cat("\r\n", "Unexpected payment data may come up! Please analyze the data log for conclusion.", "\r\n"))
                errFlg = vb_add(errFlg, 1)
            else:
                result = 1
    if truthy(vb_or(vb_eq(result, 0), vb_ne(errFlg, 0))):
        result = 0
    else:
        result = 1
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
