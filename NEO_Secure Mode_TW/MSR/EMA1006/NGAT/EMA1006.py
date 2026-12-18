#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1006 - JIRA VENDI-346: after an activate transaction command and an abnormal (failed) swipe,
#           the reader must still read a contactless card (converted from EMA1006.pts)
# NOTE (from .pts): CCW said that behavior may be correct since the reader enters the MSR process,
#           but the impact is that the reader cannot read the CL card anymore even if AT is resent.
# Commands are the TIDs in EMA1006.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    time.sleep(1)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA1006")
result = True

# ---- Poll on demand
section("Poll on demand")
result = step("Poll on Demand", "01 00 00 00", "01 00")
if not result:
    setup_fail("Poll on Demand")

# ---- Start test
if result:
    CARD_CMDS = ["02-40"]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] Activate Transaction >>> %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        missing = []
        try:
            # Abnormal (failed) swipe. Docklight sent the command first and then showed
            # "Swipe combo_MSR+CL card via abnormal method (Failed) --> Click OK";
            # NGAT waits for the response in SendCommand, so the prompt comes first.
            DL.ShowMessageBox("Card", "Click OK --> Swipe combo_MSR+CL card via abnormal method (Failed)", 0)
            if not step(cmd, "02 00"):
                # No 02 00: the 02-40 is still running in the reader, tap the CL card
                # and read its late response without resending (as Docklight does)
                DL.ShowMessageBox("Card", "Click OK --> Tap combo_MSR+CL card", 0)
                DL.OpenDevice()
                time.sleep(5)
                data = DL.GetResponse()
                data = " ".join(str(data if data is not None else "").upper().split())
                if has(HDR + " 02 23 ?? ??", data):
                    DL.SetWindowText("Green", "[02 23] received")
                else:
                    DL.SetWindowText("Red", "[02 23] not received")
                    missing.append("02 23 (tap after failed swipe, no resend)")
                time.sleep(1)
            else:
                # 02 00 returned: resend 02-40 and tap, then resend 02-40 and swipe
                DL.ShowMessageBox("Card", "Click OK --> Tap combo_MSR+CL card", 0)
                DL.SetWindowText("Blue", "--- Activate Transaction >>> " + cmd)
                if not step(cmd, "02 23 ?? ??", "02 23"):
                    missing.append("02 23 (tap)")
                else:
                    DL.ShowMessageBox("Card", "Click OK --> Swipe combo_MSR+CL card", 0)
                    DL.SetWindowText("Blue", "--- Activate Transaction >>> " + cmd)
                    if not step(cmd, "02 00"):
                        missing.append("02 00 (swipe)")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "02 23 / 02 00: PASS")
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
