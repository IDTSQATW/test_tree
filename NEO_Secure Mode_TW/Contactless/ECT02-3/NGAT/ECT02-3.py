#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT02-3 - NEO Secure Mode, contactless: TDES DUKPT key, data encryption (C7-36 = 03), ViVOtech test card tap with 02-40, check the masked and encrypted track data (converted from ECT02-3.pts)
# Commands are the TIDs in ECT02-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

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
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def precondition():
    # Erase all keys, set DUKPT key encryption type = TDES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("0-use TDES to encrypt (C7-32)", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00"),
            ("Load KPK", "80 00 00 00"),
            ("Load DUKPT key (key index 5)", "81 00 00 00")]:
        if not step(tid, expect):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECT02-3")
result = True

# ---- Pre-condition: erase keys, set DUKPT key type, load the DUKPT key
result = precondition()
if result:
    result = loadkey_D()

for title, tid, expect in [
        ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00"),
        ("Poll on Demand", "Poll On Demand", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: Tap ViVOtech test card
if result:
    CMD = "02-40"
    # Expected data in the response (Docklight receive sequences)
    MAIN = ("02-01 resp", HDR + " 02 00 ?? ?? C1 FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01 FF EE 13 A1")
    CHECKS = [
        ("Tag FFEE12",           "FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01"),
        ("Tag 9F35",             "9F 35 01 ??"),
        ("Tag 9F39",             "9F 39 01 91"),
        ("Track 1 - Enc dukpt",  "FF EE 13 C1 40 52 6D 3A 9E 24 7A F1 F0 AF 9F E5 BB 4E CF C0 2A ED 56 DE 08 D2 93 57 89 99 44 7F 23 85 0E AB 70 6B 60 14 E9 1B 28 BA 41 4D D5 55 BD 67 4C 2D 9C A0 3B BA CD 45 C6 DD 45 70 40 7B 9F EC 61 51 D2 FF EE 14 A1"),
        ("Track 2 - Enc dukpt",  "FF EE 14 C1 30 C4 FB EB CE C9 85 42 26 33 94 51 B4 E3 C9 F2 3F C0 97 90 BA 22 A7 74 40 63 A2 80 D2 87 7B D0 35 80 FC 59 DF 7C ED 7A 06 AA E5 E5 53 9A CE 3C 9F 9F 35"),
        ("Tag FFEE01",           "FF EE 01 04 DF 30 01 00"),
        ("Tag DFEE26",           "DF EE 26 01 C1"),
        ("Track 1 - mask",       "FF EE 13 A1 39 2A 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1"),
        ("Track 2 - mask",       "FF EE 14 A1 25 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 3D 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1"),
    ]
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] 02-40 Activate Transaction ====================")
    try:
        DL.ShowMessageBox("Card", "Click OK and then Tap ViVOtech test card", 0)
        DL.SendCommand(CMD)
        data = " ".join(responses())
        if not has(MAIN[1], data):
            DL.SetWindowText("Red", "[" + MAIN[0] + "] not received")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + CMD + "] " + MAIN[0] + " not received")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "[" + MAIN[0] + "] received")
            missing = [name for name, pat in CHECKS if not has(pat, data)]
            for name in missing:
                DL.SetWindowText("Red", name + "...FAIL!")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + CMD + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", " / ".join([name for name, pat in CHECKS]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + CMD + "] Script error: " + str(e))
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
