#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM015-1 - Battery level / SDK connection with and without USB charging (CS-5665) (converted from PM015-1.pts)
# Objective: to verify low-battery status, PM still can work successfully
# Commands are the TIDs in PM015-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
# NOTE: PM015-1.pts has missing "End If" lines (it does not compile in Docklight); the If/Else nesting
#       below follows the indentation of the .pts. Docklight reads readerType/readerModel from
#       Regress.Config2 but does not use them: no prompt needed.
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
rx_buf = [""]   # data collected by the last wait_unsolicited() call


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
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data.upper() + " ") is not None


def step(tid, expect, label):
    # Send a TID and check the response contains the expected frame
    DL.SendCommand(tid)
    ok = has(expect, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def no_response(tid, expect, label):
    # Send a TID and check the expected frame does NOT come back (reader is powered off)
    DL.SendCommand(tid)
    got = has(expect, " ".join(responses()))
    if got:
        DL.SetWindowText("Red", "[" + label + "] received, but the reader should be powered off")
    else:
        DL.SetWindowText("Green", "[" + label + "] not received (reader is powered off)")
    time.sleep(0.5)
    return not got


def wait_unsolicited(pattern, timeout_s, label, data=""):
    # Wait for data the reader sends without a new command (notification / late transaction result).
    # "data" = what was already received (e.g. responses() of the last command).
    # NOTE: uses DL.GetResponse() like QCM005.py; not verified on a real NGAT run for this case.
    t0 = time.time()
    while True:
        if has(pattern, data):
            rx_buf[0] = data
            DL.SetWindowText("Green", "[" + label + "] received")
            return True
        if time.time() - t0 >= timeout_s:
            rx_buf[0] = data
            if data.strip():
                DL.SetWindowText("Blue", data.strip())
            DL.SetWindowText("Red", "[" + label + "] not received")
            return False
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            data += " " + " ".join(str(r).upper().split())
        else:
            time.sleep(0.5)


def operator_yes(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def round_header(i, n, title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def step_fail(rnd, item):
    DL.fails = DL.fails + 1
    fail_log.append("[" + rnd + "] " + item + " FAIL, remaining steps skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def script_error(rnd, e):
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + rnd + "] Script error: " + str(e))
    DL.fails = DL.fails + 1


F0_OK = HDR + " F0 00 00 00 FB AA"                  # "F0 00" receive sequence (as in Docklight)


def get_battery_level(rnd):
    section("F0-02 Get Battery Level")
    ok = step("F0-02 Get Battery Level", F0_OK, "F0 00")
    if not ok:
        step_fail(rnd, "F0-02 Get Battery Level")
    time.sleep(0.5)
    return ok


def case1(rnd, result):
    # Battery low, USB cable unplugged
    if result:
        result = get_battery_level(rnd)
    DL.ShowMessageBox("", "Please unplug USB charging cable", 0)
    DL.ShowMessageBox("", "Check if reader can connect with SDK on iPhone when Tri-color LED flash 'Green->Amber", 0)
    if result:
        if operator_yes("Is the battery level lower than C0 (Battery Low status)"):
            if operator_yes("Does the Tri-color LED flash 'Green->Amber->' continuously? (Battery Low status)"):
                if operator_yes("Check if the reader can connect with SDK successfully?"):
                    result = True
                else:
                    result = False
                    step_fail(rnd, "SDK connection (operator answered No)")
            else:
                result = False
                step_fail(rnd, "Battery Low LED Green->Amber (operator answered No)")
        else:
            result = False
            DL.SetWindowText("Red", "Run this case when battery is LOW status...")
            step_fail(rnd, "Battery level lower than C0 (operator answered No)")
    return result


def case2(rnd, result):
    # USB cable plugged in (charging)
    DL.ShowMessageBox("", "Please plug in USB charging cable", 0)
    if result:
        result = get_battery_level(rnd)
    DL.ShowMessageBox("", "Check if reader can connect with SDK on iPhone via BT when battery LED is solid red", 0)
    if result:
        if operator_yes("Is the battery level over 0xDA"):
            if operator_yes("Does the battery LED is solid red"):
                if operator_yes("Check if the reader can connect with SDK on Apple successfully?"):
                    result = True
                else:
                    result = False
                    step_fail(rnd, "SDK connection on Apple (operator answered No)")
            else:
                # Docklight only logs a comment here and does not fail the test
                DL.SetWindowText("Red", "Run this case when battery LED is solid red...")
        else:
            result = False
            DL.SetWindowText("Red", "Run this case when battery level is over 0xDA...")
            step_fail(rnd, "Battery level over 0xDA (operator answered No)")
    return result


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM015-1")
result = True

# ---- Start test: Docklight runs both cases; the steps inside are skipped once result is FAIL
ROUNDS = [("CS-5665 case 1: battery low, USB unplugged", case1),
          ("CS-5665 case 2: USB charging", case2)]
for i, (title, fn) in enumerate(ROUNDS):
    round_header(i + 1, len(ROUNDS), title)
    try:
        result = fn(title, result)
        if result:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        result = False
        script_error(title, e)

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
