#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1004 - UniPay 1.5 issue FU-4: if the card is swiped first and 02-40 is sent afterwards,
#           the reader must not return RX (no track data) directly (converted from EMA1004.pts)
# Commands are the TIDs in EMA1004.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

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
DL.SetWindowText("Blue", "TEST CASE: EMA1004")
result = True

# ---- Poll on demand
section("Poll on Demand")
result = step("Poll on Demand", "01 00 00 00")
if not result:
    setup_fail("Poll on Demand")

# ---- Start test: (1) swipe first, then 02-40 -> 02 08 (timeout, no track data)
#                  (2) 02-40, then swipe      -> 02 00 (card data)
# As in Docklight, round 2 only runs if round 1 passed.
if result:
    ROUNDS = [
        ("02-40", "Swipe card first, then click OK", "02 08"),
        ("02-40", "Click OK, then swipe card", "02 00"),
    ]
    for i, (cmd, prompt, expect) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s (%s) ====================" % (i + 1, len(ROUNDS), cmd, prompt))
        ok = False
        try:
            DL.ShowMessageBox("Card", prompt, 0)
            ok = step(cmd, expect)
            if not ok:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + " / " + prompt + "] " + expect + " response FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", expect + " response: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + " / " + prompt + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)
        if not ok:
            if i + 1 < len(ROUNDS):
                DL.SetWindowText("Red", "Remaining rounds skipped")
                fail_log.append("[" + cmd + "] remaining rounds skipped")
            break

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
