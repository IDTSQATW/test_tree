#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO008 - CT transaction stress test (converted from Docklight LO008.pts / LO008.ptp)
# Each loop: 60-10 (expect 60 00 + DFEE25 0010) -> 500 ms -> 60-11 (DFEE25 0004) -> 500 ms
#            -> 60-12 (DFEE25 0002) -> 500 ms
# Stops at the first failure.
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
