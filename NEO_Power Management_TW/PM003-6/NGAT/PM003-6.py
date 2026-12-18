#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-6 - Power management: F0-00, LLS > insert card > PassThrough 2C-12 > 2C-18 (converted from PM003-6.pts)
# Commands are the TIDs in PM003-6.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: PM003-6")
DL.SetWindowText("Black", "Objective: cmd F0-00 test (LLS > insert card > 2C-12 > 2C-18)")
DL.SetWindowText("Black", "NOTE: enter RUN mode/ power on ICC when receive 2C-12 in LLS mode; and stay in RUN mode until receiving 2C-18")
result = True

DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: set PMC status (idle 05h / sleep 14h) and read it back
section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
if not result:
    setup_fail("F0-00 Set PMC Status")
time.sleep(1)

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- [1/2] LLS > insert card > PassThrough 2C-12 / 2C-18
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/2] LLS > insert card > 2C-12 > 2C-18 ====================")
    item = "[1/2] PassThrough"
    try:
        wait(6)
        result = check_operator("Reader is RUN mode?", False, "RUN mode after 6 sec")
        if result:
            # inserting the card lets the reader wake up to RUN mode
            result = check_operator("Insert EMV test card T=0, reader become RUN mode?", True, "RUN mode after card insert")
        if result:
            section("2C-01 PassThrough START")
            result = step("2C-01 PassThrough-----START", "2C 00 00 00", "2C 00")
            if not result:
                fail("2C-01 PassThrough START")
        if result:
            wait(25.5)
            # the reader should always be in RUN mode while in PassThrough mode
            result = check_operator("Reader is RUN mode?", True, "RUN mode in PassThrough after 25.5 sec")
        if result:
            section("2C-12 Get ATR (ICC)")
            result = step("2C-12 Get ATR (ICC)", "2C 00 00 0D 3B 78 18 00 00 00 73 C8 40 13 00 90 00", "2C-12 ok resp")
            if not result:
                fail("2C-12 Get ATR (ICC)")
        if result:
            section("2C-18 Contact Power Off (ICC)")
            result = step("2C-18 Contact Power Off (ICC)", "2C 00 00 00", "2C 00")
            if not result:
                fail("2C-18 Contact Power Off (ICC)")
            DL.ShowMessageBox("", "Remove card, click OK", 0)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + item + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# PassThrough STOP (also sent after a failure, result ignored then)
if result:
    section("2C-01 PassThrough STOP")
    result = step("2C-01 PassThrough-----STOP", "2C 00 00 00", "2C 00")
    if not result:
        fail("2C-01 PassThrough STOP")
else:
    try:
        DL.SendCommand("2C-01 PassThrough-----STOP")
    except Exception:
        pass

# ---- [2/2] Back to LLS: idle -> sleep, ping
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [2/2] Idle -> sleep after PassThrough ====================")
    item = "[2/2] Sleep"
    try:
        wait(6)
        result = check_operator("Reader is RUN mode?", False, "RUN mode after 6 sec")
        if result:
            section("18-01 Ping")
            result = step("18-01 Ping", "18 00 00 00", "18 00")
            if not result:
                fail("18-01 Ping (after 6 sec)")
        if result:
            wait(25.5)
            result = check_operator("Reader is RUN mode?", False, "RUN mode after 25.5 sec")
        if result:
            section("18-01 Ping (reader in sleep mode: no response expected)")
            result = step_no_resp("18-01 Ping", "18 00 00 00", "18 00")
            if not result:
                fail("18-01 Ping in sleep mode", "response received")
        if result:
            section("18-01 Ping")
            result = step("18-01 Ping", "18 00 00 00", "18 00")
            if not result:
                fail("18-01 Ping (wake up)")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + item + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# ---------------- Result ----------------
summary(result)
