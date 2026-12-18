#!/usr/bin/env python
# -*- coding: utf-8 -*-
# RECT001 - Display Rectangle (83-0F) in black (converted from RECT001.pts)
# Commands are the TIDs in RECT001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def test_fail(item, what):
    # A test check failed: count it and list it in the summary
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + what + " FAIL")
    DL.SetWindowText("Red", item + ": " + what + " FAIL")


def run_step(tid, expect, label):
    # One Docklight SendSequence + WaitForSequence pair; a failure stops the remaining steps
    try:
        if step(tid, expect, label):
            return True
        test_fail(tid, label + " not received")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    return False


def ask(text, title=""):
    # Docklight vbYesNo / InputBox(Y/N): OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RECT001")
result = True

# Display a black rectangle (83-0F) in custom display mode; the operator confirms it
if ask("Are you testing an AR reader that supports graphic display?", "Test Step"):
    for tid in ["Enable Custom Display Mode", "Clear Display", "Display Rectangle (83-0F) balck"]:
        if result:
            section(tid)
            result = run_step(tid, "?? 00", "generic positive resp")
        time.sleep(0.5)
    if result:
        if not ask("Do you see a black rectangle is displayed?", "Test Step"):
            result = False
            DL.fails = DL.fails + 1
            fail_log.append("[Display Rectangle (83-0F) balck] FAIL (operator)")
            DL.SetWindowText("Red", "black rectangle not seen: FAIL")
        else:
            DL.SetWindowText("Green", "black rectangle displayed: PASS")
else:
    DL.SetWindowText("Red", "User selected 'No'. It is not a Vend3 type reader.")
    result = False
    DL.fails = DL.fails + 1
    fail_log.append("[Test Step] Reader does not support graphic display (operator answered No) FAIL")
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
