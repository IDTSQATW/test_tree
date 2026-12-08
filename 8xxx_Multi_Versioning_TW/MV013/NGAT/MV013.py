#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MV013 - Set Model Number (90-15), refer to NEO3-9585
# The Docklight MV013.pts has NO executable test step (only comments):
#   Step 0: let device work in De-activation state.
#   Step 1: Send 90-21 (Full Device Reset)
#   Step 2: Send 90-15 to set Model Number
# Kept the same: this script only shows the procedure. The two 90-15 commands from MV013.ptp
# are defined in MV013.txt for manual sending.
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


def show_ascii():
    # show the data field of response 0 as ASCII (for "check ASCII screen")
    try:
        rsp = str(DL.Get_RXResponse(0)).split()
        if len(rsp) > 16:
            DL.SetWindowText("Blue", "ASCII: " + DL.getASCIIArray("".join(rsp[14:-2])))
    except Exception as e:
        pass


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + msg)


def notice(msg):
    DL.SetWindowText("Blue", "///// NOTICE ///////////////////////////////////////////////////////////")
    DL.SetWindowText("Blue", msg)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
notice("Refer to NEO3-9585\r\nStep 0: let device work in De-activation state.\r\nStep 1: Send 90-21 (Full Device Reset)\r\nStep 2: Send 90-15 to set Model Number (TID in MV013.txt)\r\nPlease check ASCII screen, make sure reader return correct data that meet spec!!")
summary()
