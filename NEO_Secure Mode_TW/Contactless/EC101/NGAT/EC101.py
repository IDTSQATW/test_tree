#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC101 - JIRA#CS-3663 DFEF4C/DFEF4D output on status 0x0A, refund transaction (converted from EC101.pts)
# Commands are the TIDs in EC101.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 1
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
# JIRA#CS-3663: DFEF4C/DFEF4D are output when status code is 0x0A and transaction type is refund (error code 42900005)
DL.SetWindowText("Blue", "TEST CASE: EC101")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True


def setup_missing(title, seq):
    # EC101.ptp has no Docklight sequence for the NEO2 variant of this step
    global result
    if not result:
        return
    section(title)
    DL.SetWindowText("Red", "Sequence '" + seq + "' is not defined in EC101.ptp (Docklight project)")
    result = False
    setup_fail(title + " (sequence '" + seq + "' not defined)")


setup("04-09", "04-09", "04 00")
setup("Erase All Key (83-00)", "Erase All Key (83-00)", "83 00")
setup("Burst mode Off", "burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00")
setup("Poll On Demand", "Poll On Demand", "01 00 00 00")
if isNEO2:
    setup_missing("Set group 7", "Set group 7 (NEO2)")
    setup_missing("04-02 set A0 00 00 00 04 10 10 to group 7", "04-02 set A0 00 00 00 04 10 10 to group 7 (NEO2)")
else:
    setup("Set group 7", "Set group 7", "04 00")
    setup("04-02 set A0 00 00 00 04 10 10 to group 7", "04-02 set A0 00 00 00 04 10 10 to group 7", "04 00")

card("02-40 w/ 9C = 20", "Click OK --> Tap Card 13#-MC No.1 card", "02-40 w/ 9C = 20",
     [("02 0A", HDR + " 02 0A ?? ?? ?? FF EE 1F 04 42 90 00 05"),
      ("DFEF4C", "DF EF 4C 06 00 26 00 00 00 00"),
      ("DFEF4D", "DF EF 4D 26 3B 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 3D 31 32 30 37 32 30 31 30 30 30 30 30 30 30 30 30 30 30 30 3F")],
     last=True)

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
