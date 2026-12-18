#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC105 - SMFG discretionary data whitelist (91-19), then 02-40 (CL only) must return DFED51 (converted from EC105.pts)
# Commands are the TIDs in EC105.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected DFED51 (Docklight receive sequence "DFED51")
DFED51 = "DF ED 51 10 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31"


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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC105")
# OK = Yes (NEO4), Cancel = No (NEO3)
isNEO4 = (DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1)
DL.SetWindowText("Black", "Project = " + ("NEO4" if isNEO4 else "NEO3"))
result = True

# ---- Pre-condition
section("Start PCI Secure CMD")
DL.SendCommand("12-00")    # Docklight does not check this response
time.sleep(0.5)
wl = "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (" + ("NEO4" if isNEO4 else "NEO3") + ")"
result = step(wl, "91 00 00 00", "91-19 SMFG Load Discretionary Data Whitelist")
if result:
    DL.SendCommand("77-05")    # Docklight does not check this response
else:
    setup_fail("91-19 SMFG Load Discretionary Data Whitelist")
time.sleep(10)

# ---- Start test: tap VISA qVSDC card with 02-40 (enable CL only)
ROUNDS = ["02-40 (enable CL only)"]
for i, cmd in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), cmd))
    try:
        DL.ShowMessageBox("Card", "Click OK --> Tap VISA qVSDC card", 0)
        DL.SendCommand(cmd)
        data = " ".join(responses())
        missing = []
        if not has(HDR + " 02 23", data):
            missing.append("02-40 resp (02 23)")
        elif not has(DFED51, data):
            missing.append("Tag DFED51")
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", "02-40 resp / DFED51: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + cmd + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")
DL.SetWindowText("Black", "")
DL.SetWindowText("Blue", "Pls master reset the reader once after finishing this test.")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
