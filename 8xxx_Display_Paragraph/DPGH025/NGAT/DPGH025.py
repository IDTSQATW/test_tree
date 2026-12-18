#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DPGH025 - Display Paragraph (83-28) with the maximum number of characters in a specified area (manual check) (converted from DPGH025.pts)
# DPGH025.pts sends no commands: the paragraph is sent by tp.exe from run.bat
# ("tp <port> 3999 30 30 420 220 1 2 3"), then the operator checks the LCD.
# This script is a manual checklist: OK = PASS, Cancel = FAIL. It sends no commands;
# DPGH025.txt holds the SEND sequences of DPGH025.ptp only.
import sys
import time
RetOfStep = True
Result= True

fail_log = []   # failed items, shown in the final summary

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: DPGH025")
result = True

CHECKS = [
    ('Paragraph not in full screen', 'Send the paragraph with tp.exe first (run.bat: tp <port> 3999 30 30 420 220 1 2 3).\r\n\r\nDo you see a paragraph is displayed (not in full screen)?'),
    ('Max characters, page up/down', 'This paragraph display is filled with max number of characters allowed. Touch the arrow bar to turn pages up and down. Can the paragraph be displayed properly?'),
]
for i, (case, text) in enumerate(CHECKS):
    if not result:
        break   # as in Docklight: the next question is only asked after a PASS
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CHECKS), case))
    try:
        if DL.ShowMessageBox("Test Step", text + " (Yes = PASS, No = FAIL)", 0) == 1:
            DL.SetWindowText("Green", "[" + case + "] PASS (operator)")
        else:
            DL.SetWindowText("Red", "[" + case + "] FAIL (operator)")
            fail_log.append("[" + case + "] FAIL (operator)")
            DL.fails = DL.fails + 1
            result = False
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + case + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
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
