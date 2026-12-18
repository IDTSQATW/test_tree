#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM032 - USB source advertisement (F0-10) / iPad charging (converted from PM032.pts)
# The Docklight PM032.pts has no automated steps: the whole test is a manual procedure
# written as comments. This NGAT script walks the operator through each case:
# OK = PASS, Cancel = FAIL. No command is sent automatically; the commands the
# operator may need are the TIDs in PM032.txt (from PM032.ptp).
import time

fail_log = []   # failed items, shown in the final summary

# Test procedure from PM032.pts: (kind, title, text)
#   section  = header (+ preparation box if text is given)
#   case     = one manual check, operator confirms PASS / FAIL
#   reminder = restore step after the checks
STEPS = [
    ("section", "Test setup", "Internal note: for VP3350, if the first 3 digits of the SN are between 100 and 336, F0-10 returns 0x05 (incorrect parameter).\r\nTest reader: VP3350 type B / F.\r\nTest Apple device: iPad.\r\nTest A/C: adapter with cable (separate)."),
    ("case", "3. F0-10 data 01 (default USB power)", "3. Use F0-10 with data 01: set USB source advertisement as default USB power.\r\n(TID: F0-10 w/ data 01 = Minimum charging capability)\r\n3-1. Replug the female VP3350 USB connector.\r\n3-2. Connect the reader with the Apple device via Lightning-Male or USB-Male.\r\n3-3. CANNOT charge the iPad via the A-C cable with the wall charger. (Can connect with the SDK.)"),
    ("case", "2. F0-10 data 02 (1.5A @ 5V)", "2. Use F0-10 with data 02: set USB source advertisement as 1.5A @ 5V.\r\n(TID: F0-10 w/ data 02 = Maximum charging capability)\r\n2-1. Replug the female VP3350 USB connector.\r\n2-2. Connect the reader with the Apple device via Lightning-Male or USB-Male.\r\n2-3. CAN charge the iPad via the A-C cable with the wall charger. (Can connect with the SDK.)"),
    ("case", "1. F0-10 data 00 (detected automatically)", "1. Use F0-10 with data 00: set USB source advertisement as detected automatically.\r\n(TID: F0-10 w/ data 00 = Dynamic charging capability)\r\n1-1. Replug the female VP3350 USB connector.\r\n1-2. Connect the reader with the Apple device via Lightning-Male or USB-Male.\r\n1-3. CANNOT charge the iPad via the A-C cable with the wall charger. (Can connect with the SDK.)"),
    ("reminder", "Change back to the default value\r\n(TID: F0-11 Get Charging Capability Configuration to check)", ""),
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
DL.SetWindowText("Blue", "TEST CASE: PM032")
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
