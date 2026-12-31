#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO012_VP5300M - SAM pass-through test for VP5300M (converted from Docklight LO012_VP5300M.pts / .ptp)
# PT START, then SAM 1 and SAM 2 once: Get ATR -> Exchange APDU 1PAY -> Contact Power Off
# (400 ms between steps), then PT STOP (expect 2C 00).
# Note: the .ptp defines SAM 1-8, but the Docklight script only tests SAM 1-2 (kept the same).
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


# Commands and timeouts (same as in LO012_VP5300M.txt), used if SendCommand fails
TID_COMMANDS = {
    "*** Step 2 - PassThrough-----START": ("IDG", "2C 01 01", 2000),
    "*** Step 3 - Get ATR (SAM 1)": ("IDG", "2C 12 21", 2000),
    "*** Step 3 - Get ATR (SAM 2)": ("IDG", "2C 12 22", 2000),
    "*** Step 3 - Get ATR (SAM 3)": ("IDG", "2C 12 23", 2000),
    "*** Step 3 - Get ATR (SAM 4)": ("IDG", "2C 12 24", 2000),
    "*** Step 3 - Get ATR (SAM 5)": ("IDG", "2C 12 25", 2000),
    "*** Step 3 - Get ATR (SAM 6)": ("IDG", "2C 12 26", 2000),
    "*** Step 3 - Get ATR (SAM 7)": ("IDG", "2C 12 27", 2000),
    "*** Step 3 - Get ATR (SAM 8)": ("IDG", "2C 12 28", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 1)": ("IDG", "2C 13 21 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 2)": ("IDG", "2C 13 22 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 3)": ("IDG", "2C 13 23 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 4)": ("IDG", "2C 13 24 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 5)": ("IDG", "2C 13 25 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 6)": ("IDG", "2C 13 26 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 7)": ("IDG", "2C 13 27 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 8)": ("IDG", "2C 13 28 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 2000),
    "*** Step 5 - Contact Power Off (SAM 1)": ("IDG", "2C 18 21", 2000),
    "*** Step 5 - Contact Power Off (SAM 2)": ("IDG", "2C 18 22", 2000),
    "*** Step 5 - Contact Power Off (SAM 3)": ("IDG", "2C 18 23", 2000),
    "*** Step 5 - Contact Power Off (SAM 4)": ("IDG", "2C 18 24", 2000),
    "*** Step 5 - Contact Power Off (SAM 5)": ("IDG", "2C 18 25", 2000),
    "*** Step 5 - Contact Power Off (SAM 6)": ("IDG", "2C 18 26", 2000),
    "*** Step 5 - Contact Power Off (SAM 7)": ("IDG", "2C 18 27", 2000),
    "*** Step 5 - Contact Power Off (SAM 8)": ("IDG", "2C 18 28", 2000),
    "*** Step 6 - PassThrough-----STOP": ("IDG", "2C 01 00", 2000),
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


def check_reply(expect, update=False):
    # True if the last command was answered with the expected bytes ("??" = any byte, "**" = any bytes)
    wild = {"??": "[0-9A-F]{2} ?", "**": "(?:[0-9A-F]{2} ?)*?", "##": "(?:[0-9A-F]{2} ?)?"}
    rx = "".join([wild.get(byte, byte + " ?") for byte in expect.split()])
    return len([1 for reply in frames if re.search(rx, reply + " ")]) > 0


def run(tid, expect=None, update=True):
    # send a TID defined in the .txt; if expect is given, check response 0 contains it
    ret = exchange(tid)
    if expect is None:
        return ret
    return ret and check_reply(expect, update)


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        DL.fails = 1
        DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
SAMS = [1, 2]
RSP_2C_OK = HDR + " 2C 00"
RSP_2C18_OK = HDR + " 2C 00 00 00 1C 9B"

if DL.ShowMessageBox("", "Does reader support to read SAM card & card was inserted?", 0) == 1:
    DL.SetWindowText("Black", "--- PassThrough: START")
    Result = run('*** Step 2 - PassThrough-----START', RSP_2C_OK)
    if not Result:
        fail("PassThrough START")
    time.sleep(0.4)

    for s in SAMS:
        if not Result:
            break
        steps = [
            ('*** Step 3 - Get ATR (SAM ' + str(s) + ')', RSP_2C_OK),
            ('*** Step 4 - Exchange APDU Data -- 1 PAY (SAM ' + str(s) + ')', RSP_2C_OK),
            ('*** Step 5 - Contact Power Off (SAM ' + str(s) + ')', RSP_2C18_OK),
        ]
        for tid, expect in steps:
            DL.SetWindowText("Black", "--- " + tid)
            if not run(tid, expect):
                fail(tid)
                Result = False
                break
            time.sleep(0.4)

    if Result:
        DL.SetWindowText("Black", "--- PassThrough: STOP")
        if not run('*** Step 6 - PassThrough-----STOP', RSP_2C_OK):
            fail("PassThrough STOP")
        time.sleep(0.4)
else:
    fail("Reader does not support SAM card or SAM card is not inserted")

summary()
