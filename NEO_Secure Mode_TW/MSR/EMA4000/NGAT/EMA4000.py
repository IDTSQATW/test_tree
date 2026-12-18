#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA4000 - JIRA#CS-3164: new cmd 90-12 (load Retail MAC key / salt, 16 bytes); MSR swipe must output Tag DFEC21
# (converted from EMA4000.pts)
# Commands are the TIDs in EMA4000.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: EMA4000")
result = True

# ---- Pre-condition
for title, tid, expect, label in [
        ("04-09", "04-09", "04 00 00 00", "burst off"),
        ("Burst mode Off", "burst mode off", "04 00 00 00", "burst off"),
        ("Loading Salt (90-12)", "90-12", "90 00 00 00", "90 00")]:
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)
        break

# ---- Start test: swipe the card with 02-40 (Poll on Demand), then 03-40 (Auto Poll)
TAG_DFEC21 = "DF EC 21 10 45 B8 11 F4 23 8B 48 E8 9A E8 39 1B 0C 39 D3 98"
ROUNDS = [
    # (title, poll TID, poll title, message, command TID, response check)
    ("02-40 Activate Transaction", "Poll On Demand", "Poll on Demand",
     "Click OK --> Swipe card (PAN=4472700000001529)", "02-40", "02 00"),
    ("03-40 Get Transaction Result", "Auto Poll", "Auto Poll",
     "Swipe card (PAN=4472700000001529) --> Click OK", "03-40", "03 00"),
]
for i, (title, ptid, ptitle, msg, cmd, rsp) in enumerate(ROUNDS):
    if not result:
        break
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
        CHECKS = [(rsp, HDR + " " + rsp), ("Tag DFEC21", TAG_DFEC21)]
        missing = [name for name, pat in CHECKS if not has(pat, data)]
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            result = False
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL, remaining tests skipped")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", rsp + " / Tag DFEC21: PASS")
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
