#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT102 - LCD test: all pixels on, all pixels off, transaction message ID 14 (TRY AGAIN) (converted from EVT102.pts)
# Commands are the TIDs in EVT102.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# (TID, operator question)
ITEMS = [
    ("LCD ON", "Do you see the LCD pixel all on?"),
    ("LCD OFF", "Do you see the LCD pixel all off?"),
    ("Transaction msg ID 14 (TRY AGAIN)", "Do you see the msg 'TRY AGAIN' on LCD?"),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT102")
result = True
result_item = ""     # Docklight keeps only the last "01 00" check in result

for i, (tid, question) in enumerate(ITEMS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ITEMS), tid))
    try:
        result = step(tid, "01 00 00 00", "01 00")
        result_item = "[" + tid + "] 01 00"
        # Operator check (OK = Yes, Cancel = No)
        if DL.ShowMessageBox("", question, 0) != 1:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + tid + "] operator answered No FAIL")
            DL.fails = DL.fails + 1
    except Exception as e:
        result = False
        result_item = ""
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
        DL.fails = DL.fails + 1

if DL.fails != 0:
    result = False
elif not result and result_item:
    # Docklight final result is the last "01 00" check
    DL.fails = DL.fails + 1
    fail_log.append(result_item + " FAIL")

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
