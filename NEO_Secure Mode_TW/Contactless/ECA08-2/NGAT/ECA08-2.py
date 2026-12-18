#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECA08-2 - NEO Secure Mode, contactless: AES DUKPT key, data encryption (C7-36 = 02), ViVOtech test card auto poll, tap, then 03-00, check the plaintext track data (converted from ECA08-2.pts)
# Commands are the TIDs in ECA08-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    if not step("Erase All Keys", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01"):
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
DL.SetWindowText("Blue", "TEST CASE: ECA08-2")
result = True

# ---- 04-F0 (Docklight does not use this result: the pre-condition below runs anyway)
section("04-F0")
if not step("04-F0", "04 00 00 00"):
    DL.SetWindowText("Black", "04-F0 result not used (same as Docklight), test continues")
time.sleep(7)

# ---- Pre-condition: erase keys, set DUKPT key type, load the DUKPT key
result = precondition()
if result:
    result = loadkey_D()

for title, tid, expect in [
        ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00"),
        ("Auto Poll", "Auto Poll", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: Tap ViVOtech test card
if result:
    CMD = "03-00"
    # Expected data in the response (Docklight receive sequences)
    MAIN = ("03-00 resp", HDR + " 03 00 ?? ?? 43 FF EE 13 39")
    CHECKS = [
        ("Tag 9F35",    "9F 35 01 ??"),
        ("Tag 9F39",    "9F 39 01 91"),
        ("Track 1",     "FF EE 13 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 FF EE 14 25"),
        ("Track 2",     "FF EE 14 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 9F 35"),
        ("Tag FFEE01",  "FF EE 01 04 DF 30 01 00"),
        ("Tag DFEE26",  "DF EE 26 01 43"),
    ]
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] 03-00 Get Transaction Result ====================")
    try:
        DL.ShowMessageBox("Card", "Click OK and then Tap ViVOtech test card", 0)
        time.sleep(5)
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
