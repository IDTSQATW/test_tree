#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM029-1 - Battery % verification (converted from PM029-1.pts)
# The Docklight PM029-1.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM029-1.txt (from PM029-1.ptp).
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM029-1.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
STEPS = [
    ("section", "[Battery 0%]", ""),
    ("case", "Battery 0%: reader powered off", "Check that when the battery is 0%, the reader was powered off."),
    ("section", "[Battery charging up to 100%]", "Charge the reader from 0% to 100%.\r\n(Confirm with the EE team how long it takes to charge from 0% to 100%.)"),
    ("case", "F0-02 value reasonable until 100%", "The value of cmd F0-02 is reasonable / smooth until 100%.\r\n(TIDs: F0-02 Get Battery Level / F0-02 Get Battery Level = w/ data 00 Coin Battery Voltage Value / F0-02 Get Battery Level = w/ data 01 Li Battery Voltage Value)"),
    ("case", "Battery % LEDs correct until 100%", "The LEDs (indicating battery %) are correct until 100%.\r\n(tag DFED5A B3b0)"),
]
def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def log_text(color, text):
    for line in text.split("\r\n"):
        DL.SetWindowText(color, line)


def manual_case(i, n, title, text):
    # Show the procedure, the operator does it and confirms the result
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    try:
        log_text("Black", text)
        ok = (DL.ShowMessageBox(title, text + "\r\n\r\nClick OK if PASS, Cancel if FAIL", 0) == 1)
        if ok:
            DL.SetWindowText("Green", "[" + title + "] PASS (operator confirmed)")
        else:
            DL.SetWindowText("Red", "[" + title + "] FAIL (operator)")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] FAIL (operator)")
            DL.fails = DL.fails + 1
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM029-1")
DL.SetWindowText("Black", "Manual test: Yes = PASS, No = FAIL")
result = True

total = len([s for s in STEPS if s[0] == "case"])
idx = 0
for kind, title, text in STEPS:
    if kind == "section":
        section(title)
        if text:
            log_text("Black", text)
            DL.ShowMessageBox(title, text, 0)
    elif kind == "case":
        idx = idx + 1
        manual_case(idx, total, title, text)
    else:
        section("Restore")
        log_text("Black", "***** " + title + " *****")
        DL.ShowMessageBox("Restore", title + "\r\n\r\nClick OK when done", 0)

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
