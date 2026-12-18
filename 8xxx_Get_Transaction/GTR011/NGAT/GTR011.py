#!/usr/bin/env python
# -*- coding: utf-8 -*-
# GTR011 - Get Transaction Result (03-00) polling while Discover D002 is swiped repeatedly (junk data check) (converted from GTR011.pts)
# Commands are the TIDs in GTR011.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def run_round(i, n, title, tid, checks, box=None, pre_tid=None):
    # One test round: optional operator message box, optional command sent first
    # without a response check, then send the TID and check every expected pattern
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        if pre_tid:
            DL.SetWindowText("Black", "--- " + pre_tid + " (response not checked)")
            DL.SendCommand(pre_tid)
            time.sleep(0.1)
            DL.SetWindowText("Black", "--- " + tid)
        DL.SendCommand(tid)
        data = " ".join(responses())
        missing = []
        for name, pat in checks:
            if has(pat, data):
                DL.SetWindowText("Green", "[" + name + "] received")
            else:
                DL.SetWindowText("Red", "[" + name + "] not received")
                missing.append(name)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            ok = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR011")
result = True

# ---- Auto Poll
section("Auto Poll")
result = step("Auto Poll", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", "Poll Response")
if not result:
    setup_fail("Auto Poll")
if result:
    # ---- Burst Mode Off
    section("Burst Mode Off")
    result = step("Burst Mode Off", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", "Config Response")
    if not result:
        setup_fail("Burst Mode Off")

# ---- Get Transaction Result (03-00) polling while Discover D002 is swiped repeatedly (junk data check)
# Docklight polls 200 times (200 ms pause, 100 ms wait each) and forces the result back to 1
# after every poll, so the verdict never depends on the responses: the operator checks the
# log for data that does not look like ASCII track data.
if result:
    TITLE = "Get Transaction Result polling"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] " + TITLE + " ====================")
    try:
        DL.ShowMessageBox("Advanced PassThrough", "continue to Swipe Discover Card (D002) on reader until it times out to verify if junk data is being passed. Any data that does not look like Track information in ASCII. When ready click OK", 0)
        for k in range(1, 201):
            time.sleep(0.2)
            DL.SetWindowText("Black", "--- Get Transaction Result (%d/200)" % k)
            DL.SendCommand("Get Transaction Result")
            if has("56 69 56 4F 74 65 63 68 32 00 03 00 00 71 41 42 36 30 31 31 30 30 30 39 39 32 31 32 35 39 33 34 5E 4E 45 54 57 4F 52 4B 2F 44 49 53 43 4F 56 45 52 20 20 20 20 20 20 20 20 20 20 5E 31 30 30 32 31 30 31 31 30 30 30 31 31 34 34 34 32 34 30 31 25 36 30 31 31 30 30 30 39 39 32 31 32 35 39 33 34 3D 31 30 30 32 31 30 31 31 30 30 30 31 31 34 34 34 32 34 30 31 00 FF EE 01 04 DF 30 01 0C 31 5E", " ".join(responses())):
                DL.SetWindowText("Green", "[Discover Card Swipe] received")
            else:
                DL.SetWindowText("Black", "--- Waiting for card")
        DL.SetWindowText("Green", TITLE + ": done (not part of the verdict, as in Docklight)")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + TITLE + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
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
