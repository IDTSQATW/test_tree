#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO006 - Reboot stress test (converted from Docklight LO006.pts / LO006.ptp)
# Each loop: 77-05 Reboot (expect 77 00) -> wait 12 s -> 18-01 Ping up to 4 times (expect 18 00)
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

passCount = 0
for i in range(1, LOOP_COUNT + 1):
    if (i - 1) % LOG_SPLIT == 0:
        DL.SetLogFileName("LO006_" + str(i))
    DL.SetWindowText("Black", "--- Reboot #" + str(i))

    if not run('77-05 Reboot', HDR + " 77 00 00 00"):
        fail("77-05 Reboot: no 77 00 response at loop " + str(i))
        break
    time.sleep(12.0)

    # Docklight version: Stop/Start communication, then 4 x Ping (500 ms apart), pass if any 18 00
    pingOK = False
    for k in range(4):
        if run('18-01 Ping', HDR + " 18 00 00 00", False):
            pingOK = True
            break
        time.sleep(0.5)
    if not pingOK:
        fail("18-01 Ping: no 18 00 response after reboot at loop " + str(i))
        break
    passCount = passCount + 1

DL.SetWindowText("Black", "Reboot test is completed: " + str(passCount) + " / " + str(LOOP_COUNT) + " passed")
summary()
