#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM002-4 - F0-04 / F0-05 low power level ID 1~4 (converted from PM002-4.pts)
# The Docklight PM002-4.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM002-4.txt (from PM002-4.ptp).
# Objective: on all models, cmd F0-04 for low power level ID 1~4 returns the correct
# status code (accept or reject) and cmd F0-05 returns the correct data.
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM002-4.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
STEPS = [
    ("section", "[Low power level ID 1~4]", "Run this test on all models.\r\nRead the current configuration first.\r\n(TIDs: 18-01 Ping / F0-05 Get Low Power Consumption Configuration)"),
    ("case", "F0-04 ID 01 status code", "Set low power level ID 01.\r\nCheck the status code is correct for this model (accept or reject).\r\n(TID: F0-04 Set Low Power Consumption 01 = FF)"),
    ("case", "F0-04 ID 02 status code", "Set low power level ID 02.\r\nCheck the status code is correct for this model (accept or reject).\r\n(TID: F0-04 Set Low Power Consumption 02 = FF)"),
    ("case", "F0-04 ID 03 status code", "Set low power level ID 03.\r\nCheck the status code is correct for this model (accept or reject).\r\n(TID: F0-04 Set Low Power Consumption 03 = FF)"),
    ("case", "F0-04 ID 04 status code", "Set low power level ID 04.\r\nCheck the status code is correct for this model (accept or reject).\r\n(TID: F0-04 Set Low Power Consumption 04 = FF)"),
    ("case", "F0-05 data correct", "Read the low power configuration.\r\nCheck F0-05 returns the correct data (the accepted IDs show the new values).\r\n(TID: F0-05 Get Low Power Consumption Configuration)"),
    ("section", "[After testing: default values]", ""),
    ("case", "Default values after 04-09 / 04-0A", "Send cmd 04-09 and cmd 04-0A.\r\nCheck the low power configuration is back to the default values.\r\n(TIDs: 04-09 / 04-0A / F0-05 Get Low Power Consumption Configuration)"),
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
DL.SetWindowText("Blue", "TEST CASE: PM002-4")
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
