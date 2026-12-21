import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in PM200-3.txt, command body, original frame)
SEQ = {
    "Erase All Keys": ("Erase All Keys", "83 00", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 03 22"),
    "Load Plaintext KPK Component (the 1st)": ("Load Plaintext KPK Component (the 1st)", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30 9C 1B"),
    "Load Plaintext KPK Component (the last)": ("Load Plaintext KPK Component (the last)", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", "56 69 56 4F 74 65 63 68 32 00 80 00 00 65 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30 30 E6"),
    "Load KPK": ("Load KPK", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", "56 69 56 4F 74 65 63 68 32 00 80 01 00 58 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43 B8 FE"),
    "Load DUKPT key (key index 5)": ("Load DUKPT key (key index 5)", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", "56 69 56 4F 74 65 63 68 32 00 81 00 00 71 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46 76 88"),
    "1-use AES to encrypt (C7-32)": ("1-use AES to encrypt (C7-32)", "C7 32 01", "56 69 56 4F 74 65 63 68 32 00 C7 32 00 01 01 7D DF"),
    "Get account DUKPT encryption type (C7-33)": ("Get account DUKPT encryption type (C7-33)", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "Data Encryption Enable (C7-36)": ("Data Encryption Enable (C7-36)", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 97 6C"),
    "Burst OFF": ("Burst OFF", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst OFF (NEO2)": ("Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Poll On Demand": ("Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Get Data Encryption (C7-37)": ("Get Data Encryption (C7-37)", "C7 37", "56 69 56 4F 74 65 63 68 32 00 C7 37 00 00 5B C6"),
    "60-16 Contact Set ICS Identification (05)": ("60-16 Contact Set ICS Identification (05)", "60 16 05", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 05 00 00"),
    "60-06 5C config": ("60-06 5C config", "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00", "56 69 56 4F 74 65 63 68 32 00 60 06 00 2C 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00 FB 9B"),
    "01-14 = 00": ("01-14 = 00", "01 14 00", "56 69 56 4F 74 65 63 68 32 00 01 14 00 01 00 00 00"),
    "01-14 = 02": ("01-14 = 02", "01 14 02", "56 69 56 4F 74 65 63 68 32 00 01 14 00 01 02 00 00"),
    "01-14 = 03": ("01-14 = 03", "01 14 03", "56 69 56 4F 74 65 63 68 32 00 01 14 00 01 03 00 00"),
    "01-14 = 04": ("01-14 = 04", "01 14 04", "56 69 56 4F 74 65 63 68 32 00 01 14 00 01 04 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "C7 00, 03": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "MSR_IDT test card": "30 32 30 34 30 31 38 33 33 46 34 46 32 38 36 42 39 37 30 30 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 30 33",
    "MSR_VISA MSD_KSN 1": "30 32 45 36 30 30 38 30 31 37 30 30 32 38 30 30 39 32 39 32 3B 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 3D 32 30 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 32 44 32 41 37 45 41 35 43 41 30 38 39 34 32 42 42 38 41 32 33 35 38 34 36 32 45 44 30 42 41 37 34 38 32 45 31 45 31 30 45 35 30 33 32 32 33 32 33 44 46 39 37 35 31 38 30 46 44 42 43 37 43 34 31 35 30 42 34 44 36 41 30 33 33 45 41 41 45 43 42 35 46 38 32 46 36 38 45 35 41 30 43 41 38 30 31 39 37 31 37 31 30 42 43 37 46 41 44 32 43 36 32 46 39 41 38 41 37 45 31 30 33 43 37 42 36 34 38 30 41 41 37 34 34 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 30 33",
    "CT_T=0_KSN 1": "44 46 45 45 31 32 30 41 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 44 46 45 45 32 35 30 32 30 32 30 33 34 46 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 35 30 30 41 35 36 34 39 35 33 34 31 34 33 35 32 34 35 34 34 34 39 35 34 44 46 45 46 35 44 31 31 34 37 36 31 43 43 43 43 43 43 43 43 30 30 31 30 44 32 30 31 32 32 30 31 43 43 43 43 43 43 43 43 43 43 35 37 32 30 44 43 39 46 39 37 44 33 46 32 37 36 44 30 34 43 32 33 32 34 32 38 36 35 46 32 35 44 37 33 35 37 43 34 33 34 41 44 32 44 33 35 32 42 46 33 45 45 30 38 33 35 42 46 42 30 35 41 42 39 33 44 46 39 44 46 45 46 35 42 30 38 34 37 36 31 43 43 43 43 43 43 43 43 30 30 31 30 35 41 31 30 35 38 37 37 32 45 42 45 46 43 34 45 45 32 34 35 45 35 42 44 46 31 32 45 37 30 31 33 34 32 35 42 35 46 32 30 30 46 34 36 35 35 34 43 34 43 32 30 34 36 35 35 34 45 34 33 35 34 34 39 34 46 34 45 34 31 34 43 35 46 32 34 30 33 32 30 31 32 33 31 35 46 32 35 30 33 39 35 30 37 30 31 35 46 32 38 30 32 30 38 34 30 35 46 32 41 30 32 30 38 34 30 35 46 32 44 30 38 36 35 37 33 36 35 36 45 36 36 37 32 36 34 36 35 35 46 33 34 30 31 30 31 35 46 35 37 30 31 30 30 38 32 30 32 35 43 30 30 38 34 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 38 41 30 32 35 41 33 33 38 43 31 37 39 35 30 35 39 42 30 32 39 46 30 32 30 36 39 46 30 33 30 36 39 46 31 41 30 32 35 46 32 41 30 32 39 41 30 33 39 43 30 31 39 46 33 37 30 34 38 44 32 46 35 46 32 30 30 46 35 37 31 31 39 46 31 46 31 36 35 41 30 38 35 46 33 34 30 31 39 46 30 45 30 35 39 46 30 46 30 35 39 46 30 44 30 35 35 46 32 35 30 33 35 46 32 34 30 33 35 46 32 38 30 32 39 46 30 37 30 32 39 46 30 38 30 32 35 46 33 30 30 32 39 46 34 32 30 32 38 45 30 43 38 46 30 31 38 45 30 43 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 35 46 30 33 30 30 30 30 39 35 30 35 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 39 39 30 30 39 42 30 32 45 38 30 30 39 43 30 31 30 30 39 46 30 32 30 36 30 30 30 30 30 30 30 30 30 30 30 31 39 46 30 33 30 36 30 30 30 30 30 30 30 30 30 30 30 30 39 46 31 33 30 30 39 46 32 30 30 30 39 46 33 34 30 33 35 46 30 33 30 32 39 46 33 36 30 32 30 30 30 31 39 46 33 37 30 34 ?? ?? ?? ?? ?? ?? ?? ?? 39 46 33 38 31 32 39 46 31 41 30 32 39 46 33 33 30 33 39 46 34 30 30 35 39 46 31 42 30 34 39 46 30 39 30 32 39 46 33 35 30 31 39 46 33 39 30 31 30 37 39 46 34 44 30 30 39 46 34 46 30 30 39 46 35 33 30 31 35 32 39 46 35 42 30 30 39 46 31 30 30 37 30 36 30 31 31 41 30 33 39 30 30 30 30 30 39 46 32 36 30 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 39 46 32 37 30 31 38 30 44 46 45 46 34 43 30 36 30 30 32 34 30 30 30 30 30 30 30 30 44 46 45 46 34 44 33 30 32 44 32 41 37 45 41 35 43 41 30 38 39 34 32 42 42 38 41 32 33 35 38 34 36 32 45 44 30 42 41 37 46 31 42 43 36 43 33 39 43 31 38 35 38 43 39 43 32 44 44 42 32 31 35 44 30 39 45 39 45 31 32 44 46 38 33 43 44 36 37 41 32 41 35 33 45 36 35 35 35 33 41 41 32 42 33 30 37 43 30 45 44 43 32 38 44 46 45 45 32 36 30 31 43 32 44 46 45 43 31 38 30 39 35 36 33 31 32 45 33 31 33 30 32 45 33 30 33 33 33 37 44 46 45 46 35 37",
    "CT_T=0_KSN 2": "44 46 45 45 31 32 30 41 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 32 44 46 45 45 32 35 30 32 30 32 30 33 34 46 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 35 30 30 41 35 36 34 39 35 33 34 31 34 33 35 32 34 35 34 34 34 39 35 34 44 46 45 46 35 44 31 31 34 37 36 31 43 43 43 43 43 43 43 43 30 30 31 30 44 32 30 31 32 32 30 31 43 43 43 43 43 43 43 43 43 43 35 37 32 30 31 34 44 35 45 36 31 42 45 36 31 41 38 37 44 30 43 42 41 42 30 45 35 41 45 44 45 31 36 41 41 37 44 46 46 31 42 37 46 43 30 43 32 42 35 41 37 39 36 39 45 34 34 42 44 37 45 38 38 37 36 33 30 46 44 46 45 46 35 42 30 38 34 37 36 31 43 43 43 43 43 43 43 43 30 30 31 30 35 41 31 30 44 46 31 41 31 46 45 43 39 33 32 45 31 46 30 37 32 45 36 41 41 36 33 41 42 44 38 35 45 31 36 45 35 46 32 30 30 46 34 36 35 35 34 43 34 43 32 30 34 36 35 35 34 45 34 33 35 34 34 39 34 46 34 45 34 31 34 43 35 46 32 34 30 33 32 30 31 32 33 31 35 46 32 35 30 33 39 35 30 37 30 31 35 46 32 38 30 32 30 38 34 30 35 46 32 41 30 32 30 38 34 30 35 46 32 44 30 38 36 35 37 33 36 35 36 45 36 36 37 32 36 34 36 35 35 46 33 34 30 31 30 31 35 46 35 37 30 31 30 30 38 32 30 32 35 43 30 30 38 34 30 37 41 30 30 30 30 30 30 30 30 33 31 30 31 30 38 41 30 32 35 41 33 33 38 43 31 37 39 35 30 35 39 42 30 32 39 46 30 32 30 36 39 46 30 33 30 36 39 46 31 41 30 32 35 46 32 41 30 32 39 41 30 33 39 43 30 31 39 46 33 37 30 34 38 44 32 46 35 46 32 30 30 46 35 37 31 31 39 46 31 46 31 36 35 41 30 38 35 46 33 34 30 31 39 46 30 45 30 35 39 46 30 46 30 35 39 46 30 44 30 35 35 46 32 35 30 33 35 46 32 34 30 33 35 46 32 38 30 32 39 46 30 37 30 32 39 46 30 38 30 32 35 46 33 30 30 32 39 46 34 32 30 32 38 45 30 43 38 46 30 31 38 45 30 43 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 35 46 30 33 30 30 30 30 39 35 30 35 34 32 ?? ?? 30 30 30 30 30 30 39 39 30 30 39 42 30 32 45 38 30 30 39 43 30 31 30 30 39 46 30 32 30 36 30 30 30 30 30 30 30 30 30 30 30 31 39 46 30 33 30 36 30 30 30 30 30 30 30 30 30 30 30 30 39 46 31 33 30 30 39 46 32 30 30 30 39 46 33 34 30 33 35 46 30 33 30 32 39 46 33 36 30 32 30 30 30 31 39 46 33 37 30 34 ?? ?? ?? ?? ?? ?? ?? ?? 39 46 33 38 31 32 39 46 31 41 30 32 39 46 33 33 30 33 39 46 34 30 30 35 39 46 31 42 30 34 39 46 30 39 30 32 39 46 33 35 30 31 39 46 33 39 30 31 30 37 39 46 34 44 30 30 39 46 34 46 30 30 39 46 35 33 30 31 35 32 39 46 35 42 30 30 39 46 31 30 30 37 30 36 30 31 31 41 30 33 39 30 30 30 30 30 39 46 32 36 30 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 39 46 32 37 30 31 38 30 44 46 45 46 34 43 30 36 30 30 32 34 30 30 30 30 30 30 30 30 44 46 45 46 34 44 33 30 42 45 41 30 38 44 43 30 39 31 42 43 39 31 38 46 42 31 44 44 32 35 30 39 30 35 30 41 37 34 44 42 35 46 32 43 45 33 35 34 39 45 44 45 37 44 44 45 41 39 45 37 30 41 38 46 31 38 37 39 45 37 37 46 31 36 39 46 42 34 46 33 46 46 44 44 36 46 30 46 33 38 38 46 36 35 45 38 42 33 32 33 36 42 37 42 44 46 45 45 32 36 30 31 43 32 44 46 45 43 31 38 30 39 35 36 33 31 32 45 33 31 33 30 32 45 33 30 33 33 33 37 44 46 45 46 35 37",
    "MSD1": "44 46 45 45 31 32 30 41 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30",
    "MSD2": "44 46 45 46 35 46 34 43 32 41 33 34 33 37 33 36 33 31 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 33 30 33 30 33 31 33 30 35 45 34 36 35 35 34 43 34 43 32 46 34 36 35 35 34 45 34 33 35 34 34 39 34 46 34 45 34 31 34 43 35 45 33 32 33 30 33 31 33 32 33 31 33 32 33 30 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41",
    "MSD3": "46 46 45 45 31 33",
    "MSD4": "44 46 45 46 36 30 32 35 33 34 33 37 33 36 33 31 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 33 30 33 30 33 31 33 30 33 44 33 32 33 30 33 31 33 32 33 31 33 32 33 30 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41 32 41",
    "MSD5": "46 46 45 45 31 34",
    "MSD6": "44 46 45 46 35 44 31 33 34 37 36 31 43 43 43 43 43 43 43 43 30 30 31 30 44 32 30 31 32 31 32 30 43 43 43 43 43 43 43 43 43 43 43 43 43 43",
    "MSD7": "35 37",
    "MSD8": "44 46 45 45 32 36 30 31 44 33",
    "MSD9": "44 46 45 46 34 44 33 30",
    "MSD10": "44 46 45 43 31 38 31 34 35 36 36 39 37 33 36 31 32 30 35 36 34 33 35 30 35 33 32 30 33 32 32 45 33 31 32 45 33 33 32 30 37 36 33 31 32 45 33 30",
    "MSD11": "44 46 45 46 35 37",
    "MC1": "44 46 45 45 31 32 30 41 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30",
    "MC2": "44 46 45 46 35 43 33 45",
    "MC3": "35 36",
    "MC4": "44 46 45 46 35 45 31 33",
    "MC5": "39 46 36 42",
    "MC6": "44 46 45 46 34 44 33 30",
    "MC7": "44 46 45 43 31 38 31 37 34 44 36 31 37 33 37 34 36 35 37 32 34 33 36 31 37 32 36 34 32 30 37 36 33 33 32 45 33 31 32 45 33 32 32 30 37 36 33 31 32 45 33 30 33 34",
    "MC8": "44 46 45 46 35 37",
}
RX_ORDER = ["erase key ok", "set dukpt type", "get dukpt type", "load kpk ok", "dukpt ok", "enc on", "C7 00, 03", "60 00", "01 00", "04 00", "MSR_IDT test card", "MSR_VISA MSD_KSN 1", "CT_T=0_KSN 1", "CT_T=0_KSN 2", "MSD1", "MSD2", "MSD3", "MSD4", "MSD5", "MSD6", "MSD7", "MSD8", "MSD9", "MSD10", "MSD11", "MC1", "MC2", "MC3", "MC4", "MC5", "MC6", "MC7", "MC8"]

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
#  Converted from PM200-3.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "PM200-3"
ctcheck = EMPTY
i = EMPTY
msrcheck = EMPTY
readercheck = EMPTY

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

def preset():
    if vb_ne(result, 0):
        precondition()
        if vb_ne(result, 0):
            loadkey_D()

def msr():
    global result
    if vb_eq(msrcheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- MSR: IDT test card")
            msgbox("Swipe IDT test card --> Click OK")
            result = wait("MSR_IDT test card", 1, 10000)
            pause(500)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- MSR: VISA MSD")
            msgbox("Swipe VISA MSD --> Click OK")
            result = wait("MSR_VISA MSD_KSN 1", 1, 10000)
            pause(500)

def ct1():
    global result
    if vb_eq(ctcheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- CT: EMV test card T=0")
            msgbox("Insert EMV test card T=0 --> Click OK")
            msgbox("If reader keep beeping, remove the card --> Click OK")
            result = wait("CT_T=0_KSN 1", 1, 10000)
            pause(500)

def ct2():
    global result
    if vb_eq(ctcheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- CT: EMV test card T=0")
            msgbox("Insert EMV test card T=0 --> Click OK")
            msgbox("If reader keep beeping, remove the card --> Click OK")
            result = wait("CT_T=0_KSN 2", 1, 10000)
            pause(500)

def cl():
    global i, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- CL: MasterCard paypass")
        msgbox("Tap MasterCard paypass --> Click OK")
        result = wait("MC1", 1, 1000)
        i = 2
        _t1_end = vb_num(8)
        _t1_step = vb_num(1)
        while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
            if vb_ne(result, 0):
                result = wait(cat("MC", i), 1, 1000)
            i = vb_num(i) + _t1_step
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- CL: VISA MSD")
        msgbox("Tap VISA MSD --> Click OK")
        result = wait("MSD1", 1, 1000)
        i = 2
        _t2_end = vb_num(11)
        _t2_step = vb_num(1)
        while (vb_num(i) <= _t2_end) if _t2_step >= 0 else (vb_num(i) >= _t2_end):
            if vb_ne(result, 0):
                result = wait(cat("MSD", i), 1, 1000)
            i = vb_num(i) + _t2_step
        pause(500)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200-3")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = msgbox("Does reader support MSR?", 4)
    ctcheck = msgbox("Does reader support CT?", 4)
    if vb_ne(readerType, "NEO2"):
        preset()
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- Data Encryption: Enable")
            send("Data Encryption Enable (C7-36)", tmo=2000)
            result = wait("enc on", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 01-14 = 00")
        send("01-14 = 00", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll On Demand")
        send(" Poll On Demand", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst OFF")
        if vb_ne(readerType, "NEO2"):
            send("Burst OFF", tmo=3000)
        if vb_eq(readerType, "NEO2"):
            send("Burst OFF (NEO2)", tmo=3000)
        result = wait("04 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", tmo=3000)
        result = wait("C7 00, 03", 1, 3000)
        if vb_eq(result, 0):
            log(cat("\r\n", "Please set reader as encryption ON status..."))
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (05)")
        send("60-16 Contact Set ICS Identification (05)", tmo=3000)
        result = wait("60 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 5C config")
        send("60-06 5C config", tmo=3000)
        result = wait("60 00", 1, 3000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 01-14 = 02")
        send("01-14 = 02", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
        if vb_ne(result, 0):
            msr()
            if vb_eq(msrcheck, 6):
                ct2()
            if vb_eq(msrcheck, 7):
                ct1()
            cl()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 01-14 = 03")
        send("01-14 = 03", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
        if vb_ne(result, 0):
            preset()
            msr()
            if vb_eq(msrcheck, 6):
                ct2()
            if vb_eq(msrcheck, 7):
                ct1()
            if vb_ne(result, 0):
                readercheck = msgbox("Tap card, no reaction for CL function?", 4)
                if vb_eq(readercheck, 7):
                    result = 0
                else:
                    log(cat("\r\n", "\r\n", "CL was disabled: Pass!"))
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 01-14 = 04")
        send("01-14 = 04", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
        if vb_ne(result, 0):
            preset()
            msr()
            cl()
            if vb_ne(result, 0):
                readercheck = msgbox("Insert card, no reaction for CT function?", 4)
                if vb_eq(readercheck, 7):
                    result = 0
                else:
                    log(cat("\r\n", "\r\n", "CT was disabled: Pass!"))
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 01-14 = 00")
        send("01-14 = 00", tmo=3000)
        result = wait("01 00", 1, 3000)
        pause(500)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
