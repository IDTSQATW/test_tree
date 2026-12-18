#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM006 - cmd F0-0F negative test (converted from PM006.pts)
# Commands are the TIDs in PM006.txt (NGAT adds the ViVOtech2 header, length and CRC).
# The "length error" and "crc error" frames are sent byte-for-byte (PROTOCOL:RAWIDG).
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM006")
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
DL.SendCommand("18-01 Ping")
time.sleep(3)

# Each negative frame must be rejected with the expected status (Docklight stops at the first failure)
TESTS = [
    ("F0-0F Shut Off the Power (length error)", "F0 04 00 00", "F0 04"),
    ("F0-0F Shut Off the Power (data error)", "F0 05 00 00", "F0 05"),
    ("F0-0F Shut Off the Power (crc error)", "F0 04 00 00", "F0 04"),
]
for i, (tid, expect, label) in enumerate(TESTS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(TESTS), tid))
    try:
        result = step(tid, expect, label)
        if not result:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + tid + "] " + label + " FAIL, remaining tests skipped")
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
