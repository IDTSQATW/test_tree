#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT107 - Buzzer test: buzzer ON / OFF with operator confirmation (converted from EVT107.pts)
# Commands are the TIDs in EVT107.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: EVT107")
result = True

STEPS = [
    # (TID, operator question)
    ("Buzzer ON", "Buzzer ON?"),
    ("Buzzer OFF", "Buzzer OFF?"),
]
for i, (tid, question) in enumerate(STEPS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(STEPS), tid))
    try:
        failed = []
        ok = step(tid, "01 00")
        # Docklight overwrites the Buzzer ON response result with the Buzzer OFF one,
        # so only the Buzzer OFF response decides the result. Kept the same here.
        if tid == "Buzzer OFF" and not ok:
            failed.append("Response 01 00")
        elif not ok:
            DL.SetWindowText("Black", "(Buzzer ON response is not counted, same as Docklight)")
        # Operator confirmation: OK = Yes, Cancel = No
        if DL.ShowMessageBox("Buzzer", question, 0) != 1:
            failed.append("Operator check")
        if failed:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + tid + "] " + ", ".join(failed) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", tid + ": PASS")
    except Exception as e:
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
