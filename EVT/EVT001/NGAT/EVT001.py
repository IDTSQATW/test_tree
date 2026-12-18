#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT001 - MSR swipe function check (2C-20) with 5 test cards (converted from EVT001.pts)
# Commands are the TIDs in EVT001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT001")
result = True

# (label, operator message, expected 2C-20 response = Docklight receive sequence, data bytes)
CARDS = [
    ("Bank card", "Press OK, then swipe Discover card.", "2C 00 00 02 80 1F", "80 1F"),
    ("AAMAV card", "Press OK, then swipe AAMAV card.", "2C 00 00 02 81 3F", "81 3F"),
    ("idt_std card", "Press OK, then swipe  idt_std card.", "2C 00 00 02 83 3F", "83 3F"),
    ("jis_1 card", "Press OK, then swipe  jis_1 card.", "2C 00 00 02 86 1F", "86 1F"),
    ("jis_2 card", "Press OK, then swipe  jis_2 card.", "2C 00 00 02 85 17", "85 17"),
]
for i, (label, msg, expect, dbytes) in enumerate(CARDS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARDS), label))
    try:
        DL.ShowMessageBox("Test step", msg, 0)
        DL.SetWindowText("Black", "--- Check MSR Swipe Function (2C-20)")
        DL.SendCommand("2C-20")
        if has(HDR + " " + expect, " ".join(responses())):
            DL.SetWindowText("Green", "[" + label + "] received")
        else:
            DL.SetWindowText("Red", "[" + label + "] not received")
            DL.SetWindowText("Red", "==> Expected data byte is " + dbytes)
            fail_log.append("[" + label + "] 2C-20 data bytes " + dbytes + " FAIL")
            DL.fails = DL.fails + 1
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + label + "] Script error: " + str(e))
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
