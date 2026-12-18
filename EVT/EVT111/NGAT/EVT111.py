#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT111 - Stress test (manual procedure, converted from EVT111.pts)
# EVT111.pts sends no command and always reports PASSED; the procedure below is only in its
# comments. The stress test commands are in EVT111.txt so the operator can send them by hand.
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
DL.SetWindowText("Blue", "TEST CASE: EVT111")
result = True

section("Manual stress test procedure")
for line in [
        "0. Reader is under activated mode.",
        "1. Send TID \"Stress Test - Set Test Count-M\"",
        "2. Send TID \"Stress Test - ON\" --> non-stop test",
        "3. Send TID \"Stress Test - OFF\" --> stop manually, MUST be > 12h",
        "4. Send TID \"Stress Test - Get Verified Count\" --> check if any fail count is not 0",
        "   Data[0-2]: test cycles",
        "   Data[3-5]: NFC Fail Count",
        "   Data[6-8]: Flash Fail Count",
        "   Data[9-11]: Backlight Fail Count",
        "   Data[12-14]: Beeper Fail Count",
        "   Data[15-17]: LED Fail Count",
        "   Data[18-20]: LCD Fail Count",
        "   Data[21-23]: Test Timing Setting",
        "5. Send TID \"Stress Test - Remove File\" --> clear record and setting"]:
    DL.SetWindowText("Black", line)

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
