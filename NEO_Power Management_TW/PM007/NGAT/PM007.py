#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM007 - Run/ LLS -> Power OFF -> Run (converted from PM007.pts)
# Commands are the TIDs in PM007.txt (NGAT adds the ViVOtech2 header, length and CRC).
# NOTE (unverified in NGAT): after F0-0F the reader is powered off, so the next 18-01 Ping must get
# NO response. If NGAT raises an error because the port is gone, that is counted as "no response".
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM007.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 2000),
    "F0-00 Set PMC Status (05 idle/ 14 sleep)": ("IDG", "F0 00 05 14", 2000),
    "F0-01 Get PMC Status": ("IDG", "F0 01", 2000),
    "F0-0F Shut Off the Power": ("IDG", "F0 0F", 2000),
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


def ask_lls():
    # Wait for the reader to enter LLS, then the operator confirms (OK = Yes, Cancel = No)
    DL.SetWindowText("Black", "Waiting for 5.5 sec...")
    time.sleep(5.5)
    return DL.ShowMessageBox("", "Reader is LLS mode?", 0) == 1


def power_off():
    # F0-0F Shut Off the Power, then wait 2 sec
    section("F0-0F Shut Off the Power")
    ok = step("F0-0F Shut Off the Power", "F0 00 00 00", "F0 00")
    time.sleep(2)
    return ok


def ping_after_off():
    # 1st ping: no response expected (powered off); 2nd ping after 3 sec: response expected (reader woke up)
    section("18-01 Ping (no response expected)")
    if not step_none("18-01 Ping", "18 00 00 00", "18 00"):
        return "18-01 Ping: response received while powered off"
    time.sleep(3)
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        return "18-01 Ping (2nd): 18 00"
    return None


def ping_with_usb():
    # Plug in USB, ping (response expected), unplug USB
    DL.ShowMessageBox("", "Plug-in USB cable, click OK", 0)
    time.sleep(0.5)
    section("18-01 Ping")
    ok = step("18-01 Ping", "18 00 00 00", "18 00")
    DL.ShowMessageBox("", "Unplug USB cable, click OK", 0)
    time.sleep(1)
    return None if ok else "18-01 Ping (USB plugged in): 18 00"


def run_scenario(lls, usb):
    if lls and not ask_lls():
        return "Reader is LLS mode? (operator answered No)"
    if not power_off():
        return "F0-0F Shut Off the Power: F0 00"
    return ping_with_usb() if usb else ping_after_off()


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM007")
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
exchange("18-01 Ping")
time.sleep(3)

# ---- Pre-condition
section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0 00")
if not result:
    setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test: 4 power-off scenarios (Docklight stops at the first failure)
if result:
    SCENARIOS = [
        ("1. Run > Power OFF > 18-01", False, False),
        ("2. LLS > Power OFF > 18-01", True, False),
        ("3. Run > Power OFF > USB plug-in > 18-01", False, True),
        ("4. LLS > Power OFF > USB plug-in > 18-01", True, True),
    ]
    for i, (title, lls, usb) in enumerate(SCENARIOS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(SCENARIOS), title))
        try:
            failed = run_scenario(lls, usb)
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
            if i + 1 < len(SCENARIOS):
                fail_log.append("Remaining scenarios skipped")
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
