#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC103 - JIRA#CS-3164 new cmd 90-12 (HMAC) (converted from EC103.pts)
# Commands are the TIDs in EC103.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 4
rounds = [0]


# Commands and timeouts (same as in EC103.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-09": ("IDG", "04 09", 5000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "90-12": ("IDG", "90 12 01 54 4F 4B 45 4E 5F 53 59 4D 43 4F 54 45 43 48 31", 2000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "03-40": ("IDG", "03 40", 8000),
    "TTQ = 20 00 40 00": ("IDG", "04 03 FF E4 01 06 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F2 08 30 30 30 30 30 30 30 30 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 20 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00", 2000),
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


def setup(title, tid, expect):
    # One setup command; on failure the rest of the test is skipped (like Docklight)
    global result
    if not result:
        return
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)


def card(title, prompt, tid, checks, last=False):
    # One card tap: message box, send the TID, check all expected patterns
    global result
    if not result:
        return
    rounds[0] += 1
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (rounds[0], TOTAL_ROUNDS, title))
    try:
        DL.ShowMessageBox("Card", prompt, 0)
        exchange(tid)
        data = " ".join(responses())
        missing = [name for name, pat in checks if not has(pat, data)]
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL" + ("" if last else ", remaining tests skipped"))
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
# JIRA#CS-3164: new cmd 90-12 (HMAC, 90-12 sets the Retail MAC key / salt, 16 bytes)
# (EC103.pts does not use readerType, so no NEO2 question here)
DL.SetWindowText("Blue", "TEST CASE: EC103")
result = True

CHK_9F39_91 = ("Tag 9F39 = 91", "9F 39 01 91")
CHK_9F39_07 = ("Tag 9F39 = 07", "9F 39 01 07")
CHK_DFEC21 = ("Tag DFEC21", "DF EC 21 10")

setup("04-09", "04-09", "04 00 00 00")
setup("Burst mode Off", "burst mode off", "04 00 00 00")
setup("Loading Salt (90-12)", "90-12", "90 00 00 00")

# ---- Poll on Demand + 02-40, then Auto Poll + 03-40 (9F39 = 91)
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
card("02-40 Activate Transaction (9F39 = 91)", "Click OK --> Tap VISA qVSDC card", "02-40",
     [("02 23", HDR + " 02 23"), CHK_9F39_91, CHK_DFEC21])
setup("Auto Poll", "Auto Poll", "01 00 00 00")
card("03-40 Get Transaction Result (9F39 = 91)", "Tap VISA qVSDC card --> Click OK", "03-40",
     [("03 23", HDR + " 03 23"), CHK_9F39_91, CHK_DFEC21])

setup("TTQ = 20 00 40 00", "TTQ = 20 00 40 00", "04 00 00 00")

# ---- Same again with TTQ = 20 00 40 00 (9F39 = 07)
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
card("02-40 Activate Transaction (9F39 = 07)", "Click OK --> Tap VISA qVSDC card", "02-40",
     [("02 23", HDR + " 02 23"), CHK_9F39_07, CHK_DFEC21])
setup("Auto Poll", "Auto Poll", "01 00 00 00")
card("03-40 Get Transaction Result (9F39 = 07)", "Tap VISA qVSDC card --> Click OK", "03-40",
     [("03 23", HDR + " 03 23"), CHK_9F39_07, CHK_DFEC21])

# ---- Reset to default
setup("04-09", "04-09", "04 00 00 00")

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
