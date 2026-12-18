#!/usr/bin/env python
# -*- coding: utf-8 -*-
# SPP002 - Set Property (83-0B) (converted from SPP002.pts)
# Commands are the TIDs in SPP002.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


control_id = None   # 4-byte ID of the last displayed control (Docklight DL_OnReceive "Display Control OK")


def grab_control_id():
    # Keep the control ID from an "83 00 00 04 <ID>" display response
    global control_id
    m = re.search(HDR + " 83 00 00 04 ([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})", " ".join(responses()))
    if m:
        control_id = m.group(1)
        DL.SetWindowText("Black", "Control ID = " + control_id)


def set_property(label, value, expect, name):
    # 83-0B Set Property on the last displayed control. The command data depends on the control ID,
    # so it is sent with SendIOCommand instead of a fixed TID.
    cid = control_id if control_id else "00 00 00 00"
    section(label)
    DL.SetWindowText("Black", "ControlID = " + cid)
    DL.SendIOCommand("IDG", "83 0B " + cid + " " + value, 3000, 1)
    ok = has(expect, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def run_steps(steps):
    # run_chain() plus Set Property steps and control ID capture
    for s in steps:
        if s[0] == "SETPROP":
            label, value, name, expect = s[1:]
            if not set_property(label, value, expect, name):
                step_fail(label, name)
                return False
        else:
            if not run_chain([s]):
                return False
            if s[0] not in ("ASK", "MSG", "PAUSE"):
                grab_control_id()
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SPP002")
# Set Property (83-0B): disable and re-enable the last displayed control, then check the input event of the operator press
result = True
is8600 = ask("Are you testing 8600 and 8800?")
DL.SetWindowText("Black", "8600 / 8800 = " + ("Yes" if is8600 else "No"))

if is8600:
    STEPS = [
        ("Clear Even Queue", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("Clear Display", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("Start Custom Display Mode", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("Get Button Press Yes", "Display Button", HDR + " 83 00 00 04 ?? ?? ?? ??"),
        ("Get Button Press No", "Display Button", HDR + " 83 00 00 04 ?? ?? ?? ??"),
        ("SETPROP", "Set Property Disable", "00 00", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("SETPROP", "Set Property Enable", "00 01", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("MSG", "Press the No button."),
        ("Get Input Event", "No Button Press", HDR + " 83 00 00 29 00 03 00 00 ?? ?? ?? ?? 01 4E 4F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"),
        ("Clear Display", "Stop/Start Response", HDR + " 83 00 00 00"),
    ]
else:
    # Not 8600 / 8800: the display commands must be rejected
    STEPS = [
        ("Start Custom Display Mode", "Stop/Start Response", HDR + " 83 00 00 00"),
        ("Get Button Press Yes", "Error Code", HDR + " 83 0C 00 04"),
        ("Get Button Press No", "Error Code", HDR + " 83 0C 00 04"),
        ("SETPROP", "Set Property Disable", "00 00", "Error Code", HDR + " 83 0C 00 04"),
    ]
result = run_steps(STEPS)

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
