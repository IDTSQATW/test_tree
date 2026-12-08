#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO012 - SAM pass-through stress test (converted from Docklight LO012.pts / LO012.ptp)
# PT START, then 1000 cycles (refer to CS-7092) of SAM 1 and SAM 2:
#   Get ATR (2C-12) -> Exchange APDU 1PAY (2C-13) -> Contact Power Off (2C-18)
#   each response must arrive within 200 ms (TIMEOUT:200 in LO012.txt, refer to NEO3-19954)
# then PT STOP. Stops at the first failure.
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
CYCLES = 1000
SAMS = [1, 2]
RSP_2C_OK = HDR + " 2C 00"
RSP_2C18_OK = HDR + " 2C 00 00 00 1C 9B"

passCount = 0
if DL.ShowMessageBox("", "Does reader support to read SAM card & card was inserted?\r\nOK = Yes, Cancel = No", 0) == 1:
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
