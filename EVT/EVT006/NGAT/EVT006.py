#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT006 - NFC check (ISO14443 A / B card detect, exchange APDU, RF off) via 90-13 in UMFG secure task mode (converted from EVT006.pts)
# Commands are the TIDs in EVT006.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def ask(title, text):
    # Docklight vbYesNo question: OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT006")
result = True

# ---- Pre-condition: the reader must be master reset first
section("Master reset check")
resetDone = ask("Test step", "If Reader already do master reset?")
if not resetDone:
    DL.SetWindowText("Red", "Please do master reset first.....")
    setup_fail("Master reset")
    result = False

if result:
    section("90-07_UMFG Start Secure Task")
    result = step("UMFG Start Secure Task Control", "90 00")
    if not result:
        setup_fail("90-07 UMFG Start Secure Task")

# ---- Start test: tap an ISO14443 A card, then an ISO14443 B card
if result:
    # (round label, operator message before the round, [(TID, expected data name, expected data)])
    ROUNDS = []
    for typ, detect in [("A", "90 00 00 05 07 51 E4 73 05 FF 55"), ("B", "90 00 00 05 02")]:
        ROUNDS.append(("ISO14443 " + typ + " card", "Click OK --> Tap ISO14443 " + typ + " card", [
            ("NFC Test", "type " + typ, detect),
            ("Exchange APDU", "NFC exchange APDU_rx",
                "90 00 00 27 6F 23 84 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 A5 11 BF 0C 0E 61 0C 4F 07"
                " A0 00 00 00 04 10 10 87 01 01 90 00 3B F1"),
            ("Turn Off RF", "90 00", "90 00")]))
    for i, (label, msg, checks) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), label))
        try:
            if msg:
                DL.ShowMessageBox("Test step", msg, 0)
            failed = []
            for tid, name, expect in checks:
                DL.SetWindowText("Black", "--- " + tid)
                if not step(tid, expect, name):
                    DL.SetWindowText("Red", "** FAIL **")
                    failed.append(tid + " (" + name + ")")
            if failed:
                fail_log.append("[" + label + "] " + ", ".join(failed) + " FAIL")
                DL.fails = DL.fails + 1
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + label + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)

# ---- Post-condition: stop the UMFG secure task (response ignored, as in Docklight)
if resetDone:
    section("90-07_UMFG Start Secure Task (disable)")
    step("UMFG Start Secure Task Disable", "90 00")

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
