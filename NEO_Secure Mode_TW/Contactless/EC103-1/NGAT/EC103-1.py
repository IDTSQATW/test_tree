#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC103-1 - Load Retail MAC Salt via DKI (encryption key), check DFEC48 with DFEC47 = 01 / 00 (converted from EC103-1.pts)
# Commands are the TIDs in EC103-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected DFEC48 (Docklight receive sequence "DFEC48")
DFEC48 = "DF EC 48 10 B9 FF 2D 64 91 6E 42 9A 99 0F E2 41 07 AD 18 B3"


# Commands and timeouts (same as in EC103-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "Burst mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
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


def check_dfec48(cmd, expect_present, missing):
    # DFEC47 = 01: DFEC48 must be present; DFEC47 = 00: DFEC48 must NOT be present
    data = " ".join(responses())
    found = has(DFEC48, data)
    if found == expect_present:
        DL.SetWindowText("Green", "[" + cmd + "] Tag DFEC48 " + ("present" if found else "not present") + ": PASS")
        return True
    DL.SetWindowText("Red", "[" + cmd + "] Tag DFEC48 " + ("present" if found else "not present") + ": FAIL")
    missing.append("Tag DFEC48 " + ("missing" if expect_present else "should not be present"))
    return False


def transaction(tid, resp, prompt, expect_dfec48, missing):
    # Send 02-40 / 03-40 after the operator prompt, check the response code and DFEC48
    DL.ShowMessageBox("Card", prompt, 0)
    DL.SetWindowText("Black", "--- " + tid)
    exchange(tid)
    if has(HDR + " " + resp, " ".join(responses())):
        DL.SetWindowText("Green", "[" + resp + "] received")
    else:
        DL.SetWindowText("Red", "[" + resp + "] not received")
        missing.append(tid + " resp (" + resp + ")")
        return False
    time.sleep(1)
    return check_dfec48(tid, expect_dfec48, missing)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC103-1")
result = True

# ---- Pre-condition
section("04-F0 (default configuration)")
exchange("04-F0")    # Docklight does not check this response
time.sleep(8)

section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "Burst mode Off")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("Loading Retail MAC Salt")
    for tid, expect in [
            ("83-00", "83 00 00 00"),
            ("80-00 1", "80 00 00 00 B9 DF"),
            ("80-00 2", "80 00 00 00 B9 DF"),
            ("80-01", "80 00 00 00 B9 DF"),
            ("81-00", "81 00 00 00 CF 6B"),
            ("80-03 Index 54h", "80 00 00 00 B9 DF"),
            ("81-0A KCV 54h", "81 00 00 03")]:
        result = step(tid, expect, tid)
        if not result:
            setup_fail("Loading Retail MAC Salt: " + tid)
            break

# ---- Start test: DFEC47 = 01 (DFEC48 expected), then DFEC47 = 00 (no DFEC48)
ROUNDS = [("DFEC47 = 01", True), ("DFEC47 = 00", False)]
for i, (cfg, expect_dfec48) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), cfg))
    missing = []
    try:
        ok = step(cfg, "04 00 00 00", cfg)
        if not ok:
            missing.append(cfg)
        if ok:
            ok = step("Poll On Demand", "01 00 00 00 12 53", "Poll on Demand")
            if not ok:
                missing.append("Poll on Demand")
        if ok:
            ok = transaction("02-40", "02 23", "Click OK --> Tap VISA qVSDC card", expect_dfec48, missing)
        if ok:
            ok = step("Auto Poll", "01 00 00 00 12 53", "Auto Poll")
            if not ok:
                missing.append("Auto Poll")
        if ok:
            ok = transaction("03-40", "03 23", "Tap VISA qVSDC card --> Click OK", expect_dfec48, missing)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + cfg + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", "02-40 / 03-40 resp, Tag DFEC48 " + ("present" if expect_dfec48 else "not present") + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + cfg + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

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
