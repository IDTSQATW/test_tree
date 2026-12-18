#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM002-3 - F0-04 sleep timer 3600 sec / 65535 sec (converted from PM002-3.pts)
# The Docklight PM002-3.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM002-3.txt (from PM002-3.ptp).
# Objective: check cmd F0-04 can set the sleep timer to 3600 sec and to 65535 sec.
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM002-3.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
STEPS = [
    ("section", "[Case 1: sleep timer 3600 sec]", "Objective: check cmd F0-04 can set the sleep timer to 3600 sec."),
    ("case", "Case 1: set standby 5 s / sleep 3600 s", "Set the standby timer to 5 s and the sleep timer to 3600 s.\r\nCheck both commands return status OK (F0 00) and F0-05 shows the new values.\r\n(TIDs: F0-04 Set Low Power Consumption 03 = 5 sec / F0-04 Set Low Power Consumption 04 = 3600 sec (NEO3-10573) / F0-05 Get Low Power Consumption Configuration)"),
    ("case", "Case 1: standby after 5 s", "Remove the USB cable and wait 5 s.\r\nCheck the device enters standby."),
    ("case", "Case 1: standby -> RUN after 65 s", "Wait 65 s, then insert the USB cable.\r\nCheck the device goes from standby to RUN mode.\r\n(TID to confirm the reader answers: 18-01 Ping)"),
    ("section", "[Case 2: sleep timer 65535 sec (NSRED reader)]", "Objective: check cmd F0-04 can set the sleep timer to 65535 sec.\r\nUse an NSRED reader."),
    ("case", "Case 2: set standby 5 s / sleep 65535 s", "Set the standby timer to 5 s and the sleep timer to 65535 s.\r\nCheck both commands return status OK (F0 00) and F0-05 shows the new values.\r\n(TIDs: F0-04 Set Low Power Consumption 03 = 5 sec / F0-04 Set Low Power Consumption 04 = 65535 sec (NEO3-10573) / F0-05 Get Low Power Consumption Configuration)"),
    ("case", "Case 2: standby after 5 s", "Wait 5 s.\r\nCheck the device enters standby."),
    ("case", "Case 2: standby -> RUN after overnight", "Wait overnight (note: less than 18 hours), then insert the USB cable.\r\nCheck the device goes from standby to RUN mode.\r\n(TID to confirm the reader answers: 18-01 Ping)"),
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
DL.SetWindowText("Blue", "TEST CASE: PM002-3")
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
