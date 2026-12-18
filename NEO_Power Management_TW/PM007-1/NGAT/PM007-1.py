#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM007-1 - cmd F0-03 test (converted from PM007-1.pts)
# The Docklight script has NO automated test steps: its test body is only the notes below.
# The F0-03 commands are in PM007-1.txt so they can be sent manually from NGAT:
#   18-01 Ping
#   1. awaken upon MSR or CL card:
#      Enter Low Power Mode (F0-03) sleep(Standby) = 0001
#      Enter Low Power Mode (F0-03) stop(Sleep) = 0101
#   2. awaken upon CT card:
#      Enter Low Power Mode (F0-03) sleep(Standby) = 0000
#      Enter Low Power Mode (F0-03) stop(Sleep) = 0100
import sys
import time
RetOfStep = True
Result= True

fail_log = []   # failed items, shown in the final summary


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM007-1")
result = True

# ---- Notes from the Docklight script (no command is sent, nothing is checked)
section("Notes")
for line in [
        "Check all models which support standby/ sleep modes. (ex. VP3350 type B & C)",
        "Check SRED/ NSRED readers both.",
        "Use SDK to control F0-03, reader USB-Female unplug AC cable.",
        "Note:",
        "Sleep (for NEO 2) aka Standby for NEO 3.",
        "Stop (for NEO 2) aka Sleep for NEO 3."]:
    DL.SetWindowText("Black", line)
DL.SetWindowText("Red", "Manual test: no automated check in this script (same as the Docklight script)")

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
