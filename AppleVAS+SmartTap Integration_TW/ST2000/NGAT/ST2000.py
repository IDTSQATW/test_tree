#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST2000 - SmartTap under auto output mode: group 0 has AppleVAS & SmartTap tags both, tap SmartTap VAS phone (converted from ST2000.pts)
# Objective: #GRN-376: [VP3300 USB][v1.10.002][CL] Under auto output mode/ group 0 had AppleVAS & SmartTap tags both,
# reader can not read SmartTap VAS card.
# Commands are the TIDs in ST2000.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary

# The auto output data of the phone tap is read with DL.GetResponse() (receive only, no command sent).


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


# Expected auto output data (Docklight receive sequence "case 0.1")
CASE01 = HDR + " 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST2000")
result = True

# ---- Pre-condition
for title, tid, expect in [
        ("04-09", "04-09", "04 00 00 00"),
        ("C7-65 set private key", "C7-65 set private key", "C7 00 00 00"),
        ("Case 0.1 - Get VAS Only", "Case 0.1 - Get VAS Only", "04 00 00 00"),
        ("Set group 0 w/ tags FFEE08 (Secure Get VAS Only Mode) & FFEE06 (VAS Only)",
         "Set group 0 w/ tags FFEE08 (Secure Get VAS Only Mode) & FFEE06 (VAS Only)", "04 00 00 00"),
        ("01-01 - Auto Poll", "01-01 - Auto Poll", "01 00 00 00"),
        ("01-0C - Data output = Normal mode", "01-0C - Data output = Normal mode", "01 00 00 00"),
        ("01-0D - Auto output = for good & bad reads", "01-0D - Auto output = for good & bad reads", "01 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)
    if tid == "04-09":
        time.sleep(1)

# ---- Start test: tap the Android phone, the reader must auto output the SmartTap VAS data
if result:
    title = "Tap android phone (Merchant APP: case 0.1)"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % title)
    try:
        DL.ShowMessageBox("Card", "Tap android phone (Merchant APP: case 0.1) --> Click OK", 0)
        r = DL.GetResponse()
        data = " ".join(str(r).upper().split()) if r is not None else ""
        DL.SetWindowText("Black", "Auto output data: " + data)
        if has(CASE01, data):
            DL.SetWindowText("Green", "[case 0.1] received")
        else:
            DL.SetWindowText("Red", "[case 0.1] not received")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] case 0.1 FAIL")
            DL.fails = DL.fails + 1
            result = False
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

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
