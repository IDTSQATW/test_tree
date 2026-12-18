#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT104 - Contact card in pass-through mode: card detect, ATR, APDU, ADC voltage, power off (converted from EVT104.pts)
# Commands are the TIDs in EVT104.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# (title, TID, expected after HDR, Docklight receive sequence name, message box before the step)
ITEMS = [
    ("Card Detect (no card)", "Card Detect", "60 00 00 01 00", "no insert card", None),
    ("Card Detect (card, no power)", "Card Detect", "60 00 00 01 06", "has card but no power", "Insert card --> Click OK"),
    ("Card Get ATR", "Card Get ATR", "2C 00", "2C 00", None),
    ("Card APDU", "Card APDU", "2C 00", "2C 00", None),
    ("Retrieve ADC Voltage", "Retrieve ADC Voltage", "01 00 00 02", "Retrieve ADC Voltage rx", None),
    ("Card Detect (card and power)", "Card Detect", "60 00 00 01 07", "has card and has power", None),
    ("Card Power OFF", "Card Power OFF", "2C 00", "2C 00", None),
    ("Retrieve ADC Voltage (card removed)", "Retrieve ADC Voltage", "01 00 00 02 00", "Retrieve ADC Voltage rx-00", "Remove card --> Click OK"),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT104")
result = True

section("Pass-Through ON")
result = step("Pass-Through ON", "2C 00")
if not result:
    setup_fail("Pass-Through ON")

if result:
    for i, (title, tid, expect, rxname, box) in enumerate(ITEMS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ITEMS), title))
        try:
            if box:
                DL.ShowMessageBox("Card", box, 0)
            if not step(tid, expect, rxname):
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] " + rxname + " FAIL")
                DL.fails = DL.fails + 1
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + title + "] Script error: " + str(e))
            DL.fails = DL.fails + 1

# ---- Always leave pass-through mode (result ignored, as in Docklight)
section("Pass-Through OFF")
try:
    step("Pass-Through OFF", "2C 00")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))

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
