#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MV014 - Get System Info (09-15)
# K81 (secure chip): expect status 00 and item 0E in the data
# RT1050 (app chip): response NOT checked (same as Docklight), check the data manually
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
supportK81 = (DL.ShowMessageBox("", "Does the reader support secure chip?\r\nOK = Yes, Cancel = No", 0) == 1)
supportRT1050 = (DL.ShowMessageBox("", "Does the reader support app chip?\r\nOK = Yes, Cancel = No", 0) == 1)

if supportK81:
    tid = '09-15 Get System Info (Get K81 all available system info)'
    DL.SetWindowText("Black", "--- " + tid)
    if not run(tid, HDR + " 09 00"):
        fail(tid)
        Result = False
    elif not DL.Check_RXResponse(0, "0E ??"):
        fail(tid + ": item 0E not found")
        Result = False
    else:
        show_ascii()
    time.sleep(0.5)

if supportRT1050 and Result:
    tid = '09-15 Get System Info (Get RT1050 all available system info)'
    DL.SetWindowText("Black", "--- " + tid)
    if run(tid):
        show_ascii()
    else:
        warn(tid + ": no response")
    time.sleep(0.5)

notice("Please check ASCII screen, make sure reader return correct data that meet spec!!")
summary()
