#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECA02-3 - AES DUKPT key, data encryption 03 (C7-36), tap ViVOtech test card with 02-40: check masked / encrypted tracks and tags (converted from ECA02-3.pts)
# Commands are the TIDs in ECA02-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # Erase all keys, set DUKPT key encryption type = AES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00 22 03", "Erase All Keys"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00 86 6E", "Set DUKPT Key Encryption Type"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01 BC 5E", "Get DUKPT Key Encryption Type"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00 B9 DF"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00 B9 DF"),
            ("Load KPK", "80 00 00 00 B9 DF"),
            ("Load DUKPT key (key index 5)", "81 00 00 00 CF 6B")]:
        if not step(tid, expect, tid):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECA02-3")
result = True

# ---- Pre-condition
result = precondition()
if result:
    result = loadkey_D()

for title, tid, expect in [
        ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00 86 6E"),
        ("Poll on Demand", "Poll On Demand", "01 00 00 00 12 53"),
        ("Burst mode Off", "burst mode off", "04 00 00 00 AE 16")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, title)
    if not result:
        setup_fail(title)

# ---- Start test: tap ViVOtech test card with 02-40
if result:
    CARD_CMDS = ["02-40"]
    # Expected 02-40 response (Docklight receive sequence "02-01 resp")
    RESP = HDR + " 02 00 ?? ?? C3 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 FF EE 13 A1"
    # Expected data in the 02-40 response (Docklight receive sequences)
    CHECKS = [
        ("Tag FFEE12", "FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01"),
        ("Tag 9F35", "9F 35 01 ??"),
        ("Tag 9F39", "9F 39 01 91"),
        ("Track 1 - Enc dukpt", "FF EE 13 C1 40 96 84 4C 05 B8 C8 BE 8C CF 77 09 4B 6D FC 52 B5 57 07 14 0E 9B 81 F2 FA 21 03 CC 03 D1 26 2B FB D4 28 70 F1 2E F0 7E 96 AB 4A 12 0E 8A D8 7D B1 D6 E5 62 4E 81 F6 58 9E 44 72 44 A3 52 45 9A 58 FF EE 14 A1"),
        ("Track 2 - Enc dukpt", "FF EE 14 C1 30 72 0D E5 96 CD 60 2B 69 DB 75 10 D2 6F 1B 5F C0 57 D8 D8 27 8A A3 7C 7E C4 A9 21 21 73 29 33 74 9E A5 D4 41 04 F7 E1 90 7C BB 51 D5 A8 B8 70 DF 9F 35"),
        ("Tag FFEE01", "FF EE 01 04 DF 30 01 00"),
        ("Tag DFEE26", "DF EE 26 01 C3"),
        ("Track 1 - mask", "FF EE 13 A1 39 2A 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1"),
        ("Track 2 - mask", "FF EE 14 A1 25 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 3D 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1"),
    ]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Click OK and then Tap ViVOtech test card", 0)
            DL.SendCommand(cmd)
            data = " ".join(responses())
            if not has(RESP, data):
                missing = ["02-40 resp"]
            else:
                missing = [name for name, pat in CHECKS if not has(pat, data)]
            for name in missing:
                DL.SetWindowText("Red", name + "...FAIL!")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "02-40 resp / FFEE12 / 9F35 / 9F39 / Track 1, 2 (enc, mask) / FFEE01 / DFEE26: PASS")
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
