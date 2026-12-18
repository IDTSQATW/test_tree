#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT105 - SAM test: SAM1/SAM2 ATR, APDU and power down in pass-through mode (converted from EVT105.pts)
# Commands are the TIDs in EVT105.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT105")
result = True

# ---- Pre-condition: pass-through mode on
section("Pass-Through ON")
result = step("Pass-Through ON", "2C 00")
if not result:
    setup_fail("Pass-Through ON")

# ---- Start test: ATR, APDU and power down on SAM1 and SAM2
if result:
    SAMS = ["SAM1", "SAM2"]
    for i, sam in enumerate(SAMS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(SAMS), sam))
        try:
            failed = []
            for cmd in [sam + " ATR_r", sam + " APDU_r", sam + " Power Down_r"]:
                section(cmd)
                if not step(cmd, "2C 00"):
                    DL.SetWindowText("Red", "** FAIL **")
                    failed.append(cmd)
            if failed:
                fail_log.append("[" + sam + "] " + ", ".join(failed) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", sam + " ATR / APDU / Power Down: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + sam + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)

# Note: in EVT105.pts "Pass-Through OFF" is only sent when statuscheck = 6, and statuscheck
# is never set, so Docklight never sends it. Kept the same here (TID is in EVT105.txt).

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
