#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT010 - PCB SN set/get, CTLS antenna, PCB version, battery value and LCD ID under UMFG secure task (converted from EVT010.pts)
# Commands are the TIDs in EVT010.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


def responses():
    # All responses received for the last command, as "XX XX ..." strings
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or str(r).strip() == "":
            break
        out.append(" ".join(str(r).upper().split()))
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, pattern, label):
    # Send a TID and check the response contains the Docklight receive sequence
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# Docklight receive sequences
RX_9000 = HDR + " 90 00 ?? ??"            # 90 00
RX_9000_L0C = HDR + " 90 00 00 0C"        # 90 00, L= 0C
RX_F800 = HDR + " F8 00"                  # F8 00
RX_F000 = HDR + " F0 00 00 02 ?? ??"      # F0 00
RX_LCDID = HDR + " 90 00 00 01 02"        # LCD ID rx

ITEMS = [   # (title, TID, expected, receive sequence name)
    ("PCB SN Set", "PCB SN Set", RX_9000, "90 00"),
    ("PCB SN Get", "PCB SN Get", RX_9000_L0C, "90 00, L= 0C"),
    ("CTLS ANT Get", "CTLS ANT Get", RX_F800, "F8 00"),
    ("Get PCB Ver", "Get PCB Ver", RX_9000, "90 00"),
    ("Battery Get Vaule", "Battery Get Vaule", RX_F000, "F0 00"),
    ("LCD ID", "LCD ID", RX_LCDID, "LCD ID rx"),      # TS test item, should get 02, need to check DVT value
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT010")
result = True

# ---- Pre-condition: master reset (OK = Yes, Cancel = No)
reset_done = (DL.ShowMessageBox("", "If Reader already do master reset?", 0) == 1)
if not reset_done:
    result = False
    DL.SetWindowText("Red", "Please do master reset first.....")
    setup_fail("Master reset")

if result:
    section("90-07_UMFG Start Secure Task")
    result = step("UMFG Start Secure Task Control", RX_9000, "90 00")
    if not result:
        setup_fail("90-07_UMFG Start Secure Task")

if result:
    for i, (title, tid, pat, rxname) in enumerate(ITEMS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ITEMS), title))
        try:
            if not step(tid, pat, rxname):
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] " + rxname + " FAIL")
                DL.fails = DL.fails + 1
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + title + "] Script error: " + str(e))
            DL.fails = DL.fails + 1

# ---- Leave the UMFG secure task (result ignored, as in Docklight)
if reset_done:
    section("90-07_UMFG Start Secure Task (disable)")
    try:
        step("UMFG Start Secure Task Disable", RX_9000, "90 00")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
