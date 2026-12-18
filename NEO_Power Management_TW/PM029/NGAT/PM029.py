#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM029 - cmd F0-02 (Get Battery Level) test (converted from PM029.pts)
# Commands are the TIDs in PM029.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM029")
result = True

# F0-02 without data: 1-byte battery level; with data 00/ 01: 2-byte voltage value
TESTS = [
    ("F0-02 Get Battery Level", "F0 00 00 01 ??", "f0-02 resp ok"),
    ("F0-02 Get Battery Level = w/ data 00 Coin Battery Voltage Value", "F0 00 00 02 ?? ??", "f0-02 resp ok (V value)"),
    ("F0-02 Get Battery Level = w/ data 01 Li Battery Voltage Value", "F0 00 00 02 ?? ??", "f0-02 resp ok (V value)"),
]
for i, (tid, expect, label) in enumerate(TESTS):
    if not result:
        # Docklight stops at the first failure
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(TESTS), tid))
    try:
        result = step(tid, expect, label)
        if result:
            DL.SetWindowText("Black", "Response: " + " ".join(responses()))
        else:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + tid + "] " + label + " FAIL")
            DL.fails = DL.fails + 1
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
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
