#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT003 - LED check (RF / ICC / MSR / NFC / Button LEDs) via 90-13 in UMFG secure task mode (converted from EVT003.pts)
# Commands are the TIDs in EVT003.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: EVT003")
result = True

# ---- Pre-condition: the reader must be master reset first
section("Master reset check")
resetDone = ask("Test step", "If Reader already do master reset?")
if not resetDone:
    DL.SetWindowText("Red", "Please do master reset first.....")
    setup_fail("Master reset")
    result = False

# Readers without ICC LEDs (e.g. VP6328) skip the 4 ICC LED commands
hasIccLed = ask("Test step", "The reader support ICC LED?")
DL.SetWindowText("Black", "ICC LED = " + ("supported" if hasIccLed else "not supported, ICC LED commands skipped"))

if result:
    section("90-07_UMFG Start Secure Task")
    result = step("UMFG Start Secure Task Control", "90 00")
    if not result:
        setup_fail("90-07 UMFG Start Secure Task")

# ---- Start test: each command is checked by the operator (LEDs)
if result:
    # (TID, operator question)
    ITEMS = [
        ("RF LED 1 ON", "RF LED 1 ON?"),
        ("RF LED 1 OFF", "RF LED 1 OFF?"),
        ("RF LED 2 ON", "RF LED 2 ON"),
        ("RF LED 2 OFF", "RF LED 2 OFF?"),
        ("RF LED 3 ON", "RF LED 3 ON?"),
        ("RF LED 3 OFF", "RF LED 3 OFF?"),
        ("RF LED 4 ON", "RF LED 4 ON?"),
        ("RF LED 4 OFF", "RF LED 4 OFF?"),
        ("ICC LED RED ON GREEN OFF", "ICC LED RED ON?"),
        ("ICC LED RED OFF GREEN ON", "ICC LED GREEN ON?"),
        ("ICC LED Both ON", "ICC LED Both ON = Amber?"),
        ("ICC LED Both OFF", "ICC LED OFF?"),
        ("MSR RED ON GREEN OFF", "MSR LED RED ON?"),
        ("MSR RED OFF GREEN ON", "MSR LED GREEN ON?"),
        ("MSR Both ON", "MSR LED Both ON = Amber?"),
        ("MSR Both OFF", "MSR LED OFF?"),
        ("NFC LED ON", "NFC LED ON?"),
        ("NFC LED OFF", "NFC LED OFF?"),
        ("Button LED ON", "Button LED ON?"),
        ("Button LED OFF", "Button LED OFF?"),
        ("All peripherals-ON", "All pixels and leds on, short beeps 3 times?"),
        ("All peripherals-OFF", "All pixels and leds off?"),
    ]
    if not hasIccLed:
        ITEMS = [it for it in ITEMS if not it[0].startswith("ICC LED")]
    rx = True
    for i, (tid, question) in enumerate(ITEMS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ITEMS), tid))
        try:
            rx = step(tid, "90 00")
            if not rx and i < len(ITEMS) - 1:
                # Docklight only evaluates the 90 00 response of the last command
                DL.SetWindowText("Black", "(response not counted, only the last command's response is checked)")
            if not ask("Test step", question):
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + tid + "] Operator answered No: " + question)
                DL.fails = DL.fails + 1
        except Exception as e:
            rx = True   # already counted as a script error
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + tid + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(0.5)
    if not rx:
        fail_log.append("[" + ITEMS[-1][0] + "] 90 00 FAIL")
        DL.fails = DL.fails + 1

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
