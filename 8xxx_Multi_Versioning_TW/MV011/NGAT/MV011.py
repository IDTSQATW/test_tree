#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MV011 - Get Product Full Information (29-01): CT module (only if CT supported) and CL module, expect status 00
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
supportCT = (DL.ShowMessageBox("", "Does the reader support CT?\r\nOK = Yes, Cancel = No", 0) == 1)
steps = []
if supportCT:
    steps.append('29-01 Get Product, CT Card module information')
steps.append('29-01 Get Product, CL Card module information')

for tid in steps:
    DL.SetWindowText("Black", "--- " + tid)
    if not run(tid, HDR + " 29 00"):
        fail(tid)
        break
    show_ascii()
    time.sleep(0.5)

notice("Please check ASCII screen, make sure reader return correct data that meet spec!!")
summary()
