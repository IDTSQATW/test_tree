#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO001-6 - Set configuration / reset to default stress test (converted from Docklight LO001-6.pts / LO001-6.ptp)
# Each loop:
#   1. Change DFEE1D (FFEE1D on NEO1): NEO1 -> 04-00 FFEE1D, NEO2/3/4 -> C7-D7, other -> 04-00 DFEE1D (expect status 00)
#   2. 04-09 Set defaults (expect 04 00). On failure: 20 x Ping (200 ms), wait 10 s, then stop.
#   3. Check default: NEO1 -> 03-02 has FFEE1D default, other non-NEO2/3/4 -> 03-02 has DFEE1D default,
#      NEO2/3/4 -> C7-D7 check config must NOT contain DFEE1D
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


# Commands and timeouts (same as in LO001-6.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 200),
    "03-02": ("IDG", "03 02", 5000),
    "04-09": ("IDG", "04 09", 5000),
    "04-00 to change DFEE1D": ("IDG", "04 00 DF EE 2D 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 00 00 9F 1A 02 08 40 9F 40 05 60 00 00 30 00 9F 66 04 30 00 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 34 06 00 00 00 01 00 00 DF EE 35 03 00 06 01 DF EE 36 06 00 00 00 00 80 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 DF EE 5C 04 01 50 00 00 DF EE 70 01 00 DF EE 71 02 00 00 DF EE 72 02 00 00 DF EE 73 02 00 00 DF EE 74 01 00 DF EE 1D 05 03 03 7E 0B 32 DF EE 7D 01 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 53 01 00 DF EE 6B 08 00 00 00 00 00 00 00 00 DF EE 44 02 9D FF DF EE 1C 01 03 DF EF 29 02 00 00 DF ED 18 01 01 DF EE 7E 01 00 9A 03 24 01 18 9F 21 03 06 40 43", 5000),
    "04-00 to change FFEE1D (NEO1)": ("IDG", "04 00 FF E4 01 00 DF 65 01 00 DF 66 01 00 DF 68 01 00 DF 6A 01 01 DF 75 03 00 00 00 DF 7C 01 00 DF 7D 01 01 DF 7F 01 00 FF F3 02 07 FF FF F7 01 00 FF F9 01 03 FF FA 02 00 00 FF FB 01 00 DF 89 1B 01 01 9F 15 02 00 00 9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 40 05 60 00 00 10 01 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FF F8 01 03 9F 53 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 66 04 80 00 40 00 DF 64 01 00 FF F0 03 02 00 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 00 01 FF F5 06 00 00 00 00 80 00 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 DF ED 3F 01 00 DF ED 49 01 00 FF EE 1D 05 03 03 7E 0B 30 FF EE 20 02 05 DC DF EF 4B 03 12 B6 00 DF EE 3A 02 00 00 DF EF 6E 02 0D 0D DF EF 6F 01 30 DF EF 72 01 00 9F 1E 08 32 33 34 35 36 37 38 39 9A 03 14 08 10 9F 21 03 12 07 18", 5000),
    "C7-D7 to change DFEE1D (NEO3)": ("IDG", "C7 D7 DF EE 1D 05 03 03 7E 0B 32", 5000),
    "C7-D7 to check config": ("IDG", "C7 D7", 1500),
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

isNEO1 = (DL.ShowMessageBox("", "Is this NEO1 project?", 0) == 1)
isNEO234 = (DL.ShowMessageBox("", "Is this NEO2/ 3/ 4 project?", 0) == 1)

RSP_OK = HDR + " ?? 00 00 00"     # any command, status 00, no data
if isNEO234:
    CHANGE_TID = 'C7-D7 to change DFEE1D (NEO3)'
elif isNEO1:
    CHANGE_TID = '04-00 to change FFEE1D (NEO1)'
else:
    CHANGE_TID = '04-00 to change DFEE1D'
DL.SetWindowText("Green", "*** Change config with: " + CHANGE_TID + " ***")

passCount = 0
for i in range(1, LOOP_COUNT + 1):
    if (i - 1) % LOG_SPLIT == 0:
        DL.SetLogFileName("LO001-6_" + str(i))
    DL.SetWindowText("Black", "//////////////    Set config test # " + str(i) + "  //////////////")

    # 1. change DFEE1D / FFEE1D
    if not run(CHANGE_TID, RSP_OK):
        fail(CHANGE_TID + " at loop " + str(i))
        break
    time.sleep(0.5)

    # 2. 04-09 set defaults
    if not run('04-09', HDR + " 04 00 00 00"):
        fail("04-09 at loop " + str(i))
        for k in range(20):
            run('18-01 Ping')
            time.sleep(0.2)
        time.sleep(10.0)
        break
    time.sleep(0.5)

    # 3. check default value
    if not isNEO234:
        if isNEO1:
            ok = run('03-02', "FF EE 1D 05 04 04 2A 0C 31")
        else:
            ok = run('03-02', "DF EE 1D 05 04 04 2A 0C 31")
        if not ok:
            fail("03-02: DFEE1D/FFEE1D is not default at loop " + str(i))
            break
    else:
        run('C7-D7 to check config')
        if check_reply("DF EE 1D", False):
            fail("C7-D7 check config: DFEE1D still exists at loop " + str(i))
            break
    time.sleep(0.1)
    passCount = passCount + 1

DL.SetWindowText("Black", "Set config test is completed: " + str(passCount) + " / " + str(LOOP_COUNT) + " passed")
summary()
