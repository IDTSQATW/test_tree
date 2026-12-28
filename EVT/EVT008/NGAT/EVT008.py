#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT008 - Done/Swipe buttons: enable both buttons, get configuration, press Left and Right button (converted from EVT008.pts)
# Commands are the TIDs in EVT008.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def step(tid, pattern, label):
    # Send a TID and check the response contains the Docklight receive sequence
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def wait_data(pattern, label, timeout_ms):
    # Wait for unsolicited data (no command sent), like Docklight WaitForSequence.
    # The connection must already be open, see open_connection().
    data = ""
    t0 = time.time()
    while (time.time() - t0) * 1000.0 < timeout_ms:
        r = DL.GetResponse()
        if r is not None and str(r).strip() != "":
            data = (data + " " + " ".join(str(r).upper().split())).strip()
            if has(pattern, data):
                break
        time.sleep(0.1)
    if data:
        DL.SetWindowText("Black", "RX: " + data)
    ok = has(pattern, data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def open_connection():
    # Open once and keep it open for both buttons, also while a message box is shown (Docklight
    # does the same). With the connection closed in between, button data can be lost.
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Red", "OpenDevice error: " + str(e))


def close_connection():
    try:
        DL.CloseDevice()
    except Exception:
        pass


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# Docklight receive sequences
RX_POSITIVE = HDR + " F0 00 00 00 FB AA"          # Positive Response
RX_F0F5 = HDR + " F0 00 00 03 01 01 10"           # F0-F5 resp
RX_LEFT = "02 02 5B 2F"                           # Left Button
RX_RIGHT = "02 03 4B 0E"                          # Right Button

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT008")
result = True

try:
    # ---- Enable Done/Swipe buttons and read the configuration back
    section("F0-F4_Done/Swipe Buttons 01 01")
    result = step("F0-F4_Done/Swipe Buttons 01 01", RX_POSITIVE, "Positive Response")
    if not result:
        setup_fail("F0-F4_Done/Swipe Buttons 01 01")

    if result:
        section("F0-F5 Get Configuration")
        result = step("F0-F5 Get Configuration", RX_F0F5, "F0-F5 resp")
        if not result:
            setup_fail("F0-F5 Get Configuration")

    # ---- Press the buttons; the reader sends the button data unsolicited
    if result:
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [1/2] Left button ====================")
        open_connection()
        DL.ShowMessageBox("Button", "Click OK --> Press the 'Left' button", 0)
        result = wait_data(RX_LEFT, "Left Button", 10000)
        if not result:
            DL.fails = DL.fails + 1
            fail_log.append("[Left button] Left Button data FAIL, remaining tests skipped")
            DL.SetWindowText("Red", "** FAIL **")

    if result:
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [2/2] Right button ====================")
        DL.ShowMessageBox("Button", "Click OK --> Press the 'Right' button", 0)
        result = wait_data(RX_RIGHT, "Right Button", 10000)
        if not result:
            DL.fails = DL.fails + 1
            fail_log.append("[Right button] Right Button data FAIL, remaining tests skipped")
            DL.SetWindowText("Red", "** FAIL **")

    # ---- Operator confirmation (OK = Yes, Cancel = No)
    if result:
        section("Button data check")
        if DL.ShowMessageBox("", "Do u see correct quantity of button data (if u press only once)?", 0) != 1:
            result = False
            DL.fails = DL.fails + 1
            fail_log.append("[Button data check] operator answered No FAIL")
            DL.SetWindowText("Red", "** FAIL **")
        else:
            DL.SetWindowText("Green", "Button data check: PASS")
except Exception as e:
    result = False
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
    DL.fails = DL.fails + 1
close_connection()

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
