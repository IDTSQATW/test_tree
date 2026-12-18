#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC103-1 - Load Retail MAC Salt via DKI (encryption key), check DFEC48 with DFEC47 = 01 / 00 (converted from EC103-1.pts)
# Commands are the TIDs in EC103-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected DFEC48 (Docklight receive sequence "DFEC48")
DFEC48 = "DF EC 48 10 B9 FF 2D 64 91 6E 42 9A 99 0F E2 41 07 AD 18 B3"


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


def check_dfec48(cmd, expect_present, missing):
    # DFEC47 = 01: DFEC48 must be present; DFEC47 = 00: DFEC48 must NOT be present
    data = " ".join(responses())
    found = has(DFEC48, data)
    if found == expect_present:
        DL.SetWindowText("Green", "[" + cmd + "] Tag DFEC48 " + ("present" if found else "not present") + ": PASS")
        return True
    DL.SetWindowText("Red", "[" + cmd + "] Tag DFEC48 " + ("present" if found else "not present") + ": FAIL")
    missing.append("Tag DFEC48 " + ("missing" if expect_present else "should not be present"))
    return False


def transaction(tid, resp, prompt, expect_dfec48, missing):
    # Send 02-40 / 03-40 after the operator prompt, check the response code and DFEC48
    DL.ShowMessageBox("Card", prompt, 0)
    DL.SetWindowText("Black", "--- " + tid)
    DL.SendCommand(tid)
    if has(HDR + " " + resp, " ".join(responses())):
        DL.SetWindowText("Green", "[" + resp + "] received")
    else:
        DL.SetWindowText("Red", "[" + resp + "] not received")
        missing.append(tid + " resp (" + resp + ")")
        return False
    time.sleep(1)
    return check_dfec48(tid, expect_dfec48, missing)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC103-1")
result = True

# ---- Pre-condition
section("04-F0 (default configuration)")
DL.SendCommand("04-F0")    # Docklight does not check this response
time.sleep(8)

section("Burst mode Off")
result = step("Burst mode Off", "04 00 00 00", "Burst mode Off")
if not result:
    setup_fail("Burst mode Off")

if result:
    section("Loading Retail MAC Salt")
    for tid, expect in [
            ("83-00", "83 00 00 00"),
            ("80-00 1", "80 00 00 00 B9 DF"),
            ("80-00 2", "80 00 00 00 B9 DF"),
            ("80-01", "80 00 00 00 B9 DF"),
            ("81-00", "81 00 00 00 CF 6B"),
            ("80-03 Index 54h", "80 00 00 00 B9 DF"),
            ("81-0A KCV 54h", "81 00 00 03")]:
        result = step(tid, expect, tid)
        if not result:
            setup_fail("Loading Retail MAC Salt: " + tid)
            break

# ---- Start test: DFEC47 = 01 (DFEC48 expected), then DFEC47 = 00 (no DFEC48)
ROUNDS = [("DFEC47 = 01", True), ("DFEC47 = 00", False)]
for i, (cfg, expect_dfec48) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), cfg))
    missing = []
    try:
        ok = step(cfg, "04 00 00 00", cfg)
        if not ok:
            missing.append(cfg)
        if ok:
            ok = step("Poll On Demand", "01 00 00 00 12 53", "Poll on Demand")
            if not ok:
                missing.append("Poll on Demand")
        if ok:
            ok = transaction("02-40", "02 23", "Click OK --> Tap VISA qVSDC card", expect_dfec48, missing)
        if ok:
            ok = step("Auto Poll", "01 00 00 00 12 53", "Auto Poll")
            if not ok:
                missing.append("Auto Poll")
        if ok:
            ok = transaction("03-40", "03 23", "Tap VISA qVSDC card --> Click OK", expect_dfec48, missing)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + cfg + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", "02-40 / 03-40 resp, Tag DFEC48 " + ("present" if expect_dfec48 else "not present") + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + cfg + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

DL.SendCommand("Poll On Demand")
time.sleep(0.3)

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
