#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC203 - CL common AID function (CUP) (converted from AC203.pts)
# Commands are the TIDs in AC203.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 3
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
DL.SetWindowText("Blue", "TEST CASE: AC203")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight vbYesNo: OK = Yes, Cancel = No
isNEO3 = (DL.ShowMessageBox("", "Is Reader NEO3/ 4 project?", 0) == 1)
DL.SetWindowText("Black", "NEO3/ 4 project = " + ("Yes" if isNEO3 else "No"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

TAG84_0101 = ("Tag 84 = A000000333010101", "84 08 A0 00 00 03 33 01 01 01")
TAG84_0108 = ("Tag 84 = A000000333010108", "84 08 A0 00 00 03 33 01 01 08")

setup("Set default config", "Set default config", "04 00")
setup("Poll on Demand", "Poll on Demand", "01 00")
setup("Burst Off", "Burst Off" + sfx, "04 00")

# ---- Set common AID (CUP): only when this is NOT a NEO3/ 4 project
if not isNEO3:
    vp3300 = False
    if result and not isNEO2:
        vp3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
        DL.SetWindowText("Black", "VP3300 & F/W > v1.10 = " + ("Yes" if vp3300 else "No"))
    if isNEO2:
        setup("04-03 set group (04-00 set group 0)", "04-00 set group 0 (NEO2)", "04 00")
        setup("04-03 set group (04-03 set group E0)", "04-03 set group E0 (NEO2)", "04 00")
        vsfx = " (NEO2)"
    elif vp3300:
        setup("04-03 set group", "04-03 set group 6 (VP3300)", "04 00")
        vsfx = " (VP3300)"
    else:
        setup("04-03 set group", "04-03 set group 0", "04 00")
        vsfx = ""
    setup("04-02 set CUP AID - A000000333010101", "04-02 set CUP AID - A000000333010101" + vsfx, "04 00")
    setup("04-02 set CUP AID - A000000333010108", "04-02 set CUP AID - A000000333010108" + vsfx, "04 00")

# Docklight only checks Tag 84 here (the "02 23" check is commented out in AC203.pts)
card("02-40 IIN SAME card", "Click OK --> Tapped CUP IIN SAME card", "02-40", [TAG84_0101])

setup("Set tag DFED48 = 08 (Prefer US Common Debit CUP)", "Set tag DFED48 = 08 (Prefer US Common Debit CUP)", "04 00")

card("02-40 DFED48 = 08, IIN SAME card", "Click OK --> Tapped CUP IIN SAME card", "02-40", [TAG84_0108])
card("02-40 DFED48 = 08, IIN NOT SAME card", "Click OK --> Tapped CUP IIN NOT SAME card", "02-40", [TAG84_0101], last=True)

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
