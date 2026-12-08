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

isNEO1 = (DL.ShowMessageBox("", "Is this NEO1 project?\r\nOK = Yes, Cancel = No", 0) == 1)
isNEO234 = (DL.ShowMessageBox("", "Is this NEO2/ 3/ 4 project?\r\nOK = Yes, Cancel = No", 0) == 1)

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
        if DL.Check_RXResponse(0, "DF EE 1D", False):
            fail("C7-D7 check config: DFEE1D still exists at loop " + str(i))
            break
    time.sleep(0.1)
    passCount = passCount + 1

DL.SetWindowText("Black", "Set config test is completed: " + str(passCount) + " / " + str(LOOP_COUNT) + " passed")
summary()
