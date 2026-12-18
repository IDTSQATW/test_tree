#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1002 - (data encryption off) send activate transaction, swipe the card so that it fails;
#           the reader returns a status and the LCD goes back to idle (converted from EMA1002.pts)
# Commands are the TIDs in EMA1002.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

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
DL.SetWindowText("Blue", "TEST CASE: EMA1002")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Burst mode off, poll on demand
section("Burst mode OFF *** " + ("NEO2" if isNEO2 else "not NEO2"))
result = step("Burst mode off (NEO2)" if isNEO2 else "Burst mode off", "04 00 00 00")
if not result:
    setup_fail("Burst mode OFF")

if result:
    section("Poll on Demand")
    result = step("Poll on Demand", "01 00 00 00", "Poll Response")
    if not result:
        setup_fail("Poll on Demand")

# ---- Start test: 02-40, failed swipe -> reader returns 02 08 (timeout) or 02 00, LCD back to idle
if result:
    CARD_CMDS = ["Activate Transaction 02-40"]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Click OK, swipe IDT std test card but FAILED", 0)
            DL.SendCommand(cmd)
            data = " ".join(responses())
            r1 = has(HDR + " 02 08 00", data)
            r2 = has(HDR + " 02 00", data)
            DL.SetWindowText("Green" if r1 else "Black", "[02 08] " + ("received" if r1 else "not received"))
            DL.SetWindowText("Green" if r2 else "Black", "[02 00] " + ("received" if r2 else "not received"))
            missing = []
            if r1 or r2:
                if DL.ShowMessageBox("LCD", "Does LCD/ LED change to idle mode?", 0) != 1:
                    missing.append("LCD/ LED back to idle (operator answered No)")
            else:
                missing.append("02 08 / 02 00 response")
            for name in missing:
                DL.SetWindowText("Red", name + ": FAIL")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "02 08 / 02 00 response, LCD/ LED idle: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)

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
