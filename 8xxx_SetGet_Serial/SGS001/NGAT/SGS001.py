#!/usr/bin/env python
# -*- coding: utf-8 -*-
# SGS001 - Set / Get Serial Number (converted from SGS001.pts)
# Commands are the TIDs in SGS001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: SGS001")
# Set / Get serial number (12-02 / 12-01). The serial number can be set only once:
#  - not set yet (all 00): set it, then read it back
#  - already set: read it back, check that setting it again is rejected (12-0B), read it back again
result = True
ZERO = HDR + " 12 00 00 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
SERIAL = HDR + " 12 00 00 0F 00 00 00 00 00 00 00 00 00 00 01 24 11 00 01"

section("Get Serial Number")
DL.SendCommand("Get Serial Number")
notSet = has(ZERO, " ".join(responses()))
time.sleep(0.5)
if notSet:
    DL.SetWindowText("Green", "[Get Serial Response] received (serial number is all 00)")
    section("Set Serial not 00's, it has not been set before")
    result = step("Set Serial not 00's", HDR + " 12 00 00 00", "Set Serial Response")
    if not result:
        step_fail("Set Serial not 00's", "Set Serial Response")
else:
    DL.SetWindowText("Black", "[Get Serial Response] not received (serial number is not all 00)")
    time.sleep(0.2)
    section("Get Serial Number, It has already been set")
    result = step("Get Serial Number", SERIAL, "Get Serial Response 2")
    if not result:
        step_fail("Get Serial Number", "Get Serial Response 2")
    else:
        time.sleep(0.2)
        section("Set Serial 00's")
        result = step("Set Serial 00's", HDR + " 12 0B 00 00", "All ready set")
        if not result:
            step_fail("Set Serial 00's", "All ready set")

if result:
    section("Get Serial Number")
    result = step("Get Serial Number", SERIAL, "Get Serial Response 2")
    if not result:
        step_fail("Get Serial Number", "Get Serial Response 2")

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
