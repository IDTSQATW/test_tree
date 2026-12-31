#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA4000-3 - Retail MAC key (DKI) present; DFEC47 (C7-D7) = 01 -> MSR output has Tag DFEC48,
# DFEC47 = 00 -> no Tag DFEC48 (converted from EMA4000-3.pts)
# Commands are the TIDs in EMA4000-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Commands and timeouts (same as in EMA4000-3.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Retrieve Key Info (81-0C)": ("IDG", "81 0C", 2000),
    "DFEC47 = 01": ("IDG", "C7 D7 DF EC 47 01 01", 2000),
    "DFEC47 = 00": ("IDG", "C7 D7 DF EC 47 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "02-40": ("IDG", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 01", 10000),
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
    time.sleep(0.5)
    section(title)
    return step(tid, "01 00 00 00", "Poll Response")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA4000-3")
# Operator answer (OK = Yes, Cancel = No): with No the 03-40 (Auto Poll) rounds are skipped
autopoll = (DL.ShowMessageBox("", "Does the reader support Auto poll mdoe?", 0) == 1)
DL.SetWindowText("Black", "Auto Poll supported = " + ("Yes" if autopoll else "No"))
result = True

# ---- Pre-condition
section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "04 00")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("Check if Retail MAC key exist")
    result = step("Retrieve Key Info (81-0C)", "81 00", "81-00 rx")
    if result:
        result = has("54 00 00", " ".join(responses()))
        if result:
            DL.SetWindowText("Green", "[Retail MAC Key] received")
        else:
            DL.SetWindowText("Red", "[Retail MAC Key] not received")
    if not result:
        DL.SetWindowText("Red", "Please load Retail MAC key (via DKI) first.....")
        DL.SetWindowText("Red", "key = 3132333435363738393031323334353620")
        setup_fail("Check if Retail MAC key exist")

# ---- Start test: DFEC47 = 01 (Tag DFEC48 expected), then DFEC47 = 00 (Tag DFEC48 not expected)
TAG_DFEC48 = "DF EC 48 10 6B 7F 27 B9 11 BD 4B 96 89 DC 25 3B 05 92 DE E1"
ROUNDS = []
for pre, want48 in [("DFEC47 = 01", True), ("DFEC47 = 00", False)]:
    # (DFEC47 TID before the round or None, poll TID, poll title, message, command TID, response, DFEC48 expected)
    ROUNDS.append((pre, "Poll On Demand", "Poll on Demand",
                   "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02", want48))
    if autopoll:
        ROUNDS.append((None, "Auto Poll", "Auto Poll",
                       "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00", want48))
dfec47 = ""
for i, (pre, ptid, ptitle, msg, cmd, rsp, want48) in enumerate(ROUNDS):
    if not result:
        break
    if pre:
        dfec47 = pre
        section(pre)
        result = step(pre, "C7 00 00 00", "C7 00")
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
            missing.append(cmd[:2] + " 00")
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
            DL.SetWindowText("Green", cmd[:2] + " 00 / Tag DFEC48 " + ("present" if want48 else "not present") + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.2)

# ---- Back to Poll on Demand (response not checked, as in Docklight)
section("Poll on Demand")
exchange("Poll On Demand")
time.sleep(0.3)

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
