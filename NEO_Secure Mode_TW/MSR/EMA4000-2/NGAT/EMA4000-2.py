#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA4000-2 - Retail MAC Salt key loaded via RKI; DFEC47 = 01 -> MSR output has Tag DFEC21 + DFEC48,
# DFEC47 = 00 -> Tag DFEC21 only (converted from EMA4000-2.pts)
# Commands are the TIDs in EMA4000-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Commands and timeouts (same as in EMA4000-2.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "81-0A KCV 54h": ("IDG", "81 0A 54", 2000),
    "90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9": ("IDG", "90 12 01 13 AD BF 6E 40 75 52 46 75 13 0D 70 23 8C 64 B9", 2000),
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
DL.SetWindowText("Blue", "TEST CASE: EMA4000-2")
result = True

# Operator confirmation (OK = Yes, Cancel = No)
rkicheck = (DL.ShowMessageBox("", "Do you load Retail MAC Salt key via RKI successfully?", 0) == 1)
if not rkicheck:
    result = False
    DL.SetWindowText("Red", "Please load key via RKI first.....")
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] Retail MAC Salt key not loaded via RKI, test skipped")

# ---- Pre-condition
for title, tid, expect, label in [
        ("Burst mode Off", "Burst mode Off", "04 00 00 00", "04 00"),
        ("Loading Retail MAC Salt", "81-0A KCV 54h", "81 00 00 03", "81-0A rx"),
        ("90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9",
         "90-12 (rki same) key = 13ADBF6E4075524675130D70238C64B9", "90 00 00 00", "90 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)

# ---- Start test: DFEC47 = 01 (Tag DFEC48 expected), then DFEC47 = 00 (Tag DFEC48 not expected)
TAG_DFEC21 = "DF EC 21 10 46 4E 50 3D 31 BC 4E 74 96 26 7C 1D 72 08 42 0C"
TAG_DFEC48 = "DF EC 48 10 46 4E 50 3D 31 BC 4E 74 96 26 7C 1D 72 08 42 0C"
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
        if not has(TAG_DFEC21, data):
            missing.append("Tag DFEC21")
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
            DL.SetWindowText("Green", rsp + " / Tag DFEC21 / Tag DFEC48 " + ("present" if want48 else "not present") + ": PASS")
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
