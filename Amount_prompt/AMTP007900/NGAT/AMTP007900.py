#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AMTP007900 - Amount prompt (83-04): Display Out of range X and Y coord; Display In range X and Y coord (converted from AMTP007900.pts)
# Commands are the TIDs in AMTP007900.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    # A setup step failed: count it and skip the remaining tests (as Docklight does)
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


def send_check(tid, rxname, expect):
    # Send a TID and check that the expected response is in the reply
    DL.SendCommand(tid)
    if expect == "":
        # The .ptp has an empty receive sequence for this step: nothing to compare
        DL.SetWindowText("Black", "[" + rxname + "] not checked (empty in the .ptp)")
        return True
    if has(expect, " ".join(responses())):
        DL.SetWindowText("Green", "[" + rxname + "] received")
        return True
    DL.SetWindowText("Red", "[" + rxname + "] not received")
    return False


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AMTP007900")
result = True

# Setup: clear the screen (83-02)
SETUP_TID = "Sig Cap - Clears Screen - Timeout 1 sec"
SETUP_RX = "Screen cleared"
SETUP_EXPECT = "56 69 56 4F 74 65 63 68 32 00 83 08 00 04 00 00 00 0A 38 97"

# Display steps: (TID, response name, expected response, comment, question, box title, Yes = PASS)
# A step runs only if the previous one passed (as in the .pts).
STEPS = [
    ("Display Out of range X and Y coord",
     "Display Out of range X and Y coord rejected - OK",
     "56 69 56 4F 74 65 63 68 32 00 83 05 00 04 00 00 00 07 03 30",
     "Display Out of range X and Y coord",
     "Is Out of range X and Y coord amount displayed - Font 1?",
     "Test: AMTP007900", False),   # Yes = FAIL, No = PASS (as in the .pts)
    ("Display In range X and Y coord",
     "In range coord amount displayed - OK",
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
     "Display In range X and Y coord",
     "Is amount C 123.99 displayed at (50,50)- Font 1?",
     "Test: AMTP007900", True),   # Yes = PASS
]

section(SETUP_TID)
setup_ok = False
try:
    setup_ok = send_check(SETUP_TID, SETUP_RX, SETUP_EXPECT)
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + SETUP_TID + "] Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False
if not setup_ok:
    if result:
        setup_fail(SETUP_TID)
    result = False
else:
    for i in range(len(STEPS)):
        tid, rxname, expect, comment, question, title, yes_is_pass = STEPS[i]
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [" + str(i + 1) + "/" + str(len(STEPS)) + "] " + comment + " ====================")
        step_ok = True
        try:
            # Send the amount display command and check the reader response
            if not send_check(tid, rxname, expect):
                test_fail(tid, rxname + " not received")
                step_ok = False
            time.sleep(0.5)

            # The operator checks the display (Docklight asks this even if the response check failed)
            answer = ask(question, title)
            if answer == yes_is_pass:
                DL.SetWindowText("Green", "Operator check: PASS")
            else:
                step_ok = False
                DL.fails = DL.fails + 1
                fail_log.append("[" + tid + "] FAIL (operator)")
                DL.SetWindowText("Red", "Operator check: FAIL")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + tid + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            step_ok = False
        time.sleep(1.5)
        if not step_ok:
            result = False
            if i + 1 < len(STEPS):
                DL.SetWindowText("Red", "Remaining steps skipped")
            break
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
