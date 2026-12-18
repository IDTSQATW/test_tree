#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR010 - Manual check (converted from BR010.pts, which only shows a message and sends no commands)
# BR010 is satisfied when BR001 through BR005 PASSED. The operator confirms it: OK = PASS, Cancel = FAIL.
# This script sends no commands; BR010.txt holds one Ping TID only.
import sys
import time
RetOfStep = True
Result= True

fail_log = []   # failed items, shown in the final summary

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR010")
result = True

CHECKS = [
    ("BR010", "!!!!! ATTENTION !!!!!\r\nThis is test case BR010. If you test cases BR001 through BR005 PASSED, then you have satisfied this test case as PASS.  Those test cases alternate between serial and USB communication.\r\nPlease make a note for this test run.\r\n\r\nDid BR001 through BR005 all PASS? (Yes = PASS, No = FAIL)"),
]
for i, (case, text) in enumerate(CHECKS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CHECKS), case))
    try:
        if DL.ShowMessageBox("Test Case BR010", text, 0) == 1:
            DL.SetWindowText("Green", "[" + case + "] PASS (operator)")
        else:
            DL.SetWindowText("Red", "[" + case + "] FAIL (operator)")
            fail_log.append("[" + case + "] FAIL (operator)")
            DL.fails = DL.fails + 1
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + case + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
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
