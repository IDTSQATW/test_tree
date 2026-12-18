#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS011 - Verify cmd C7-6D (converted from BTS011.pts)
# Commands are the TIDs in BTS011.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    if not step("Erase All Key", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("Set DUKPT Key Encryption Type - TDES", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT account key: 2 plaintext KPK components, KPK, then the account key
    section("Loading DUKPT key...")
    for tid, expect, item in [
            ("Load Plan Key 1", "80 00 00 00", "Load Plaintext KPK Component (the 1st)"),
            ("Load Plan Key 2", "80 00 00 00", "Load Plaintext KPK Component (the last)"),
            ("Load KPK", "80 00 00 00", "Load KPK"),
            ("Load Account key", "81 00 00 00", "Load Account key")]:
        if not step(tid, expect):
            setup_fail(item)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS011")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition: remove the campus key block
if isNEO2:
    # NEO2: delete the key block; the result is not checked (as in Docklight)
    section("(C7-6D) Del Key Block")
    step("(C7-6D) Del Key Block", "C7 00", "C7 00 (result ignored)")
else:
    section("Reset Default (04-0A)")
    result = step("Reset Default (04-0A)", "04 00 00 00")
    if not result:
        setup_fail("Reset Default (04-0A)")
    DL.ShowMessageBox("", "Click OK when reader bootup ready", 0)

# ---- Start test: no key block -> load key block -> key block info returned
for title, tid, expect in [
        ("(C7-6D) Retrieve Key Block Info", "(C7-6D) Retrieve Key Block Info", "C7 60"),
        ("(C7-6D) Load Campus Card Key Block", "(C7-6D) Load Campus Card Key Block",
         "C7 00 00 2D D0 E8 75 82 0D 30 DF DB 4C 89 94 C6 29 39 19 93 A5 EF 32 97 71 81 5F 94 E0 E0 86 27 74 AE 27 5A 41 6C 6C 65 67 69 6F 6E 20 54 65 73 74 CD 76"),
        ("(C7-6D) Retrieve Key Block Info", "(C7-6D) Retrieve Key Block Info",
         "C7 00 00 2D D0 E8 75 82 0D 30 DF DB 4C 89 94 C6 29 39 19 93 A5 EF 32 97 71 81 5F 94 E0 E0 86 27 74 AE 27 5A 41 6C 6C 65 67 69 6F 6E 20 54 65 73 74 CD 76")]:
    if not result:
        break
    section(title)
    try:
        result = step(tid, expect, expect[:11])
        if not result:
            DL.fails = DL.fails + 1
            fail_log.append("[" + title + "] " + expect[:11] + " FAIL, remaining tests skipped")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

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
