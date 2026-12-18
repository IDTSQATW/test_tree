#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM012 - Power management when switching Poll On Demand / Auto Poll (converted from PM012.pts)
# Objective: to verify if PM can work successfully if switch poll on demand & auto poll modes.
# Commands are the TIDs in PM012.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


PING_OK = HDR + " 18 00 00 00 FA 83"                # 18-01 ok resp
POWER_OFF = HDR + " EE F0 00 02 01 ??"             # Power Off Notification (unsolicited)


def poll_on_demand_round(rnd):
    # Poll On Demand: reader goes to LLS after 5 s idle and powers off after 20 s sleep
    section("Poll On Demand")
    if not step("Poll On Demand", HDR + " 01 00 00 00 12 53", "Change Poll Mode Response"):
        step_fail(rnd, "Poll On Demand")
        return False
    time.sleep(0.5)

    DL.SetWindowText("Black", "Waiting 5.5 sec...")
    time.sleep(6)
    if operator_yes("Reader is RUN mode?"):
        step_fail(rnd, "Reader is RUN mode? after 5.5 sec (operator answered Yes)")
        return False

    section("Ping")
    if not step("Ping", PING_OK, "18-01 ok resp"):
        step_fail(rnd, "Ping (wake up from LLS)")
        return False

    DL.SetWindowText("Black", "Waiting 25.5 sec...")
    time.sleep(26)
    if not wait_unsolicited(POWER_OFF, 5, "Power Off Notification"):
        step_fail(rnd, "Power Off Notification")
        return False
    if operator_yes("Reader is RUN mode?"):
        step_fail(rnd, "Reader is RUN mode? after power off (operator answered Yes)")
        return False

    section("Ping")
    if not no_response("Ping", PING_OK, "18-01 ok resp"):
        step_fail(rnd, "Ping while powered off (response received)")
        return False

    section("Ping")
    if not step("Ping", PING_OK, "18-01 ok resp"):
        step_fail(rnd, "Ping (wake up from power off)")
        return False
    return True


def auto_poll_round(rnd):
    # Auto Poll: reader must stay in RUN mode
    section("Auto Poll")
    if not step("Auto Poll", HDR + " 01 00 00 00 12 53", "Change Poll Mode Response"):
        step_fail(rnd, "Auto Poll")
        return False
    time.sleep(0.5)

    DL.SetWindowText("Black", "Waiting 25.5 sec...")
    time.sleep(26)
    if not operator_yes("Reader is RUN mode?"):
        step_fail(rnd, "Reader is RUN mode? under Auto Poll (operator answered No)")
        return False

    section("Ping")
    if not step("Ping", PING_OK, "18-01 ok resp"):
        step_fail(rnd, "Ping")
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM012")
result = True

# Ping (Docklight does not check this response)
DL.SendCommand("Ping")
time.sleep(3)

section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", HDR + " F0 00 00 00 FB AA", "F0-00 ok resp")
if not result:
    setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")
time.sleep(0.5)

# ---- Start test: Poll On Demand -> Auto Poll -> Poll On Demand
ROUNDS = [("Poll On Demand", poll_on_demand_round),
          ("Auto Poll", auto_poll_round),
          ("Poll On Demand (again)", poll_on_demand_round)]
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    round_header(i + 1, len(ROUNDS), title)
    try:
        result = fn(title)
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
