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

ACT_OK_NEO1 = "56 69 56 4F 74 65 63 68 32 00 02 00"
ACT_OK_NEO2 = "56 69 56 4F 74 65 63 68 32 00 02 23"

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
    RetOfStep = DL.SendCommand('18-01 Ping')
    if not (RetOfStep and DL.Check_RXResponse(0, "18 00 00 00", False)):
        DL.warnings = DL.warnings + 1
        DL.SetWindowText("Orange", "Ping: no 18-00 response (warning)")
    time.sleep(0.5)

    # 02-40 ACT CL only
    RetOfStep = DL.SendCommand('02-40 ACT_CL only')
    if not (RetOfStep and DL.Check_RXResponse(0, expect)):
        DL.fails = DL.fails + 1
        DL.SetWindowText("Red", "***** FAIL ***** at loop " + str(i))
        break
    passCount = passCount + 1
    time.sleep(1.0)

    # 05-01 Cancel (warning only)
    RetOfStep = DL.SendCommand('05-01 Cancel')
    if not (RetOfStep and DL.Check_RXResponse(0, "05 00 00 00", False)):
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
