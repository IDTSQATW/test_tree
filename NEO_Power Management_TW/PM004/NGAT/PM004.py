#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM004 - Power management: F0-01 negative test (length / data / CRC error) (converted from PM004.pts)
# Commands are the TIDs in PM004.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def norm(s):
    return " ".join(str(s).upper().split())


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
        out.append(norm(r))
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


def step_no_resp(tid, expect, label=None):
    # Send a TID while the reader should be in sleep mode: PASS if HDR + expect is NOT received
    DL.SendCommand(tid)
    got = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but the reader should be in sleep mode")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (reader is in sleep mode)")
    time.sleep(0.5)
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def wait(sec):
    DL.SetWindowText("Black", "Waiting for " + str(sec) + " sec...")
    time.sleep(sec)


def fail(item, detail="FAIL"):
    # A test step failed: count it and skip the remaining steps (as Docklight does)
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + detail + ", remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(question):
    # Docklight Yes/No box: OK = Yes, Cancel = No
    yes = (DL.ShowMessageBox("", question, 0) == 1)
    DL.SetWindowText("Black", question + " -> " + ("Yes" if yes else "No"))
    return yes


def check_operator(question, expect_yes, item):
    # Operator confirmation (LED / RUN mode check); FAIL if the answer is not the expected one
    yes = ask(question)
    if yes == expect_yes:
        DL.SetWindowText("Green", "[" + item + "] PASS")
        return True
    fail(item, "operator answered " + ("Yes" if yes else "No") + " (expected " + ("Yes" if expect_yes else "No") + ")")
    return False


def wait_card_data(expect, timeout_ms, label):
    # The card data arrives after the operator swipes/taps, i.e. after the command itself timed out.
    # Check the command's own responses first, then poll DL.GetResponse() until timeout.
    # NOTE: the DL.GetResponse() path is not verified on hardware yet.
    data = " ".join(responses())
    end = time.time() + timeout_ms / 1000.0
    while not has(HDR + " " + expect, data) and time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r is not None and str(r).strip() != "":
            data = data + " " + norm(r)
        else:
            time.sleep(0.1)
    ok = has(HDR + " " + expect, data)
    if data.strip():
        DL.SetWindowText("Black", data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def summary(result):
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM004")
DL.SetWindowText("Black", "Objective: cmd F0-01 negative test")
result = True

DL.SendCommand("18-01 Ping")
time.sleep(3)

# (TID, expected response, label). The length error and CRC error frames are sent raw (PROTOCOL:RAWIDG).
STEPS = [
    ("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp"),
    ("F0-01 Get PMC Status (length error)", "F0 04 00 00", "F0 04"),
    ("F0-01 Get PMC Status (data error)", "F0 05 00 00", "F0 05"),
    ("F0-01 Get PMC Status (crc error)", "F0 04 00 00", "F0 04"),
    ("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp"),
]
for i, (tid, expect, label) in enumerate(STEPS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(STEPS), tid))
    try:
        result = step(tid, expect, label)
        if not result:
            fail(tid, label + " FAIL")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# ---------------- Result ----------------
summary(result)
