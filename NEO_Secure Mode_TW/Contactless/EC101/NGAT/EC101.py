#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC101 - JIRA#CS-3663 DFEF4C/DFEF4D output on status 0x0A, refund transaction (converted from EC101.pts)
# Commands are the TIDs in EC101.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 1
rounds = [0]


# Commands and timeouts (same as in EC101.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-09": ("IDG", "04 09", 5000),
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "Set group 7": ("IDG", "04 03 FF E4 01 07 5F 2A 02 08 40 5F 36 01 02 9A 03 FF FF FF 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 58 12 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1D 08 2C 28 80 00 00 00 00 00 9F 21 03 FF FF FF 9F 33 03 E0 68 C8 9F 35 01 21 9F 39 01 07 9F 40 05 F0 00 F0 A0 01 9F 53 01 52 9F 6D 01 80 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 03 DF 28 03 00 08 C8 DF 29 03 00 28 C8 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 01 00 00 DF 81 25 06 00 00 00 01 00 00 DF 81 2C 01 F0 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 50 00 FF FC 01 3E FF FD 05 FC 50 80 88 00 FF FE 05 FC 50 80 88 00 FF FF 05 80 00 00 00 00", 2000),
    "04-02 set A0 00 00 00 04 10 10 to group 7": ("IDG", "04 02 FF E4 01 07 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 07 02 20 07 02 01 07 02 09 07 FF EA 01 02", 2000),
    "02-40 w/ 9C = 20": ("IDG", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 20", 10000),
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
# JIRA#CS-3663: DFEF4C/DFEF4D are output when status code is 0x0A and transaction type is refund (error code 42900005)
DL.SetWindowText("Blue", "TEST CASE: EC101")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True


def setup_missing(title, seq):
    # EC101.ptp has no Docklight sequence for the NEO2 variant of this step
    global result
    if not result:
        return
    section(title)
    DL.SetWindowText("Red", "Sequence '" + seq + "' is not defined in EC101.ptp (Docklight project)")
    result = False
    setup_fail(title + " (sequence '" + seq + "' not defined)")


setup("04-09", "04-09", "04 00")
setup("Erase All Key (83-00)", "Erase All Key (83-00)", "83 00")
setup("Burst mode Off", "burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00")
setup("Poll On Demand", "Poll On Demand", "01 00 00 00")
if isNEO2:
    setup_missing("Set group 7", "Set group 7 (NEO2)")
    setup_missing("04-02 set A0 00 00 00 04 10 10 to group 7", "04-02 set A0 00 00 00 04 10 10 to group 7 (NEO2)")
else:
    setup("Set group 7", "Set group 7", "04 00")
    setup("04-02 set A0 00 00 00 04 10 10 to group 7", "04-02 set A0 00 00 00 04 10 10 to group 7", "04 00")

card("02-40 w/ 9C = 20", "Click OK --> Tap Card 13#-MC No.1 card", "02-40 w/ 9C = 20",
     [("02 0A", HDR + " 02 0A ?? ?? ?? FF EE 1F 04 42 90 00 05"),
      ("DFEF4C", "DF EF 4C 06 00 26 00 00 00 00"),
      ("DFEF4D", "DF EF 4D 26 3B 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 31 32 30 37 32 30 31 30 30 30 30 30 30 30 30 30 30 30 30 3F")],
     last=True)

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
