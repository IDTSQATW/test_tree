#!/usr/bin/env python
# -*- coding: utf-8 -*-
# CKB002 - Check Box (83-18) (converted from CKB002.pts)
# Commands are the TIDs in CKB002.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


def responses():
    # All responses received for the last command, as "XX XX ..." strings
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or str(r).strip() == "":
            break
        out.append(" ".join(str(r).upper().split()))
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = "(?:^| )"
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label):
    # Send a TID and check the response contains the expected data (Docklight receive sequence)
    DL.SendCommand(tid)
    data = " ".join(responses())
    pats = expect if isinstance(expect, list) else [expect]
    ok = True
    for p in pats:
        if not has(p, data):
            ok = False
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def ask(question):
    # Docklight Yes/No box whose answer is used: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", question, 0) == 1


def step_fail(tid, label):
    DL.fails = DL.fails + 1
    fail_log.append("[" + tid + "] " + label + " not received, remaining steps skipped")


def run_chain(steps):
    # Run the steps in order and stop at the first failure (Docklight "If result <> 0 Then" chain)
    for s in steps:
        if s[0] == "ASK":
            # Operator confirmation (Docklight InputBox Y/N)
            if not ask(s[1]):
                DL.SetWindowText("Red", s[1] + " -> No: FAIL")
                DL.fails = DL.fails + 1
                fail_log.append("[" + s[1] + "] FAIL (operator)")
                return False
            DL.SetWindowText("Green", s[1] + " -> Yes")
        elif s[0] == "MSG":
            # Plain OK box (Docklight VBOKOnly MsgBox)
            DL.ShowMessageBox("", s[1], 0)
        elif s[0] == "PAUSE":
            time.sleep(s[1])
        else:
            tid, label, expect = s
            section(tid)
            if not step(tid, expect, label):
                step_fail(tid, label)
                return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CKB002")
# Verify check boxes with big width / height.
result = True
is8100 = ask("Are you testing 8100?")
DL.SetWindowText("Black", "8100 = " + ("Yes" if is8100 else "No"))

if is8100:
    # 8100: the check box command must be rejected
    STEPS = [
        ("Reset Initial State", "Clear display Response", HDR + " 83 00 00 00"),
        ("Clear display", "Clear display Response", HDR + " 83 00 00 00"),
        ("Check Box 1", "Invalid 8100 Response", HDR + " 83 0C"),
    ]
else:
    STEPS = [
        ("Reset Initial State", "Clear display Response", HDR + " 83 00 00 00"),
        ("Clear display", "Clear display Response", HDR + " 83 00 00 00"),
        ("Check Box Big Width", "Check Box Response", HDR + " 83 00 00 04"),
        ("Check Box Big Height", "Check Box Response", HDR + " 83 00 00 04"),
        ("ASK", "Do you see two boxes with different shapes?"),
        ("Clear display", "Clear display Response", HDR + " 83 00 00 00"),
        ("Check Box Big Width and Height 99", "Check Box Response", HDR + " 83 00 00 04"),
        ("ASK", "Do you see one big box?"),
        ("Clear display", "Clear display Response", HDR + " 83 00 00 00"),
        ("PAUSE", 2),
        ("Check Box Big Width and Height 100", "Check Box Response", HDR + " 83 00 00 04"),
        ("ASK", "Do you see one big box again?"),
    ]
result = run_chain(STEPS)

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
