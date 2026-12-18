#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA4000-1 - Load Retail MAC Salt via DKI (encryption key); DFEC47 = 01 -> MSR output has Tag DFEC48,
# DFEC47 = 00 -> no Tag DFEC48 (converted from EMA4000-1.pts)
# Commands are the TIDs in EMA4000-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def poll(tid, title):
    # Poll on Demand / Auto Poll
    section(title)
    return step(tid, "01 00 00 00", "Poll Response")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA4000-1")
result = True

# ---- Pre-condition
section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "04 00")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("90-12 (dki same) key = 1234567890123456")
    result = step("90-12 (dki same) key = 1234567890123456", "90 00 00 00", "90 00")
    if not result:
        setup_fail("90-12 (dki same) key = 1234567890123456")

# ---- Loading Retail MAC Salt (DKI): erase keys, KPK, DUKPT key, Retail MAC key index 54h, KCV
if result:
    section("Loading Retail MAC Salt")
    for tid, expect, label in [
            ("83-00", "83 00 00 00", "83-00 rx"),
            ("80-00 1", "80 00 00 00", "80-xx rx"),
            ("80-00 2", "80 00 00 00", "80-xx rx"),
            ("80-01", "80 00 00 00", "80-xx rx"),
            ("81-00", "81 00 00 00", "81-00 rx"),
            ("80-03 Index 54h", "80 00 00 00", "80-xx rx"),
            ("81-0A KCV 54h", "81 00 00 03", "81-0A rx")]:
        result = step(tid, expect, label)
        if not result:
            setup_fail("Loading Retail MAC Salt (" + tid + ")")
            break

# ---- Start test: DFEC47 = 01 (Tag DFEC48 expected), then DFEC47 = 00 (Tag DFEC48 not expected)
TAG_DFEC48 = "DF EC 48 10 6B 7F 27 B9 11 BD 4B 96 89 DC 25 3B 05 92 DE E1"
ROUNDS = [
    # (DFEC47 TID before the round or None, poll TID, poll title, message, command TID, response, DFEC48 expected)
    ("DFEC47 = 01", "Poll On Demand", "Poll on Demand",
     "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02 00", True),
    (None, "Auto Poll", "Auto Poll",
     "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00", True),
    ("DFEC47 = 00", "Poll On Demand", "Poll on Demand",
     "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02 00", False),
    (None, "Auto Poll", "Auto Poll",
     "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00", False),
]
dfec47 = ""
for i, (pre, ptid, ptitle, msg, cmd, rsp, want48) in enumerate(ROUNDS):
    if not result:
        break
    if pre:
        dfec47 = pre
        section(pre)
        result = step(pre, "04 00 00 00", "04 00")
        if not result:
            setup_fail(pre)
            break
    title = dfec47 + ": " + ("02-40 Activate Transaction" if cmd == "02-40" else "03-40 Get Transaction Result")
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    try:
        if not poll(ptid, ptitle):
            result = False
            DL.fails = DL.fails + 1
            fail_log.append("[" + title + "] " + ptitle + " FAIL, remaining tests skipped")
            break
        DL.ShowMessageBox("Card", msg, 0)
        section(title)
        DL.SendCommand(cmd)
        data = " ".join(responses())
        missing = []
        if not has(HDR + " " + rsp, data):
            missing.append(rsp)
        if want48 and not has(TAG_DFEC48, data):
            missing.append("Tag DFEC48")
        if (not want48) and has(TAG_DFEC48, data):
            missing.append("Tag DFEC48 present (not expected)")
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            result = False
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL, remaining tests skipped")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", rsp + " / Tag DFEC48 " + ("present" if want48 else "not present") + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.2)

# ---- Back to Poll on Demand
if result:
    if not poll("Poll On Demand", "Poll on Demand"):
        result = False
        DL.fails = DL.fails + 1
        fail_log.append("[End] Poll on Demand FAIL")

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
