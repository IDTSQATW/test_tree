#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM020-1 - Low-battery auto power-off in Poll on demand mode (converted from PM020-1.pts)
# Objective: to verify low-battery status, reader can be powered off automatically
# (run it when the battery is LOW)
# Commands are the TIDs in PM020-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
YESNO = ""
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM020-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 3000),
    "F0-00 Set PMC Status (00 idle/ 00 sleep)": ("IDG", "F0 00 00 00", 3000),
    "F0-01 Get PMC Status": ("IDG", "F0 01", 3000),
    "poll on demand": ("IDG", "01 01 01", 3000),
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


def norm(r):
    # Response as an upper-case "XX XX ..." string
    if r is None:
        return ""
    return " ".join(str(r).upper().split())


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, as in Docklight)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def send(tid):
    # Send a TID and return all responses received within its TIMEOUT
    exchange(tid)
    return " ".join(responses())


def report(name, ok):
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    ok = report(label if label else expect, has(HDR + " " + expect, send(tid)))
    time.sleep(0.5)
    return ok


def step_silent(tid, expect, label):
    # Send a TID; the reader must NOT answer (it is sleeping / powered off)
    if has(HDR + " " + expect, send(tid)):
        DL.SetWindowText("Red", "[" + label + "] received (the reader must not answer)")
        return False
    DL.SetWindowText("Green", "[" + label + "] not received (as expected)")
    return True


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    yes = (DL.ShowMessageBox("Check", text + YESNO, 0) == 1)
    DL.SetWindowText("Black", text + " -> " + ("Yes" if yes else "No"))
    return yes


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def test_fail(title, items):
    DL.fails = DL.fails + 1
    fail_log.append("[" + title + "] " + ", ".join(items) + " FAIL")
    for item in items:
        DL.SetWindowText("Red", item + ": FAIL")
    DL.SetWindowText("Red", "** FAIL **")


def round1():
    t = "Poll on demand"
    section("Poll on demand")
    if not step("poll on demand", "01 00 00 00", "01 00"):
        test_fail(t, ["Poll on demand"])
        return False
    return True


def round2():
    # Low battery: the reader powers off by itself and must not answer 18-01 any more
    t = "Auto power off > 18-01 Ping"
    DL.ShowMessageBox("Notice", "[NOTICE] Wait & Watch... Click OK when reader is power off status", 0)
    section("18-01 Ping (reader is powered off, no response expected)")
    if not step_silent("18-01 Ping", "18 00 00 00", "18 00"):
        test_fail(t, ["18-01 Ping (must not answer)"])
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM020-1")
result = True

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")    # TIMEOUT 3000 = Docklight pause 3000

section("18-01 Ping")
result = step("18-01 Ping", "18 00 00 00", "18 00")
if not result:
    setup_fail("18-01 Ping")

if result:
    section("F0-00 Set PMC Status (00 idle/ 00 sleep)")
    result = step("F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0 00 00 00", "F0 00")
    if not result:
        setup_fail("F0-00 Set PMC Status (00 idle/ 00 sleep)")
    time.sleep(0.5)

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 00 00", "F0 00 - 0000")
    if not result:
        setup_fail("F0-01 Get PMC Status")

if result:
    if not ask("Does the Tri-color LED flash 'Green->Amber->' continuously? (Battery Low status)"):
        DL.SetWindowText("Red", "Run this case when battery is LOW status...")
        setup_fail("Battery Low status (Tri-color LED Green->Amber)")
        result = False

# ---- Start test
ROUNDS = [("Poll on demand", round1),
          ("Auto power off > 18-01 Ping", round2)]
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    try:
        result = fn()
        if result:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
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
