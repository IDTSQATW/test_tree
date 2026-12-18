#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT002 - USA Tech: verify cmd F6 disables attraction (Blue) LEDs (converted from USAT002.pts)
# USA Tech commands are not ViVOtech2 frames, so every TID in USAT002.txt uses
# PROTOCOL:RAWIDG and NGAT sends the bytes exactly as listed. The reader does not
# reply to them; the result comes from the operator's visual check.
import time

CASE = "USAT002"
ASK_AR2 = True   # Docklight first asked "Are you testing AR2.x.x USA Tech functions?"
fail_log = []   # failed items, shown in the final summary

# Test rounds: (label, [(TID, pause after send in s), ...], operator question, answer that passes)
ROUNDS = [
    ("Attraction (BLUE) LEDs off (F6)",
     [
        ("USA Tech F7 (Enable attraction LEDs)", 3),
        ("USA Tech F6 (Disable attraction LEDs)", 3),
     ],
     "Do you see attraction (BLUE) LEDs are presently inactive?", True),
]


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def send(tid, pause):
    # Send one USA Tech command (raw bytes); no reply is expected
    try:
        DL.SendCommand(tid)
    except Exception as e:
        DL.SetWindowText("Black", "(no reply expected) " + str(e))
    DL.SetWindowText("Green", "[" + tid + "] sent")
    time.sleep(pause)


def ask(question):
    # Docklight Yes/No question: OK = Yes, Cancel = No
    return DL.ShowMessageBox("Test Step", question, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: " + CASE)
result = True

if ASK_AR2:
    section("AR2.x.x USA Tech functions")
    if not ask("Are you testing AR2.x.x USA Tech functions?"):
        DL.SetWindowText("Red", "User selected 'No'. It is not for testing USA Tech functions.")
        setup_fail("AR2.x.x USA Tech functions check")
        result = False

if result:
    for i, (label, sends, question, want_yes) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), label))
        ok = False
        try:
            for tid, pause in sends:
                send(tid, pause)
            ok = (ask(question) == want_yes)
            if ok:
                DL.SetWindowText("Green", "[" + label + "] PASS (operator)")
            else:
                DL.SetWindowText("Red", "[" + label + "] FAIL (operator)")
                fail_log.append("[" + label + "] FAIL (operator)")
                DL.fails = DL.fails + 1
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + label + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
        if not ok:
            # Docklight stops at the first failed check
            if i + 1 < len(ROUNDS):
                DL.SetWindowText("Black", "Remaining checks skipped")
            break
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
