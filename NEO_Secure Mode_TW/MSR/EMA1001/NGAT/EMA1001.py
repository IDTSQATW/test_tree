#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1001 - Activate Transaction (02-40) works under auto poll mode, MSR swipe (converted from EMA1001.pts)
# Commands are the TIDs in EMA1001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA1001")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Auto poll
section("Auto Poll")
result = step("Auto Poll", "01 00 00 00", "Poll Response")
if not result:
    setup_fail("Auto Poll")

# ---- DF7D
if result:
    tid = "DF7D = 02 (NEO2)" if isNEO2 else "DF7D = 01"
    section(tid)
    result = step(tid, "04 00 00 00")
    if not result:
        setup_fail(tid)

# ---- Start test: swipe the IDT test card with 02-40 (expected data depends on the MSR head)
if result:
    # Docklight asked "How many MSR tracks does the reader support?" (inputbox, 3 or 2)
    hw3 = (DL.ShowMessageBox("", "Does the reader support 3 MSR tracks? (Yes = 3 tracks, No = 2 tracks)", 0) == 1)
    DL.SetWindowText("Black", "MSR tracks = " + ("3" if hw3 else "2"))
    # Expected card data (Docklight receive sequences)
    RESP = {
        "IDT std card resp - HW3":
            HDR + " 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 97 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
        "IDT std card resp - HW3 (NEO2)":
            HDR + " 02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 83 3F 4F 28 6B ?? ?? 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02",
        "IDT std card resp - HW2":
            HDR + " 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 8E 02 88 00 83 1F 4F 28 00 83 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 ?? ??",
        # "IDT std card resp - HW2 (NEO2)" is used by EMA1001.pts but is not defined in EMA1001.ptp
    }
    expname = "IDT std card resp - " + ("HW3" if hw3 else "HW2") + (" (NEO2)" if isNEO2 else "")
    CARD_CMDS = ["Activate Transaction"]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Click OK --> Swipe IDT test card", 0)
            DL.SendCommand(cmd)
            data = " ".join(responses())
            if expname not in RESP:
                missing = [expname + " (not defined in the Docklight project)"]
            elif not has(RESP[expname], data):
                missing = [expname]
            else:
                missing = []
            for name in missing:
                DL.SetWindowText("Red", name + ": FAIL")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", expname + ": PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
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
