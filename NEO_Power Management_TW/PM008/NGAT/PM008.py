#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM008 - FUI-96: PMC status after 04-09 Set Configuration Defaults (converted from PM008.pts)
# Commands are the TIDs in PM008.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: PM008")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition
# 12-02 Set Serial Number: 12 0B (serial number already set) or 12 00 is OK
section("12-02 Set Serial Number")
DL.SendCommand("12-02 Set Serial Number")
data = " ".join(responses())
result = has(HDR + " 12 0B 00 00", data) or has(HDR + " 12 00", data)
if result:
    DL.SetWindowText("Green", "[12 0B / 12 00] received")
else:
    DL.SetWindowText("Red", "[12 0B / 12 00] not received")
    setup_fail("12-02 Set Serial Number")
time.sleep(0.5)

if result:
    section("04-09 Set Configuration Defaults Command")
    result = step("04-09 Set Configuration Defaults Command", "04 00 00 00", "04 00")
    if not result:
        setup_fail("04-09 Set Configuration Defaults Command")

# ---- Start test: PMC status after the configuration defaults
if result:
    if isNEO2:
        title, tid, expect, label = "F0-05 Get Low Power Consumption Configuration", "F0-05 Get Low Power Consumption Configuration", "F0 00 00 09", "F0 00 00 09"
    else:
        title, tid, expect, label = "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 00 02 ?? ?? ?? ??", "F0 00"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % title)
    try:
        if step(tid, expect, label):
            DL.SetWindowText("Green", label + ": PASS")
        else:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + tid + "] " + label + " FAIL")
            DL.fails = DL.fails + 1
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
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
