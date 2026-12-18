#!/usr/bin/env python
# -*- coding: utf-8 -*-
# GFT003 - Get Full Track (ViVOtech v1 43-17-CD) (converted from GFT003.pts)
# Commands are the TIDs in GFT003.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
V1 = "56 69 56 4F 74 65 63 68 00"   # ViVOtech (v1) protocol header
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
DL.SetWindowText("Blue", "TEST CASE: GFT003")
# Get Full Track is a ViVOtech (v1) protocol frame: sent with PROTOCOL:RAWIDG (full frame incl. CRC)
result = True
WALLET = [V1 + " 41 17 00 03 5F",
               V1 + " 44 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 00 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30"]
STEPS = [
    ("Auto Poll", "Poll Response", HDR + " 01 00 00 00"),
    ("MSG", "Place ViVOwallet card on reader. When ready click on OK"),
    ("Get Full Track Result", "Wallet Response", WALLET),
    ("Get Full Track Result 2", "Second Get Response", V1 + " 41 17 00 00 00"),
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
