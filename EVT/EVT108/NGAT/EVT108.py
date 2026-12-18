#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT108 - Vend buttons: enable Done/Swipe buttons, read configuration, press Left / Right button (converted from EVT108.pts)
# Commands are the TIDs in EVT108.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def wait_data(pattern, timeout_ms):
    # Collect unsolicited reader data (no command sent) until the pattern shows up or timeout
    data = ""
    t = 0
    while t < timeout_ms:
        r = DL.GetResponse()
        if r is not None and str(r).strip() != "":
            data = (data + " " + " ".join(str(r).upper().split())).strip()
            if has(pattern, data):
                break
        time.sleep(0.1)
        t += 100
    return data


def button(label, prompt, pattern):
    # Ask the operator to press a button and check the button data
    section(prompt)
    DL.ShowMessageBox("Button", "Click OK --> " + prompt, 0)
    data = wait_data(pattern, 10000)
    DL.SetWindowText("Black", "Data: " + data)
    if has(pattern, data):
        DL.SetWindowText("Green", "[" + label + "] received")
        return True
    DL.SetWindowText("Red", "[" + label + "] not received")
    return False


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT108")
result = True

# ---- Pre-condition: enable the Done/Swipe buttons and read the configuration back
for title, tid, expect, label in [
        ("F0-F4_Done/Swipe Buttons 01 01", "F0-F4_Done/Swipe Buttons 01 01", "F0 00 00 00 FB AA", "Positive Response"),
        ("F0-F5 Get Configuration", "F0-F5 Get Configuration", "F0 00 00 03 01 01 10", "F0-F5 resp")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)

# ---- Start test: press the Left button, then the Right button (one press each)
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] Left / Right button ====================")
    opened = False
    try:
        opened = DL.OpenDevice()
        failed = []
        for label, prompt, pattern in [
                ("Left Button", "Press the 'Left' button", "02 02 5B 2F"),
                ("Right Button", "Press the 'Right' button", "02 03 4B 0E")]:
            # Docklight stops at the first missing button
            if not button(label, prompt, pattern):
                failed.append(label)
                break
        if not failed:
            # Operator confirmation: OK = Yes, Cancel = No
            if DL.ShowMessageBox("Button", "Do u see correct quantity of button data (if u press only once)?"
                                 "", 0) != 1:
                failed.append("Operator check (button data quantity)")
        if failed:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[Left / Right button] " + ", ".join(failed) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "Left Button / Right Button: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Left / Right button] Script error: " + str(e))
        DL.fails = DL.fails + 1
    if opened:
        DL.CloseDevice()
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
