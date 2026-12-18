#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AMTP004100 - Amount prompt (83-04): Overlap detection, fonts 1-4 at 4 positions (converted from AMTP004100.pts)
# Commands are the TIDs in AMTP004100.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: AMTP004100")
result = True

# Docklight loops X in (0, 119), Y in (0, 79), font 4, 3, 2, 1 (239 and 159 are commented out).
# Font 4 expects "No Overlap - OK", the other fonts expect "Overlap Detected - OK".
STEPS = [
    ("Font4 0,0", "No Overlap - OK"),
    ("Font3 0,0", "Overlap Detected - OK"),
    ("Font2 0,0", "Overlap Detected - OK"),
    ("Font1 0,0", "Overlap Detected - OK"),
    ("Font4 0,79", "No Overlap - OK"),
    ("Font3 0,79", "Overlap Detected - OK"),
    ("Font2 0,79", "Overlap Detected - OK"),
    ("Font1 0,79", "Overlap Detected - OK"),
    ("Font4 119,0", "No Overlap - OK"),
    ("Font3 119,0", "Overlap Detected - OK"),
    ("Font2 119,0", "Overlap Detected - OK"),
    ("Font1 119,0", "Overlap Detected - OK"),
    ("Font4 119,79", "No Overlap - OK"),
    ("Font3 119,79", "Overlap Detected - OK"),
    ("Font2 119,79", "Overlap Detected - OK"),
    ("Font1 119,79", "Overlap Detected - OK")
]
RX = {
    "No Overlap - OK": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Overlap Detected - OK": "56 69 56 4F 74 65 63 68 32 00 83 05 00 04 00 03 00 07 5A 60"
}

n = len(STEPS)
for i in range(n):
    tid, rxname = STEPS[i]
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [" + str(i + 1) + "/" + str(n) + "] " + tid + " ====================")
    try:
        DL.SendCommand(tid)
        if check(RX[rxname]):
            DL.SetWindowText("Green", "[" + rxname + "] received")
        else:
            DL.SetWindowText("Red", "[" + rxname + "] not received")
            test_fail(tid, rxname + " not received")
            result = False
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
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
