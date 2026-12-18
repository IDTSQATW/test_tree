#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1000 - JIRA BTM-122: [VP3300 Bluetooth][v1.01.079][MSR] Encryption ON, cmd 02-40 RX,
#           MSR transaction result had incorrect encryption track data (converted from EMA1000.pts)
# Commands are the TIDs in EMA1000.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


def responses():
    # All responses received for the last command, as "XX XX ..." strings
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or str(r).strip() == "":
            break
        out.append(" ".join(str(r).upper().split()))
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    DL.SendCommand(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.3)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA1000")
result = True

# ---- Erase all keys, load KPK and the DUKPT key
SETUP = [
    ("Erase All Key (83-00)", "Erase All Key (83-00)", "83 00 00 00"),
    ("Load KPK", "Load Plaintext Key - command 1 (80-00)", "80 00 00 00"),
    (None, "Load Plaintext Key - command 2  (80-00)", "80 00 00 00"),
    (None, "Load Encrypted KPK (80-01)", "80 00 00 00"),
    ("Load DUKPT key", "Enter DUKPT Key (81-00)", "81 00 00 00"),
    # Data encryption: AES, enabled
    ("1-use AES to encrypt (C7-32)", "1-use AES to encrypt (C7-32)", "C7 00 00 00"),
    ("Enable Data Encryption  (C7-36)", "Enable Data Encryption  (C7-36)", "C7 00 00 00"),
    # Burst off, poll on demand, DF7D = 00
    ("Burst: OFF", "04-00-----Burst OFF", "04 00 00 00"),
    ("Poll on Demand", "01-01-----Poll on Demand", "01 00 00 00"),
    ("DF7D = 00", "DF7D = 00", "04 00 00 00"),
]
for title, tid, expect in SETUP:
    if not result:
        break
    if title:
        section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(tid)

# ---- Start test: swipe the Discover card with 02-40, data encryption ON
if result:
    # Expected encrypted card data (Docklight receive sequence "Discover card resp")
    CHECKS = [
        ("Discover card resp",
         "DF EE 23 82 01 2F 02 29 01 80 1F 41 25 00 B3 9B 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A "
         "4A 61 A8 ED 3F 5D 69 92 B3 0C 62 3E 3F 4F A7 79 93 C4 79 E8 27 61 39 90 E7 A6 87 D0 73 43 BA 90 C6 9D 1B 7C 8D 95 71 DC 56 71 64 40 25 D0 DB 63 98 04 B9 65 58 4D 48 74 81 3F DB 0B C0 0C EA 97 DF 9D 11 52 53 77 52 ED 2C 3A 4C 99 CE 9C 45 A5 A5 5D EF CE 74 5C A2 9B E5 8D 67 7B C4 07 5C FD 7C 5A DA E7 A3 3A 4D 7C 5C 40 C2 54 39 69 34 6A 65 09 AF 5C E8 E8 67 42 3B 64 A5 C3 41 BF 62 EC 96 FA 0D 5F 1A A5 DB F5 48 FF E2 E5 56 78 AA 0B A6 F7 2A 4F AD 47 38 39 15 06 52 B2 97 6E 45 5A E4 C6 7E 53 CE 95 6F AC "
         "?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03"),
    ]
    CARD_CMDS = ["Activate Transaction"]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Click OK --> Swipe Discover card (PAN=xxxx....0026)", 0)
            DL.SendCommand(cmd)
            data = " ".join(responses())
            missing = [name for name, pat in CHECKS if not has(pat, data)]
            for name in missing:
                DL.SetWindowText("Red", name + ": FAIL")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "Discover card resp: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
