#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC102 - JIRA#GRN-503 no strange data after canceled 02-40 under auto poll (converted from EC102.pts)
# Commands are the TIDs in EC102.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
# JIRA#GRN-503: under auto poll mode the reader must not return strange data after a canceled 02-40 command
DL.SetWindowText("Blue", "TEST CASE: EC102")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

if not isNEO2:
    setup("04-F0", "04-F0", "04 00")
    if result:
        time.sleep(12)

setup("Auto Poll", "Auto Poll", "01 00 00 00")
setup("Burst mode Off", "burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00")

if result:
    DL.ShowMessageBox("Card", "Tap any CL card --> Click OK", 0)
    time.sleep(1)

setup("Burst mode On", "burst mode on (NEO2)" if isNEO2 else "burst mode on", "04 00 00 00")

# ---- 02-40, cancel it with 05-01 after 2 sec, then no data may come for 60 sec
if result:
    title = "02-40 canceled by 05-01, no data for 60 sec"
    rounds[0] += 1
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (rounds[0], TOTAL_ROUNDS, title))
    try:
        DL.SendCommand("02-40")      # TIMEOUT 2000 in EC102.txt = Docklight pause 2000, response not checked
        if step("05-01", "05 00"):
            DL.SetWindowText("Black", "Waiting for 60 sec...")
            DL.OpenDevice()
            time.sleep(62)
            alldata = DL.GetResponse()
            if alldata is not None and str(alldata).strip() != "":
                DL.SetWindowText("Red", str(alldata))
                DL.SetWindowText("Red", "Data received within 60 sec: FAIL")
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] Unexpected data within 60 sec FAIL")
                DL.fails = DL.fails + 1
                result = False
            else:
                DL.SetWindowText("Green", "No data within 60 sec: PASS")
        else:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] 05 00 FAIL")
            DL.fails = DL.fails + 1
            result = False
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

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
