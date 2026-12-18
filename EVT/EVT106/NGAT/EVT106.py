#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT106 - NFC test: ISO14443 A / B card detect and PPSE exchange APDU in pass-through mode (converted from EVT106.pts)
# Commands are the TIDs in EVT106.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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
DL.SetWindowText("Blue", "TEST CASE: EVT106")
result = True

# ---- Pre-condition: pass-through mode on
section("Pass-Through ON")
result = step("Pass-Through ON", "2C 00")
if not result:
    setup_fail("Pass-Through ON")

# ---- Start test: NFC Test + Exchange APDU with an ISO14443 A card, then a B card
if result:
    ROUNDS = [
        # (round name, prompt, expected NFC Test response)
        ("ISO14443 A card", "Click OK --> Tap ISO14443 A card", "2C 00 00 05 07 51 E4 73 05"),
        ("ISO14443 B card", "Click OK --> Tap ISO14443 B card", "2C 00 00 05 02"),
    ]
    APDU_RX = ("2C 00 00 27 6F 23 84 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 A5 11 BF 0C 0E 61 0C"
               " 4F 07 A0 00 00 00 04 10 10 87 01 01 90 00")
    for i, (name, prompt, expect) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), name))
        try:
            failed = []
            section("NFC Test")
            DL.ShowMessageBox("Card", prompt, 0)
            if not step("NFC Test", expect, "NFC Test: " + ("type A" if i == 0 else "type B")):
                DL.SetWindowText("Red", "** FAIL **")
                failed.append("NFC Test")
            section("Exchange APDU")
            if not step("Exchange APDU", APDU_RX, "NFC exchange APDU_rx"):
                DL.SetWindowText("Red", "** FAIL **")
                failed.append("Exchange APDU")
            if failed:
                fail_log.append("[" + name + "] " + ", ".join(failed) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "NFC Test / Exchange APDU: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + name + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)

# ---- Pass-through mode off (always sent, response ignored as in Docklight)
section("Pass-Through OFF")
try:
    step("Pass-Through OFF", "2C 00")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))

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
