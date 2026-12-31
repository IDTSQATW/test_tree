#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO012 - SAM pass-through stress test (converted from Docklight LO012.pts / LO012.ptp)
# PT START, then 1000 cycles (refer to CS-7092) of SAM 1 and SAM 2:
#   Get ATR (2C-12) -> Exchange APDU 1PAY (2C-13) -> Contact Power Off (2C-18)
#   each response must arrive within 200 ms (TIMEOUT:200 in LO012.txt, refer to NEO3-19954)
# then PT STOP. Stops at the first failure.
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


# Commands and timeouts (same as in LO012.txt), used if SendCommand fails
TID_COMMANDS = {
    "*** Step 2 - PassThrough-----START": ("IDG", "2C 01 01", 2000),
    "*** Step 3 - Get ATR (SAM 1)": ("IDG", "2C 12 21", 200),
    "*** Step 3 - Get ATR (SAM 2)": ("IDG", "2C 12 22", 200),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 1)": ("IDG", "2C 13 21 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 200),
    "*** Step 4 - Exchange APDU Data -- 1 PAY (SAM 2)": ("IDG", "2C 13 22 00 A4 04 00 0E 31 50 41 59 2E 53 59 53 2E 44 44 46 30 31", 200),
    "*** Step 5 - Contact Power Off (SAM 1)": ("IDG", "2C 18 21", 200),
    "*** Step 5 - Contact Power Off (SAM 2)": ("IDG", "2C 18 22", 200),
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
CYCLES = 1000
SAMS = [1, 2]
RSP_2C_OK = HDR + " 2C 00"
RSP_2C18_OK = HDR + " 2C 00 00 00 1C 9B"

passCount = 0
if DL.ShowMessageBox("", "Does reader support to read SAM card & card was inserted?", 0) == 1:
    DL.SetWindowText("Black", "--- PassThrough: START")
    Result = run('*** Step 2 - PassThrough-----START', RSP_2C_OK)
    if not Result:
        fail("PassThrough START")

    if Result:
        for j in range(1, CYCLES + 1):
            DL.SetWindowText("Black", "Test cycle: " + str(j))
            for s in SAMS:
                steps = [
                    ('*** Step 3 - Get ATR (SAM ' + str(s) + ')', RSP_2C_OK),
                    ('*** Step 4 - Exchange APDU Data -- 1 PAY (SAM ' + str(s) + ')', RSP_2C_OK),
                    ('*** Step 5 - Contact Power Off (SAM ' + str(s) + ')', RSP_2C18_OK),
                ]
                for tid, expect in steps:
                    if not run(tid, expect):
                        fail(tid + " at cycle " + str(j) + " => check RX or RX respond time...")
                        Result = False
                        break
                if not Result:
                    break
            if not Result:
                break
            passCount = passCount + 1

    DL.SetWindowText("Black", "--- PassThrough: STOP")
    run('*** Step 6 - PassThrough-----STOP')
    time.sleep(0.5)
else:
    fail("Reader does not support SAM card or SAM card is not inserted")

DL.SetWindowText("Black", "SAM test is completed: " + str(passCount) + " / " + str(CYCLES) + " cycles passed")
summary()
