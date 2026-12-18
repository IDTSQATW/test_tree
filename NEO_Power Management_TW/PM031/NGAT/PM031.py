#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM031 - to verify lightning male (converted from PM031.pts)
# The Docklight PM031.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM031.txt (from PM031.ptp).
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM031.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
#   reminder = restore step after the checks
STEPS = [
    ("section", "[LPCD OFF]", ""),
    ("case", "Standby: never sleeps (default)", "Under Standby mode, the reader never goes to sleep mode (default value)."),
    ("case", "Standby: USB-Female plugged into cable", "Under Standby mode, plug the USB-Female into the cable:\r\nthe reader will enter RUN mode."),
    ("case", "Standby: Lightning plugged into phone", "Under Standby mode, plug the Lightning into the phone:\r\nthe reader will enter RUN mode."),
    ("case", "Standby: IDG command from Lightning", "Under Standby mode, send an IDG command from Lightning:\r\nthe reader will enter RUN mode."),
    ("case", "Standby: ICC card insert", "Under Standby mode, insert an ICC card:\r\nthe reader will enter RUN mode.\r\n(Check with and without connection to the phone.)"),
    ("case", "Standby: (SRED) 24-hour self check", "Under Standby mode, (SRED) 24-hour self check:\r\nthe reader will enter RUN mode.\r\n(Check with and without connection to the phone.)\r\n(TIDs: 25-07 Set 24-hr Self-Check Time / 25-07 Get 24-hr Self-Check Time)"),
    ("reminder", "MUST change back to the default 24-hr Self-Check Time\r\n(TID: 25-07 Set 24-hr Self-Check Time (default))", ""),
    ("case", "Standby mode timer = 0 sec", "Change Standby mode timer = 0 sec: the timer can work.\r\n(Check with and without connection to the phone.)"),
    ("reminder", "Change back to the default Standby mode timer", ""),
    ("section", "[LPCD ON]", "Lightning-Male connects with the mobile phone first."),
    ("case", "LPCD ON: USB-Female w/o A/C cable", "USB-Female without A/C cable:\r\nunder Standby mode, AT command, the reader will enter RUN mode,\r\n(wait over 5 sec) it can read MSR / CL / CT card."),
    ("case", "LPCD ON: USB-Female w/ A/C cable", "USB-Female with A/C cable:\r\nalways under RUN mode, AT command,\r\n(wait over 5 sec) the reader can read MSR / CL / CT card."),
    ("reminder", "Change back to the default LPCD value\r\n(TID: F0-12 disable LPCD mode / F0-13 Check LPCD value)", ""),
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
DL.SetWindowText("Blue", "TEST CASE: PM031")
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
