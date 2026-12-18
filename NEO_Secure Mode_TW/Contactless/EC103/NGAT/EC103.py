#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC103 - JIRA#CS-3164 new cmd 90-12 (HMAC) (converted from EC103.pts)
# Commands are the TIDs in EC103.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 4
rounds = [0]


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


def setup(title, tid, expect):
    # One setup command; on failure the rest of the test is skipped (like Docklight)
    global result
    if not result:
        return
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)


def card(title, prompt, tid, checks, last=False):
    # One card tap: message box, send the TID, check all expected patterns
    global result
    if not result:
        return
    rounds[0] += 1
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (rounds[0], TOTAL_ROUNDS, title))
    try:
        DL.ShowMessageBox("Card", prompt, 0)
        DL.SendCommand(tid)
        data = " ".join(responses())
        missing = [name for name, pat in checks if not has(pat, data)]
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL" + ("" if last else ", remaining tests skipped"))
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
# JIRA#CS-3164: new cmd 90-12 (HMAC, 90-12 sets the Retail MAC key / salt, 16 bytes)
# (EC103.pts does not use readerType, so no NEO2 question here)
DL.SetWindowText("Blue", "TEST CASE: EC103")
result = True

CHK_9F39_91 = ("Tag 9F39 = 91", "9F 39 01 91")
CHK_9F39_07 = ("Tag 9F39 = 07", "9F 39 01 07")
CHK_DFEC21 = ("Tag DFEC21", "DF EC 21 10")

setup("04-09", "04-09", "04 00 00 00")
setup("Burst mode Off", "burst mode off", "04 00 00 00")
setup("Loading Salt (90-12)", "90-12", "90 00 00 00")

# ---- Poll on Demand + 02-40, then Auto Poll + 03-40 (9F39 = 91)
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
card("02-40 Activate Transaction (9F39 = 91)", "Click OK --> Tap VISA qVSDC card", "02-40",
     [("02 23", HDR + " 02 23"), CHK_9F39_91, CHK_DFEC21])
setup("Auto Poll", "Auto Poll", "01 00 00 00")
card("03-40 Get Transaction Result (9F39 = 91)", "Tap VISA qVSDC card --> Click OK", "03-40",
     [("03 23", HDR + " 03 23"), CHK_9F39_91, CHK_DFEC21])

setup("TTQ = 20 00 40 00", "TTQ = 20 00 40 00", "04 00 00 00")

# ---- Same again with TTQ = 20 00 40 00 (9F39 = 07)
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
card("02-40 Activate Transaction (9F39 = 07)", "Click OK --> Tap VISA qVSDC card", "02-40",
     [("02 23", HDR + " 02 23"), CHK_9F39_07, CHK_DFEC21])
setup("Auto Poll", "Auto Poll", "01 00 00 00")
card("03-40 Get Transaction Result (9F39 = 07)", "Tap VISA qVSDC card --> Click OK", "03-40",
     [("03 23", HDR + " 03 23"), CHK_9F39_07, CHK_DFEC21])

# ---- Reset to default
setup("04-09", "04-09", "04 00 00 00")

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
