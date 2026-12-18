#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT103 - LED test: RF / ICC / MSR / NFC / key LEDs and all peripherals on/off, operator visual check (converted from EVT103.pts)
# Commands are the TIDs in EVT103.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# (TID, operator question, needs ICC)
ITEMS = [
    ("RF LED 1 ON", "RF LED 1 ON?", False),
    ("RF LED 1 OFF", "RF LED 1 OFF?", False),
    ("RF LED 2 ON", "F LED 2 ON", False),
    ("RF LED 2 OFF", "RF LED 2 OFF?", False),
    ("RF LED 3 ON", "RF LED 3 ON?", False),
    ("RF LED 3 OFF", "RF LED 3 OFF?", False),
    ("RF LED 4 ON", "RF LED 4 ON?", False),
    ("RF LED 4 OFF", "RF LED 4 OFF?", False),
    ("ICC LED RED ON GREEN OFF", "ICC LED RED ON?", True),
    ("ICC LED RED OFF GREEN ON", "ICC LED GREEN ON?", True),
    ("ICC LED Both ON", "ICC LED Both ON = Amber?", True),
    ("ICC LED Both OFF", "ICC LED OFF?", True),
    ("MSR RED ON GREEN OFF", "MSR LED RED ON?", False),
    ("MSR RED OFF GREEN ON", "MSR LED GREEN ON?", False),
    ("MSR Both ON", "MSR LED Both ON = Amber?", False),
    ("MSR Both OFF", "MSR LED OFF?", False),
    ("NFC LED ON", "NFC LED ON?", False),
    ("NFC LED OFF", "NFC LED OFF?", False),
    ("Key LED ON", "Button LED ON?", False),
    ("Key LED OFF", "Button LED OFF?", False),
    ("All peripherals-ON", "All pixels and leds on, short beeps 3 times?", False),
    ("All peripherals-OFF", "All pixels and leds off?", False),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT103")
result = True
result_item = ""     # Docklight keeps only the last "01 00" check in result

# Hardware option (OK = Yes, Cancel = No); without ICC the 4 ICC LED steps are skipped
hasICC = (DL.ShowMessageBox("", "Does reader support ICC?", 0) == 1)
DL.SetWindowText("Black", "ICC = " + ("supported" if hasICC else "not supported"))
run = [it for it in ITEMS if hasICC or not it[2]]

for i, (tid, question, icc) in enumerate(run):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(run), tid))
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
