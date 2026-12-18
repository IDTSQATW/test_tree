#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC201 - CL common AID function (MasterCard) (converted from AC201.pts)
# Commands are the TIDs in AC201.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: AC201")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

RESP_02 = ("02 23", HDR + " 02 23")
TAG84_041010_01 = ("Tag 84 = A0000000041010 01", "84 08 A0 00 00 00 04 10 10 01")
TAG84_041010 = ("Tag 84 = A0000000041010", "84 07 A0 00 00 00 04 10 10")
TAG84_042203 = ("Tag 84 = A0000000042203", "84 07 A0 00 00 00 04 22 03")

setup("Set default config", "Set default config", "04 00")
setup("Poll on Demand", "Poll on Demand", "01 00")
setup("Burst Off", "Burst Off" + sfx, "04 00")

# ---- 04-03 set group (VP3300 1.10 MC groups are 1, 5)
vp3300 = False
if result and not isNEO2:
    # Docklight vbYesNo: OK = Yes, Cancel = No
    vp3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
    DL.SetWindowText("Black", "VP3300 & F/W > v1.10 = " + ("Yes" if vp3300 else "No"))
if isNEO2:
    setup("04-03 set group 80 (NEO2)", "04-03 set group 80 (NEO2)", "04 00")
    setup("04-03 set group 85 (NEO2)", "04-03 set group 85 (NEO2)", "04 00")
else:
    setup("04-03 set group 1", "04-03 set group 1", "04 00")
    setup("04-03 set group 5", "04-03 set group 5", "04 00")

# ---- Default setting
card("02-40 default setting, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_041010_01])

# ---- Set common AID (MC)
setup("04-02 set MC AID - A0000000041010", "04-02 set MC AID - A0000000041010" + sfx, "04 00")
if isNEO2:
    aid2 = "04-02 set MC AID - A0000000042203 (NEO2)"
elif vp3300:
    aid2 = "04-02 set MC AID - A0000000042203 (VP3300)"
else:
    aid2 = "04-02 set MC AID - A0000000042203"
setup("04-02 set MC AID - A0000000042203", aid2, "04 00")

card("02-40 common AID set, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_041010_01])

setup("Set tag DFED48 = 02 (Prefer US Common Debit MasterCard)", "Set tag DFED48 = 02 (Prefer US Common Debit MasterCard)", "04 00")

card("02-40 DFED48 = 02, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_042203])
card("02-40 DFED48 = 02, IIN NOT SAME card", "Click OK --> Tapped MasterCard IIN NOT SAME card", "02-40",
     [RESP_02, TAG84_041010], last=True)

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
