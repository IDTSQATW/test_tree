#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AMTP005200 - Amount prompt (83-04): Display center of screen No Action (converted from AMTP005200.pts)
# Commands are the TIDs in AMTP005200.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: AMTP005200")
result = True

# ---------------- Setup: clear the screen ----------------
PRE_TID = "Sig Cap - Clears Screen - Timeout 1 sec"
PRE_RXNAME = "Screen cleared"
PRE_EXPECT = "56 69 56 4F 74 65 63 68 32 00 83 08 00 04 00 00 00 0A 38 97"
setup_ok = True

section(PRE_TID)
try:
    # 83-02 signature capture with a 1 s timeout clears the screen; the reader answers when it times out
    DL.SendCommand(PRE_TID)
    if check(PRE_EXPECT):
        DL.SetWindowText("Green", "[" + PRE_RXNAME + "] received")
    else:
        DL.SetWindowText("Red", "[" + PRE_RXNAME + "] not received")
        setup_fail(PRE_TID + " (" + PRE_RXNAME + " not received)")
        setup_ok = False
        result = False
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + PRE_TID + "] Script error: " + str(e))
    DL.fails = DL.fails + 1
    setup_ok = False
    result = False

TID = "Display center of screen No Action"
RXNAME = "Display center of screen No Action - OK"
EXPECT = "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"
QUESTION = "Is amount displayed in center - Font 4?"
TITLE = "Test: AMTP005200"
YES_IS_PASS = True   # Yes = PASS

if setup_ok:
    section("Display center of screen No Action")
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
