#!/usr/bin/env python
# -*- coding: utf-8 -*-
# APCD002 - Advanced pass-through PCD single command exchange (converted from APCD002.pts)
# Commands are the TIDs in APCD002.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: APCD002")
result = True

# Stop any pass-through mode first (Docklight sends this frame without waiting for a reply)
section("EMV:2C - Stop Passthru")
try:
    DL.SendCommand("EMV:2C - Stop Passthru")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
time.sleep(3)

section("EMV:2C - Start PT Mode")
result = run_step("EMV:2C - Start PT Mode", "2C 00 00 00", "PassT Cmds Response")

if result:
    DL.ShowMessageBox("Advanced Activate Transaction", "Place PayPass Type A Card. When ready click on OK", 0)

# PCD single command exchange(s) with the card (expected card responses from Docklight)
CARD_STEPS = [
    ('PCD Single Cmd Xchg 8XXX - WUPA', '2C 00 00 06 00 00 00 10 04 07', 'WUPA Response'),
    ('PCD Single Cmd Xchg 8XXX - Anticollision', '2C 00 00 09 00 00 00 28 08', 'Type A Anticollsion'),
]
for tid, expect, label in CARD_STEPS:
    if not result:
        break
    section(tid)
    result = run_step(tid, expect, label)

if result:
    section("EMV:2C - Stop Passthru")
    result = run_step("EMV:2C - Stop Passthru", "2C 00 00 00", "PassT Cmds Response")

# Always leave pass-through mode at the end (no reply check, like Docklight)
DL.SetWindowText("Black", "")
try:
    DL.SendCommand("EMV:2C - Stop Passthru")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
time.sleep(3)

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
