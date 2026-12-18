#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MF001600 - Mifare Classic pass-through test (converted from MF001600.pts)
# Negative: read block 1 of Mifare card 308-002 without authentication must be rejected
# Commands are the TIDs in MF001600.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Note: Docklight overwrote "result" at every step and graded only the last one;
# here every checked response counts.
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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
    rx = ""
    opt = 0
    for tk in pattern.upper().split() + [""]:
        if tk == "##":
            opt += 1
            continue
        if opt:
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % opt
            opt = 0
        if tk == "":
            break
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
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

# Expected responses (Docklight receive sequences from MF001600.ptp)
RX = {
    "PT generic resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? ?? ??",
}


def check(tid, name):
    # Send a TID and check its response against RX[name]
    section(tid)
    return step(tid, RX[name], name)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF001600")
result = True
neg_ok = False

DL.ShowMessageBox("Mifare card", "Please remove any card from the reader and prees OK to continue.", 0)

ok = check("PT Start", "PT generic resp")
if not ok:
    setup_fail("PT Start")
else:
    DL.ShowMessageBox("Mifare card test", "Please place Mifare test card 308-002 on the reader and press OK to continue.", 0)
    ok = check("Poll for Token (10 sec)", "PT generic resp")
    if not ok:
        setup_fail("Poll for Token (10 sec)")

if ok:
    # Negative test: the read without authentication must be rejected.
    # Docklight: PASS when [PT generic resp] (status 00) is NOT received for this command.
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] Unauthenticated read of block 1 ====================")
    try:
        DL.SetWindowText("Black", "--- Read 1 Block, starting Block #1")
        DL.SendCommand("Read 1 Block, starting Block #1")
        if has(RX["PT generic resp"], " ".join(responses())):
            DL.SetWindowText("Red", "[PT generic resp] received, the read was accepted")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[Unauthenticated read of block 1] Read 1 Block, starting Block #1 (PT generic resp received, read accepted) FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "[PT generic resp] not received, the read was rejected as expected")
            DL.SetWindowText("Green", "Unauthenticated read of block 1: PASS")
            neg_ok = True
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Unauthenticated read of block 1] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)
result = neg_ok

# Docklight always sends PT Stop at the end and does not check its response
section("PT Stop")
try:
    DL.SendCommand("PT Stop")
    DL.SetWindowText("Black", "[PT Stop] response not checked (as in Docklight)")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
time.sleep(1.5)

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
