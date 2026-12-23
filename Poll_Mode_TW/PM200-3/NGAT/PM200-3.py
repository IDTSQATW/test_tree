# PM200-3
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in PM200-3.txt)
COMMANDS = {
    "Erase All Keys": "83 00",
    "Load Plaintext KPK Component (the 1st)": "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext KPK Component (the last)": "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load KPK": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43",
    "Load DUKPT key (key index 5)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46",
    "1-use AES to encrypt (C7-32)": "C7 32 01",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Data Encryption Enable (C7-36)": "C7 36 03",
    "Burst OFF": "04 00 FF F7 01 00",
    "Burst OFF (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll On Demand": "01 01 01",
    "Get Data Encryption (C7-37)": "C7 37",
    "60-16 Contact Set ICS Identification (05)": "60 16 05",
    "60-06 5C config": "60 06 07 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00",
    "01-14 = 00": "01 14 00",
    "01-14 = 02": "01 14 02",
    "01-14 = 03": "01 14 03",
    "01-14 = 04": "01 14 04",
}

# Expected replies (?? = any byte)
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

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return YES if answer == 1 else NO


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def precondition():
    global result
    clear_replies()
    log("Erase All Keys...")
    send("Erase All Keys", 2000)
    result = wait("erase key ok", 2000)
    pause(500)
    if result:
        clear_replies()
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)", 2000)
        result = wait("set dukpt type", 2000)
        pause(500)
        if result:
            clear_replies()
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)", 2000)
            result = wait("get dukpt type", 2000)
            pause(500)
            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    clear_replies()
    send("Load Plaintext KPK Component (the 1st)", 2000)
    result = wait("load kpk ok", 2000)
    pause(500)
    if result:
        clear_replies()
        send("Load Plaintext KPK Component (the last)", 2000)
        result = wait("load kpk ok", 2000)
        pause(500)
        if result:
            clear_replies()
            send("Load KPK", 2000)
            result = wait("load kpk ok", 2000)
            pause(500)
            if result:
                clear_replies()
                send("Load DUKPT key (key index 5)", 2000)
                result = wait("dukpt ok", 2000)
                pause(500)
                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


def preset():
    if result:
        precondition()
        if result:
            loadkey_D()


def msr():
    global result
    if msrcheck == YES:
        if result:
            clear_replies()
            log("--- MSR: IDT test card")
            message("Swipe IDT test card --> Click OK")
            result = wait("MSR_IDT test card", 10000)
            pause(500)
        if result:
            clear_replies()
            log("--- MSR: VISA MSD")
            message("Swipe VISA MSD --> Click OK")
            result = wait("MSR_VISA MSD_KSN 1", 10000)
            pause(500)


def ct1():
    global result
    if ctcheck == YES:
        if result:
            clear_replies()
            log("--- CT: EMV test card T=0")
            message("Insert EMV test card T=0 --> Click OK")
            message("If reader keep beeping, remove the card --> Click OK")
            result = wait("CT_T=0_KSN 1", 10000)
            pause(500)


def ct2():
    global result
    if ctcheck == YES:
        if result:
            clear_replies()
            log("--- CT: EMV test card T=0")
            message("Insert EMV test card T=0 --> Click OK")
            message("If reader keep beeping, remove the card --> Click OK")
            result = wait("CT_T=0_KSN 2", 10000)
            pause(500)


def cl():
    global i, result
    if result:
        clear_replies()
        log("--- CL: MasterCard paypass")
        message("Tap MasterCard paypass --> Click OK")
        result = wait("MC1", 1000)
        for i in range(2, 9):
            if result:
                result = wait("MC%s" % i, 1000)
        pause(500)
    if result:
        clear_replies()
        log("--- CL: VISA MSD")
        message("Tap VISA MSD --> Click OK")
        result = wait("MSD1", 1000)
        for i in range(2, 12):
            if result:
                result = wait("MSD%s" % i, 1000)
        pause(500)


# =====================================================================
#  Converted from PM200-3.pts
# =====================================================================
result = 1
ctcheck = 0
i = 0
msrcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM200-3")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = yes_no("Does reader support MSR?")
    ctcheck = yes_no("Does reader support CT?")
    if readerType != "NEO2":
        preset()
        if result:
            clear_replies()
            log("--- Data Encryption: Enable")
            send("Data Encryption Enable (C7-36)", 2000)
            result = wait("enc on", 2000)
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Poll On Demand")
        send("Poll On Demand", 3000)
        result = wait("01 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst OFF")
        if readerType != "NEO2":
            send("Burst OFF", 3000)
        if readerType == "NEO2":
            send("Burst OFF (NEO2)", 3000)
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- Get Data Encryption (C7-37)")
        send("Get Data Encryption (C7-37)", 3000)
        result = wait("C7 00, 03", 3000)
        if not result:
            log("Please set reader as encryption ON status...")
        pause(500)
    if result:
        clear_replies()
        log("--- 60-16 Contact Set ICS Identification (05)")
        send("60-16 Contact Set ICS Identification (05)", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 60-06 5C config")
        send("60-06 5C config", 3000)
        result = wait("60 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-14 = 02")
        send("01-14 = 02", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            msr()
            if msrcheck == YES:
                ct2()
            if msrcheck == NO:
                ct1()
            cl()
    if result:
        clear_replies()
        log("--- 01-14 = 03")
        send("01-14 = 03", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            preset()
            msr()
            if msrcheck == YES:
                ct2()
            if msrcheck == NO:
                ct1()
            if result:
                readercheck = yes_no("Tap card, no reaction for CL function?")
                if readercheck == NO:
                    result = 0
                else:
                    log("CL was disabled: Pass!")
    if result:
        clear_replies()
        log("--- 01-14 = 04")
        send("01-14 = 04", 3000)
        result = wait("01 00", 3000)
        pause(500)
        if result:
            preset()
            msr()
            cl()
            if result:
                readercheck = yes_no("Insert card, no reaction for CT function?")
                if readercheck == NO:
                    result = 0
                else:
                    log("CT was disabled: Pass!")
    if result:
        clear_replies()
        log("--- 01-14 = 00")
        send("01-14 = 00", 3000)
        result = wait("01 00", 3000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
