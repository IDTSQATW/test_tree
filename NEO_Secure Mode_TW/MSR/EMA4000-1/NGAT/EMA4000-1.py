#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA4000-1 - Load Retail MAC Salt via DKI (encryption key); DFEC47 = 01 -> MSR output has Tag DFEC48,
# DFEC47 = 00 -> no Tag DFEC48 (converted from EMA4000-1.pts)
# Commands are the TIDs in EMA4000-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in EMA4000-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "90-12 (dki same) key = 1234567890123456": ("IDG", "90 12 01 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 36", 2000),
    "83-00": ("IDG", "83 00", 2000),
    "80-00 1": ("IDG", "80 00 30 43 36 46 46 44 38 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 37 45 30 35 35 39 33 34 35 37 32 46 43 39 37 38 36 41 37 31 44 44 35 32 41 36 36 42 43 43 35 37 39 31 32 32 31 33 35 39 37 39 33 38 33 35 35 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "80-00 2": ("IDG", "80 00 31 34 33 44 43 37 32 41 30 44 43 38 34 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 30 30 38 30 39 30 42 39 32 41 35 45 38 46 39 43 30 37 44 43 36 35 36 34 36 46 37 42 41 43 34 46 38 39 32 34 36 35 35 37 39 35 37 35 34 39 33 38 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "80-01": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 34 45 35 46 38 37 30 32 42 45 37 36 45 42 35 46 44 34 36 42 31 35 30 44 37 46 33 44 38 46 30 37 32 41 42 35 33 32 31 39 30 31 39 36 31 37 39 36 31 36 45 41 41 37 44 38 41 42 45 30 36 44 46 36 33 33 39 36 36 43 42 41", 2000),
    "81-00": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 45 36 34 43 44 43 41 31 38 42 45 30 38 38 30 43 32 32 35 31 46 36 45 39 36 43 41 31 46 45 31 33 43 43 46 42 31 46 32 32 43 31 41 36 36 37 43 39 36 38 38 42 46 38 34 31 34 43 36 30 30 34 38 37 42 38 44 35 41 32 33 31 31 34 46 37 42 33 33 31 45 42 42 39 38 39 34 34 31 44 31 39", 2000),
    "80-03 Index 54h": ("IDG", "80 03 54 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 31 31 35 39 44 42 31 31 42 36 35 33 31 33 35 42 31 33 39 35 42 39 45 45 38 30 32 45 39 30 41 33 42 42 45 42 43 38 41 38 45 42 33 38 35 41 35 31 32 45 35 33 43 45 34 46 41 42 31 31 38 30 37 33 36 36 30 46 43 42 41 33", 2000),
    "81-0A KCV 54h": ("IDG", "81 0A 54", 2000),
    "DFEC47 = 01": ("IDG", "04 00 DF EC 47 01 01", 2000),
    "DFEC47 = 00": ("IDG", "04 00 DF EC 47 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "02-40": ("IDG", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "03-40": ("IDG", "03 40", 10000),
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


def poll(tid, title):
    # Poll on Demand / Auto Poll
    section(title)
    return step(tid, "01 00 00 00", "Poll Response")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA4000-1")
result = True

# ---- Pre-condition
section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "04 00")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("90-12 (dki same) key = 1234567890123456")
    result = step("90-12 (dki same) key = 1234567890123456", "90 00 00 00", "90 00")
    if not result:
        setup_fail("90-12 (dki same) key = 1234567890123456")

# ---- Loading Retail MAC Salt (DKI): erase keys, KPK, DUKPT key, Retail MAC key index 54h, KCV
if result:
    section("Loading Retail MAC Salt")
    for tid, expect, label in [
            ("83-00", "83 00 00 00", "83-00 rx"),
            ("80-00 1", "80 00 00 00", "80-xx rx"),
            ("80-00 2", "80 00 00 00", "80-xx rx"),
            ("80-01", "80 00 00 00", "80-xx rx"),
            ("81-00", "81 00 00 00", "81-00 rx"),
            ("80-03 Index 54h", "80 00 00 00", "80-xx rx"),
            ("81-0A KCV 54h", "81 00 00 03", "81-0A rx")]:
        result = step(tid, expect, label)
        if not result:
            setup_fail("Loading Retail MAC Salt (" + tid + ")")
            break

# ---- Start test: DFEC47 = 01 (Tag DFEC48 expected), then DFEC47 = 00 (Tag DFEC48 not expected)
TAG_DFEC48 = "DF EC 48 10 6B 7F 27 B9 11 BD 4B 96 89 DC 25 3B 05 92 DE E1"
ROUNDS = [
    # (DFEC47 TID before the round or None, poll TID, poll title, message, command TID, response, DFEC48 expected)
    ("DFEC47 = 01", "Poll On Demand", "Poll on Demand",
     "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02 00", True),
    (None, "Auto Poll", "Auto Poll",
     "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00", True),
    ("DFEC47 = 00", "Poll On Demand", "Poll on Demand",
     "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02 00", False),
    (None, "Auto Poll", "Auto Poll",
     "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00", False),
]
dfec47 = ""
for i, (pre, ptid, ptitle, msg, cmd, rsp, want48) in enumerate(ROUNDS):
    if not result:
        break
    if pre:
        dfec47 = pre
        section(pre)
        result = step(pre, "04 00 00 00", "04 00")
        if not result:
            setup_fail(pre)
            break
    title = dfec47 + ": " + ("02-40 Activate Transaction" if cmd == "02-40" else "03-40 Get Transaction Result")
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    try:
        if not poll(ptid, ptitle):
            result = False
            DL.fails = DL.fails + 1
            fail_log.append("[" + title + "] " + ptitle + " FAIL, remaining tests skipped")
            break
        DL.ShowMessageBox("Card", msg, 0)
        section(title)
        exchange(cmd)
        data = " ".join(responses())
        missing = []
        if not has(HDR + " " + rsp, data):
            missing.append(rsp)
        if want48 and not has(TAG_DFEC48, data):
            missing.append("Tag DFEC48")
        if (not want48) and has(TAG_DFEC48, data):
            missing.append("Tag DFEC48 present (not expected)")
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            result = False
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL, remaining tests skipped")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", rsp + " / Tag DFEC48 " + ("present" if want48 else "not present") + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.2)

# ---- Back to Poll on Demand
if result:
    if not poll("Poll On Demand", "Poll on Demand"):
        result = False
        DL.fails = DL.fails + 1
        fail_log.append("[End] Poll on Demand FAIL")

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
