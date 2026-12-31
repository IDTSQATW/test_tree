#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM024 - LEDs' behavior when charging or not (converted from PM024.pts)
# Commands are the TIDs in PM024.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM024.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 2000),
    "F0-00 Set PMC Status (00 idle/ 00 sleep)": ("IDG", "F0 00 00 00", 2000),
    "F0-01 Get PMC Status": ("IDG", "F0 01", 2000),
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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM024")
result = True

# Ping the reader (Docklight does not check the response)
section("18-01 Ping")
exchange("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: power management idle/ sleep time = 0 (disabled)
section("F0-00 Set PMC Status (00 idle/ 00 sleep)")
result = step("F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0 00 00 00", "F0 00")
if not result:
    setup_fail("F0-00 Set PMC Status (00 idle/ 00 sleep)")

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 00 00", "F0-01 resp 0000")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test: operator checks the LEDs with the USB cable unplugged / plugged
ITEMS = ["USB cable: Unplug", "USB cable: Plug"]
for i, item in enumerate(ITEMS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ITEMS), item))
    try:
        if i == 0:
            if ask("Unplug USB cable, check all LEDs @ reader front/ back, only LED 0 is ON & others are OFF?"):
                DL.SetWindowText("Green", "Result >>>>> PASS")
            else:
                result = False
                DL.SetWindowText("Red", "Result >>>>> ** FAIL **")
                fail_log.append("[" + item + "] LED 0 ON / others OFF FAIL")
                DL.fails = DL.fails + 1
        else:
            if ask("Plug USB cable, tri-color LED is OFF & under light is lit Red? (Battery Charging mode)"):
                DL.SetWindowText("Green", "Battery Charging >>>>> PASS")
                if ask("[NOTICE] Wait (Battery Full) & Watch... tri-color LED is OFF & under light is OFF?"):
                    DL.SetWindowText("Green", "Battery Full >>>>> PASS")
                else:
                    result = False
                    DL.SetWindowText("Red", "Battery Full >>>>> ** FAIL **")
                    fail_log.append("[" + item + "] Battery Full LED FAIL")
                    DL.fails = DL.fails + 1
            else:
                result = False
                DL.SetWindowText("Red", "Result >>>>> ** FAIL **")
                fail_log.append("[" + item + "] Battery Charging LED FAIL")
                DL.fails = DL.fails + 1
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + item + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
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
