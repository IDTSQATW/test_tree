#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO008 - CT transaction stress test (converted from Docklight LO008.pts / LO008.ptp)
# Each loop: 60-10 (expect 60 00 + DFEE25 0010) -> 500 ms -> 60-11 (DFEE25 0004) -> 500 ms
#            -> 60-12 (DFEE25 0002) -> 500 ms
# Stops at the first failure.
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


# Commands and timeouts (same as in LO008.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 2000),
    "60-10 Start CT trans": ("IDG", "60 10 01 00 0A 00 0A 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 5000),
    "60-11 CT Authenticate Trans": ("IDG", "60 11 00 00 C8", 5000),
    "60-12 CT complete Trans": ("IDG", "60 12 01 8A 02 30 30", 5000),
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
LOOP_COUNT = 10000
LOG_SPLIT = 1000

DL.ShowMessageBox("", "Insert T=0 test card, click OK", 0)

STEPS = [
    ('60-10 Start CT trans',        HDR + " 60 00 ?? ?? ?? ** DF EE 25 02 00 10"),
    ('60-11 CT Authenticate Trans', HDR + " 60 00 ?? ?? ?? ** DF EE 25 02 00 04"),
    ('60-12 CT complete Trans',     HDR + " 60 00 ?? ?? ?? ** DF EE 25 02 00 02"),
]

passCount = 0
stop = False
for i in range(1, LOOP_COUNT + 1):
    if (i - 1) % LOG_SPLIT == 0:
        DL.SetLogFileName("LO008_" + str(i))
    DL.SetWindowText("Black", "///////////   CT transaction # " + str(i) + "  /////////////")
    for tid, expect in STEPS:
        if not run(tid, expect):
            fail(tid + " at loop " + str(i))
            stop = True
            break
        time.sleep(0.5)
    if stop:
        break
    passCount = passCount + 1

DL.SetWindowText("Black", "Stress test: CT ACT is completed: " + str(passCount) + " / " + str(LOOP_COUNT) + " passed")
summary()
