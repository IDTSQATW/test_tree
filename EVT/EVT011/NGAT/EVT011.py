#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT011 - Stress test (> 12 h): set test count, start, stop, read verified count, remove file
# Converted from EVT011.pts. The .pts has no executable test steps, only a written procedure;
# this script runs that procedure. Expected response status (99 00) is assumed (no Docklight receive sequence).
# Commands are the TIDs in EVT011.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def resp_data(cmd):
    # Data bytes of the first "<cmd> 00" response of the last command (header/length/CRC removed)
    for r in responses():
        b = r.replace(" ", "")
        b = [b[i:i + 2] for i in range(0, len(b), 2)]
        h = HDR.split()
        for k in range(len(b) - 13):
            if b[k:k + 10] == h and b[k + 10] == cmd and b[k + 11] == "00":
                n = int(b[k + 12], 16) * 256 + int(b[k + 13], 16)
                return b[k + 14:k + 14 + n]
    return None


# Get Verified Count data: 8 fields of 3 bytes
FIELDS = ["Test cycles", "NFC Fail Count", "Flash Fail Count", "Backlight Fail Count",
          "Beeper Fail Count", "LED Fail Count", "LCD Fail Count", "Test Timing Setting"]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT011")
result = True

# ---- 0. Pre-condition (OK = Yes, Cancel = No)
if DL.ShowMessageBox("", "Is the reader under Deactivated mode?", 0) != 1:
    result = False
    setup_fail("Reader is under Deactivated mode")

# ---- 1./2. Set test count and start the non-stop stress test
for title, tid in [("1. Stress Test - Set Test Count-M", "Stress Test - Set Test Count-M"),
                   ("2. Stress Test - ON (non-stop test)", "Stress Test - ON")]:
    if not result:
        break
    section(title)
    result = step(tid, "99 00")
    if not result:
        setup_fail(tid)

# ---- 3. Stop the stress test manually after more than 12 hours
if result:
    section("3. Stress Test - OFF")
    DL.ShowMessageBox("Stress Test", "Stress test is running (non-stop).\r\nLet it run MORE than 12 hours, then click OK to stop it.", 0)
    result = step("Stress Test - OFF", "99 00")
    if not result:
        setup_fail("Stress Test - OFF")

# ---- 4. Read the verified count and check for fail items
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] 4. Stress Test - Get Verified Count ====================")
    try:
        ok = step("Stress Test - Get Verified Count", "99 00")
        data = resp_data("99") if ok else None
        if not ok:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[Stress Test - Get Verified Count] 99 00 FAIL")
            DL.fails = DL.fails + 1
        elif data is None or len(data) < 24:
            DL.SetWindowText("Red", "Data length < 24 bytes: FAIL")
            fail_log.append("[Stress Test - Get Verified Count] data length FAIL")
            DL.fails = DL.fails + 1
        else:
            bad = []
            for j, name in enumerate(FIELDS):
                v = int("".join(data[j * 3:j * 3 + 3]), 16)
                txt = "Data[%d-%d] %s = %d (%s)" % (j * 3, j * 3 + 2, name, v, " ".join(data[j * 3:j * 3 + 3]))
                if 1 <= j <= 6 and v != 0:
                    bad.append(name)
                    DL.SetWindowText("Red", txt + ": FAIL")
                else:
                    DL.SetWindowText("Black", txt)
            if bad:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[Stress Test - Get Verified Count] " + ", ".join(bad) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "No fail item: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Stress Test - Get Verified Count] Script error: " + str(e))
        DL.fails = DL.fails + 1

    # ---- 5. Clear record and setting
    section("5. Stress Test - Remove File")
    if not step("Stress Test - Remove File", "99 00"):
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[Stress Test - Remove File] 99 00 FAIL")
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
