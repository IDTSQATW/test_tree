#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AMTP003701 - Amount prompt (83-04): Display amount at 200,150 - $1.00 - Font 1 - Out Of Range (converted from AMTP003701.pts)
# Commands are the TIDs in AMTP003701.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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
    for tk in pattern.upper().split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def check(expect):
    # Check the responses of the last command against the expected frame
    got = " ".join(responses())
    if expect == "":
        # The .ptp sequence is empty: only check that a response arrived
        return got != ""
    return has(expect, got)


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    # A setup step failed: count it and skip the rest (as Docklight does)
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", "[Setup] " + item + " FAIL, remaining tests skipped")


def test_fail(item, what):
    # A test check failed: count it and list it in the summary
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + what + " FAIL")
    DL.SetWindowText("Red", item + ": " + what + " FAIL")


def ask(text, title=""):
    # Docklight vbYesNo: OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AMTP003701")
result = True

TID = "Display amount at 200,150 - $1.00 - Font 1 - Out Of Range"
RXNAME = "Display amount at 200,150 - $1.00 - Font 1 - Rejected Out Of Range - OK"
EXPECT = "56 69 56 4F 74 65 63 68 32 00 83 05 00 04 00 00 00 07 03 30"
QUESTION = "Is Amount $1.00 displayed at coordinate 200,150 - Font 1?\r\nYES = FAIL, NO = PASS"
TITLE = "Test: AMTP003700"
YES_IS_PASS = False   # Yes = FAIL, No = PASS (as in the .pts)

section("Display amount at 200,150 - $1.00 - Font 1 - Out Of Range")
try:
    # Send the amount display command and check the reader response
    DL.SendCommand(TID)
    if check(EXPECT):
        DL.SetWindowText("Green", "[" + RXNAME + "] received")
    else:
        DL.SetWindowText("Red", "[" + RXNAME + "] not received")
        test_fail(TID, RXNAME + " not received")
        result = False
    time.sleep(0.5)

    # The operator checks the display (Docklight asks this even if the response check failed)
    answer = ask(QUESTION, TITLE)
    if answer == YES_IS_PASS:
        DL.SetWindowText("Green", "Operator check: PASS")
    else:
        result = False
        DL.fails = DL.fails + 1
        fail_log.append("[" + TID + "] FAIL (operator)")
        DL.SetWindowText("Red", "Operator check: FAIL")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + TID + "] Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False
time.sleep(1.5)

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
