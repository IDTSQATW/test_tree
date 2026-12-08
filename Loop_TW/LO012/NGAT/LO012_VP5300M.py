#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO012_VP5300M - SAM pass-through test for VP5300M (converted from Docklight LO012_VP5300M.pts / .ptp)
# PT START, then SAM 1 and SAM 2 once: Get ATR -> Exchange APDU 1PAY -> Contact Power Off
# (400 ms between steps), then PT STOP (expect 2C 00).
# Note: the .ptp defines SAM 1-8, but the Docklight script only tests SAM 1-2 (kept the same).
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"


def run(tid, expect=None, update=True):
    # send a TID defined in the .txt; if expect is given, check response 0 contains it
    ret = DL.SendCommand(tid)
    if expect is None:
        return ret
    return ret and DL.Check_RXResponse(0, expect, update)


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
SAMS = [1, 2]
RSP_2C_OK = HDR + " 2C 00"
RSP_2C18_OK = HDR + " 2C 00 00 00 1C 9B"

if DL.ShowMessageBox("", "Does reader support to read SAM card & card was inserted?\r\nOK = Yes, Cancel = No", 0) == 1:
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
