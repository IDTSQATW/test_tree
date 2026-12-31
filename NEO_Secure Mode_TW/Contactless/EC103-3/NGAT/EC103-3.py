#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC103-3 - Retail MAC key (DKI) present, check DFEC48 with DFEC47 = 01 / 00 set via C7-D7 (converted from EC103-3.pts)
# Commands are the TIDs in EC103-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Commands and timeouts (same as in EC103-3.txt), used if SendCommand fails
TID_COMMANDS = {
    "Burst mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Retrieve Key Info (81-0C)": ("IDG", "81 0C", 2000),
    "DFEC47 = 01": ("IDG", "C7 D7 DF EC 47 01 01", 2000),
    "DFEC47 = 00": ("IDG", "C7 D7 DF EC 47 01 00", 2000),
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


def transaction(tid, resp, prompt, expect_dfec48, missing):
    # Send 02-40 / 03-40 after the operator prompt, check the response code and DFEC48
    DL.ShowMessageBox("Card", prompt, 0)
    DL.SetWindowText("Black", "--- " + tid)
    exchange(tid)
    data = " ".join(responses())
    if has(HDR + " " + resp, data):
        DL.SetWindowText("Green", "[" + resp + "] received")
    else:
        DL.SetWindowText("Red", "[" + resp + "] not received")
        missing.append(tid + " resp (" + resp + ")")
        return False
    time.sleep(1)
    # DFEC47 = 01: DFEC48 must be present; DFEC47 = 00: DFEC48 must NOT be present
    found = has(DFEC48, data)
    if found == expect_dfec48:
        DL.SetWindowText("Green", "[" + tid + "] Tag DFEC48 " + ("present" if found else "not present") + ": PASS")
        return True
    DL.SetWindowText("Red", "[" + tid + "] Tag DFEC48 " + ("present" if found else "not present") + ": FAIL")
    missing.append(tid + " Tag DFEC48 " + ("missing" if expect_dfec48 else "should not be present"))
    return False


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC103-3")
# OK = Yes, Cancel = No
autopoll = (DL.ShowMessageBox("", "Does the reader support Auto poll mode?", 0) == 1)
DL.SetWindowText("Black", "Auto poll supported = " + ("Yes" if autopoll else "No"))
result = True

# ---- Pre-condition
section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "Burst mode Off")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("Check if Retail MAC key exist")
    exchange("Retrieve Key Info (81-0C)")
    data = " ".join(responses())
    result = has(HDR + " 81 00", data)
    DL.SetWindowText("Green" if result else "Red", "[81 00] " + ("received" if result else "not received"))
    if result:
        result = has("54 00 00", data)
        DL.SetWindowText("Green" if result else "Red", "[Retail MAC Key (54 00 00)] " + ("received" if result else "not received"))
    if not result:
        DL.SetWindowText("Red", "Please load Retail MAC key (via DKI) first..... key = 3132333435363738393031323334353620")
        setup_fail("Check if Retail MAC key exist")
    time.sleep(0.5)

# ---- Start test: DFEC47 = 01 (DFEC48 expected), then DFEC47 = 00 (no DFEC48)
ROUNDS = [("DFEC47 = 01", True), ("DFEC47 = 00", False)]
for i, (cfg, expect_dfec48) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), cfg))
    missing = []
    try:
        ok = step(cfg, "C7 00 00 00 86 6E", cfg)
        if not ok:
            missing.append(cfg)
        if ok:
            ok = step("Poll On Demand", "01 00 00 00 12 53", "Poll on Demand")
            if not ok:
                missing.append("Poll on Demand")
        if ok:
            ok = transaction("02-40", "02 23", "Click OK --> Tap VISA qVSDC card", expect_dfec48, missing)
        if ok and autopoll:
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
            DL.SetWindowText("Green", ("02-40 / 03-40" if autopoll else "02-40") + " resp, Tag DFEC48 " + ("present" if expect_dfec48 else "not present") + ": PASS")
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
