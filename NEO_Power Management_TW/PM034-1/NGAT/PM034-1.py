#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM034-1 - to verify 24 hr self check can wake up reader (converted from PM034-1.pts)
# The Docklight PM034-1.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM034-1.txt (from PM034-1.ptp).
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM034-1.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
#   reminder = restore step after the checks
STEPS = [
    ("section", "Setup", "SRED reader connects with the mobile phone via Bluetooth first."),
    ("case", "a) 25-07 via Bluetooth", "a) Send command 25-07 via Bluetooth:\r\nthe reader should send the RX first and then reboot. (NEO3-15053)\r\n(25-07 Set 24-hr Self-Check Time: the time bytes are ?? in Docklight, so it is not in the .txt; enter the time yourself.)"),
    ("case", "b) Standby mode: 24 hr self check", "b) Note: change sleep mode to 1 hr. (TID: Sleep = 1 hr)\r\nIn Standby mode: meet the 24 hr self check (reboot), enter RUN mode,\r\nthe reader can reconnect with the SDK."),
    ("case", "c) Sleep mode: 24 hr self check", "c) Note: change sleep mode to 20 sec. (TID: Sleep = 20 sec)\r\nIn Sleep mode: meet the 24 hr self check (reboot), enter RUN mode,\r\nthe reader can reconnect with the SDK."),
    ("reminder", "MUST change back to the default 24-hr Self-Check Time\r\n(TID: 25-07 Set 24-hr Self-Check Time (default))", ""),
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
DL.SetWindowText("Blue", "TEST CASE: PM034-1")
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
