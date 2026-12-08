#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MV012 - Get Device Tree Version (29-0B)
# Same as the Docklight script: responses are NOT checked (only shown), check the ASCII data manually.
# K81 secure tree: sent when K81 = Yes, or MH1903 = No (and K81 or MH1903 = Yes)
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
supportMH = (DL.ShowMessageBox("", "Does the reader support MH1903?\r\nOK = Yes, Cancel = No", 0) == 1)
supportK81 = (DL.ShowMessageBox("", "Does the reader support K81?\r\nOK = Yes, Cancel = No", 0) == 1)
supportRT1050 = (DL.ShowMessageBox("", "Does the reader support RT1050?\r\nOK = Yes, Cancel = No", 0) == 1)

steps = []
if supportK81 or supportMH:
    if supportK81 or (not supportMH):
        steps.append('29-0B Get Version of Secure Device Tree in K81')
    steps.append('29-0B Get Version of Project Device Tree in K81')
if supportRT1050:
    steps.append('29-0B Get Version of Secure Device Tree in RT1050')
    steps.append('29-0B Get Version of Project Device Tree in RT1050')

for tid in steps:
    DL.SetWindowText("Black", "--- " + tid)
    if run(tid):
        show_ascii()
    else:
        warn(tid + ": no response")
    time.sleep(0.5)

notice("Please check ASCII screen, make sure reader return correct data that meet spec!!")
summary()
