#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM009 - PMC status after auto power off / 04-0A (converted from PM009.pts)
# Objective: to verify PMC status if reboot/ 04-09/ 04-F0
# Commands are the TIDs in PM009.txt (NGAT adds the ViVOtech2 header, length and CRC).
# NOTE (unverified in NGAT): after the auto power off the 18-01 Ping must get NO response.
# If NGAT raises an error because the port is gone, that is counted as "no response".
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM009.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 3000),
    "F0-00 Set PMC Status (3C idle/ 3C sleep)": ("IDG", "F0 00 3C 3C", 5000),
    "F0-01 Get PMC Status": ("IDG", "F0 01", 5000),
    "04-0A Set Configuration Defaults and Keep Encrypt Key Command": ("IDG", "04 0A", 5000),
}

def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


frames = []          # replies of the last command, without display messages
watch = Stopwatch.StartNew()


def add_frame(reply):
    # 61-01 (display message) and 02-63 (contact reader) come before the answer: skip them
    if reply[30:35] not in ("61 01", "02 63"):
        frames.append(reply)


def exchange(tid):
    # Send a TID and keep its reply. True = answered within its TIMEOUT
    del frames[:]
    drain()
    protocol, body, timeout_ms = TID_COMMANDS.get(tid, ("", "", 0))
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
        if ok:
            sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - DL.nSpentTime)
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if not ok:
        return False
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_frame(" ".join(reply.upper().split()))
    while not frames and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms:
        reply = read_frame(100)
        if reply:
            add_frame(reply)
        else:
            time.sleep(0.01)
    return len(frames) > 0


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    exchange(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def step_none(tid, expect, label=None):
    # Send a TID and check that HDR + expect is NOT received (reader is powered off)
    name = label if label else expect
    try:
        exchange(tid)
        got = has(HDR + " " + expect, " ".join(responses()))
    except Exception as e:
        DL.SetWindowText("Black", "No response (" + str(e) + ")")
        got = False
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but the reader should be powered off")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (reader is powered off, as expected)")
    time.sleep(0.5)
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def round_power_off():
    # Auto-power off, power on and then check value again
    DL.SetWindowText("Black", "Waiting over 2 min...")
    time.sleep(120.5)
    # The reader must NOT be in RUN mode any more (OK = Yes -> FAIL, Cancel = No -> continue)
    if DL.ShowMessageBox("", "Reader is RUN mode?", 0) == 1:
        return "Reader is RUN mode? (operator answered Yes)"
    section("18-01 Ping (no response expected)")
    if not step_none("18-01 Ping", "18 00 00 00", "18 00"):
        return "18-01 Ping: response received after auto power off"
    section("F0-01 Get PMC Status")
    if not step("F0-01 Get PMC Status", "F0 00 00 02 3C 3C", "F0 00 - 3c3c"):
        return "F0-01 Get PMC Status: F0 00 - 3c3c"
    return None


def round_0a():
    # cmd 04-0A, check value again (back to the default 05 idle/ 14 sleep)
    section("04-0A Set Configuration Defaults and Keep Encrypt Key Command")
    if not step("04-0A Set Configuration Defaults and Keep Encrypt Key Command", "04 00 00 00", "04 00"):
        return "04-0A Set Configuration Defaults and Keep Encrypt Key Command: 04 00"
    time.sleep(5)
    section("F0-01 Get PMC Status")
    if not step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0 00 - 0514"):
        return "F0-01 Get PMC Status: F0 00 - 0514"
    return None


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM009")
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
exchange("18-01 Ping")
time.sleep(3)

# ---- Pre-condition
section("F0-00 Set PMC Status (3C idle/ 3C sleep)")
result = step("F0-00 Set PMC Status (3C idle/ 3C sleep)", "F0 00 00 00", "F0-00 ok resp")
time.sleep(0.5)
if not result:
    setup_fail("F0-00 Set PMC Status (3C idle/ 3C sleep)")

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 3C 3C", "F0 00 - 3c3c")
    time.sleep(0.5)
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test (Docklight stops at the first failure)
if result:
    ROUNDS = [
        ("Auto-power off, power on and then check value again", round_power_off),
        ("cmd 04-0A, check value again", round_0a),
    ]
    for i, (title, fn) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
        try:
            failed = fn()
            if failed:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] " + failed + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", title + ": PASS")
        except Exception as e:
            failed = "Script error"
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + title + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        if failed:
            result = False
            if i + 1 < len(ROUNDS):
                fail_log.append("Remaining tests skipped")
            break
        time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
