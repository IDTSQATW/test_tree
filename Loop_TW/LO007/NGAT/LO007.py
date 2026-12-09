#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO007 - Stress test for CL transaction
# Converted from Docklight LO007.pts / LO007.ptp (commands are defined in LO007.txt)
#
# Each loop (LOOP_COUNT times):
#   18-01 Ping -> 500 ms
#   02-40 ACT (CL only): NEO1 expects status 00, NEO2/NEO3 expect status 23
#   1 s -> 05-01 Cancel -> 1 s
#   NEO1 only: 2C-01 Pass Through ON -> 200 ms -> OFF -> 2 s
# Stops at the first failed transaction (same as the Docklight script).
#
# 61-xx frames (LCD messages sent by readers WITHOUT an LCD) are skipped automatically,
# whatever their number:
#   - every command has TIDs "<name> [k]" in LO007.txt with k empty EXR lines (k = 1..max)
#   - the script sends "[k]", looks through the k received frames for the frame whose
#     command byte matches the command sent (61-xx and other frames are ignored)
#   - if all k frames were 61-xx, it re-sends with k+1 (the reply had not arrived yet)
#   - the number that worked is remembered, so later loops normally need one send only
# Works the same for readers with LCD (k stays 1).
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

LOOP_COUNT = 10000      # number of CL transactions
LOG_SPLIT = 1000        # start a new log file every N loops

HDR = "5669564F746563683200"           # "ViVOtech2\0"
ACT_OK_NEO1 = "00"                     # 02-40 status byte expected
ACT_OK_NEO2 = "23"

# name in LO007.txt : [command byte, max EXR count, frames-per-send learned so far]
CMDS = {
    '18-01 Ping':        ["18", 4, 1],
    '02-40 ACT_CL only': ["02", 12, 1],
    '05-01 Cancel':      ["05", 6, 1],
}

def _norm(s):
    if s is None:
        return ""
    s = str(s).upper()
    return "".join([c for c in s if c in "0123456789ABCDEF"])

def _frames(k):
    """Frames received for the last SendCommand (up to k)."""
    out = []
    for n in range(k):
        try:
            r = DL.Get_RXResponse(n)
        except Exception:
            r = None
        r = _norm(r)
        if r == "":
            break
        out.append(r)
    return out

def _pick(frames, cmd):
    """Index of the first frame whose command byte is 'cmd' (61-xx etc. skipped)."""
    for n in range(len(frames)):
        f = frames[n]
        p = f.find(HDR)
        if p >= 0 and f[p + 20:p + 22] == cmd:
            return n, f[p:]
    return -1, None

def xfer(name, before_resend=None):
    """Send command 'name', skip any number of 61-xx frames.
    Returns the reply frame (hex string, starting at the ViVOtech2 header) or None."""
    cmd, kmax, k = CMDS[name]
    k0 = k
    restarts = 0
    while k <= kmax:
        ok = DL.SendCommand(name + " [" + str(k) + "]")
        fr = _frames(k)
        n, reply = _pick(fr, cmd)
        if reply is not None:
            if n + 1 != k0:
                DL.SetWindowText("Blue", name + ": reply after " + str(n) + " other frame(s) (61-xx skipped)")
            CMDS[name][2] = n + 1
            return reply
        if len(fr) >= k:
            # k frames arrived, none was the reply -> more 61-xx than expected, wait for one more
            k = k + 1
        elif restarts < 3:
            # fewer frames than expected (timeout) -> start counting again from 1
            restarts = restarts + 1
            k = 1
        else:
            break
        if before_resend:
            before_resend()
    CMDS[name][2] = k0
    return None

def _settle_act():
    # let the running transaction finish and cancel it before 02-40 is sent again
    time.sleep(1.5)
    xfer('05-01 Cancel')
    time.sleep(1.0)

def _settle_short():
    time.sleep(0.5)

# ---------------- TEST BEGINS ----------------
isNEO1 = (DL.ShowMessageBox("", "Is this NEO1 reader?\r\nOK = Yes (NEO1), Cancel = No (NEO2/NEO3)", 0) == 1)
if isNEO1:
    DL.SetWindowText("Green", "*** NEO1 reader: expect 02-40 status 00 ***")
    expect = ACT_OK_NEO1
else:
    DL.SetWindowText("Green", "*** NEO2/NEO3 reader: expect 02-40 status 23 ***")
    expect = ACT_OK_NEO2

DL.ShowMessageBox("", "Place any CL card (can return 23 status code) on reader --> Click OK", 0)

passCount = 0
for i in range(1, LOOP_COUNT + 1):
    if (i - 1) % LOG_SPLIT == 0:
        DL.SetLogFileName("LO007_" + str(i))
    DL.SetWindowText("Black", "//////////////    CL Transaction test # " + str(i) + "  //////////////")

    # 18-01 Ping (Docklight version did not check it: warning only)
    r = xfer('18-01 Ping', _settle_short)
    if r is None or r[22:28] != "000000":
        DL.warnings = DL.warnings + 1
        DL.SetWindowText("Orange", "Ping: no 18-00 response (warning)")
    time.sleep(0.5)

    # 02-40 ACT CL only
    r = xfer('02-40 ACT_CL only', _settle_act)
    if r is None:
        DL.fails = DL.fails + 1
        DL.SetWindowText("Red", "02-40: no response")
        DL.SetWindowText("Red", "***** FAIL ***** at loop " + str(i))
        break
    if r[22:24] != expect:
        DL.fails = DL.fails + 1
        DL.SetWindowText("Red", "02-40: status " + r[22:24] + ", expected " + expect)
        DL.SetWindowText("Red", "***** FAIL ***** at loop " + str(i))
        break
    passCount = passCount + 1
    time.sleep(1.0)

    # 05-01 Cancel (warning only)
    r = xfer('05-01 Cancel', _settle_short)
    if r is None or r[22:28] != "000000":
        DL.warnings = DL.warnings + 1
        DL.SetWindowText("Orange", "Cancel: no 05-00 response (warning)")
    time.sleep(1.0)

    # NEO1 only: Pass Through ON / OFF
    if isNEO1:
        DL.SendCommand('2C-01-----Pass Through ON')
        time.sleep(0.2)
        DL.SendCommand('2C-01-----Pass Through OFF')
        time.sleep(2.0)

DL.SetWindowText("Black", "Stress test is completed: " + str(passCount) + " / " + str(LOOP_COUNT) + " transactions passed")

if (0 < (DL.fails + DL.warnings)):
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
