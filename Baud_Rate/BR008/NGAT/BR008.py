#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR008 - Set Baud Rate with an out-of-range value (08h) must be rejected and the baud rate must not change
# (converted from BR008.pts)
# Commands are the TIDs in BR008.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    DL.SendCommand(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR008")
result = True
time.sleep(2)

DL.SetWindowText("Black", "")
DL.SetWindowText("Blue", "==================== [1/1] Testing 08h Out-Of-Range Baud ====================")
try:
    failed = []
    section("Set INVALID Reader Baud Rate...")
    # Docklight "Incorrect Parameter": 30 05 (+ optional byte)
    if not step("Set Baud Rate 08h - OUT OF RANGE", "30 05", "Incorrect Parameter (30 05)"):
        failed.append("Incorrect Parameter (30 05)")
    time.sleep(1)
    section("Pinging open port to make sure the baudrate is not changed ...")
    if not step("Ping", "18 00 00 00 FA 83", "Ping Successful"):
        failed.append("Ping")
    if failed:
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[Set Baud Rate 08h - OUT OF RANGE] " + ", ".join(failed) + " FAIL")
        DL.fails = DL.fails + 1
    else:
        DL.SetWindowText("Green", "Incorrect Parameter / Ping: PASS")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[Set Baud Rate 08h - OUT OF RANGE] Script error: " + str(e))
    DL.fails = DL.fails + 1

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
