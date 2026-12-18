#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM015 - Power management in battery-low status (converted from PM015.pts)
# Objective: to verify low-battery status, PM still can work successfully
# Commands are the TIDs in PM015.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Docklight reads readerType/readerModel/... from Regress.Config2 but does not use them: no prompt needed.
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


PING_OK = HDR + " 18 00 00 00 FA 83"                # 18 00


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM015")
result = True

# Ping (Docklight does not check this response)
DL.SendCommand("18-01 Ping")
time.sleep(3)

section("18-01 Ping")
# Docklight overwrites this result with the LED answer below, so it is only logged here
step("18-01 Ping", PING_OK, "18 00")

result = operator_yes("Does the Tri-color LED flash 'Green->Amber->' continuously? (Battery Low status)")
if not result:
    DL.SetWindowText("Red", "Run this case when battery is LOW status...")
    setup_fail("Battery Low status LED (operator answered No)")

for title, tid, expect, rxname in [
        ("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", HDR + " F0 00 00 00 FB AA", "F0 00"),
        ("F0-01 Get PMC Status", "F0-01 Get PMC Status", HDR + " F0 00 00 02 05 14 18 BB", "F0 00 - 0514")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, rxname)
    if not result:
        setup_fail(title)

# ---- Start test: LLS after 5.5 sec, power off after 25.5 sec, Ping wakes the reader up
RND = "Battery low: LLS -> power off -> wake up"
if result:
    round_header(1, 1, RND)
    try:
        section("18-01 Ping")
        result = step("18-01 Ping", PING_OK, "18 00")
        if not result:
            step_fail(RND, "18-01 Ping")

        if result:
            DL.SetWindowText("Black", "Waiting for 5.5 sec...")
            time.sleep(5.5)
            result = not operator_yes("Reader is RUN mode?")
            if not result:
                step_fail(RND, "Reader is RUN mode? after 5.5 sec (operator answered Yes)")

        if result:
            section("18-01 Ping")
            result = step("18-01 Ping", PING_OK, "18 00")
            if not result:
                step_fail(RND, "18-01 Ping (wake up from LLS)")

        if result:
            DL.SetWindowText("Black", "Waiting for 25.5 sec...")
            time.sleep(25.5)
            result = not operator_yes("Reader is RUN mode?")
            if not result:
                step_fail(RND, "Reader is RUN mode? after 25.5 sec (operator answered Yes)")

        if result:
            section("18-01 Ping")
            result = no_response("18-01 Ping", PING_OK, "18 00")
            if not result:
                step_fail(RND, "18-01 Ping while powered off (response received)")

        if result:
            section("18-01 Ping")
            result = step("18-01 Ping", PING_OK, "18 00")
            if not result:
                step_fail(RND, "18-01 Ping (wake up from power off)")
    except Exception as e:
        result = False
        script_error(RND, e)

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
