#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VSF-1113 - Custom Signature Capture (83-19) boundary check (converted from VSF-1113.pts)
# Commands are the TIDs in VSF-1113.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
    rx = ""
    opt = 0
    for tk in pattern.upper().split() + [""]:
        if tk == "##":
            opt += 1
            continue
        if opt:
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % opt
            opt = 0
        if tk == "":
            break
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def ask(text, title="Test Step"):
    # Docklight vbYesNo / InputBox(Y/N): OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


def send(tid):
    # Send a TID from the .txt and return all responses
    DL.SendCommand(tid)
    return " ".join(responses())


def run_steps(steps):
    # Run the Docklight SendSequence / WaitForSequence steps in order; the first failure skips the rest
    # (as in Docklight, where every step is guarded by "If result <> 0")
    #   ("STEP", label, tid, response name, pattern)  the response must contain the pattern
    #   ("NOT", label, tid, response name, pattern)   the response must NOT contain the pattern
    #   ("LOG", label, tid, response name, pattern)   the response is only logged: Docklight ignores or
    #                                                 overwrites this result (pattern None = not checked)
    #   ("MSG", title, text)                          operator message (OK only)
    #   ("ASK", title, question, expected answer Yes?) operator check (OK = Yes, Cancel = No)
    #   ("PAUSE", seconds)
    #   ("HDR", text)                                 log header (loop iteration)
    for s in steps:
        kind = s[0]
        if kind == "MSG":
            DL.ShowMessageBox(s[1], s[2], 0)
        elif kind == "PAUSE":
            time.sleep(s[1])
        elif kind == "HDR":
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", s[1])
        elif kind == "ASK":
            title, question, want_yes = s[1], s[2], s[3]
            yes = ask(question, title)
            DL.SetWindowText("Black", question + " -> " + ("Yes" if yes else "No"))
            if yes != want_yes:
                DL.SetWindowText("Red", "** FAIL **")
                DL.fails = DL.fails + 1
                fail_log.append("[" + question + "] answered " + ("Yes" if yes else "No") + ", expected " + ("Yes" if want_yes else "No") + " FAIL (operator)")
                return False
            DL.SetWindowText("Green", "Operator check: PASS")
        else:
            label, tid, rname, pattern = s[1], s[2], s[3], s[4]
            section(label)
            try:
                data = send(tid)
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + label + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                return False
            if kind == "LOG":
                if pattern is None:
                    DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")
                elif has(pattern, data):
                    DL.SetWindowText("Green", "[" + rname + "] received")
                else:
                    DL.SetWindowText("Black", "[" + rname + "] not received (not part of the verdict, as in Docklight)")
            elif kind == "NOT":
                if has(pattern, data):
                    DL.SetWindowText("Red", "[" + rname + "] received (not expected)")
                    DL.SetWindowText("Red", "** FAIL **")
                    DL.fails = DL.fails + 1
                    fail_log.append("[" + label + "] " + rname + " received (not expected), remaining steps skipped")
                    return False
                DL.SetWindowText("Green", "[" + rname + "] not received (as expected)")
            else:
                if has(pattern, data):
                    DL.SetWindowText("Green", "[" + rname + "] received")
                else:
                    DL.SetWindowText("Red", "[" + rname + "] not received")
                    DL.SetWindowText("Red", "** FAIL **")
                    DL.fails = DL.fails + 1
                    fail_log.append("[" + label + "] " + rname + " not received, remaining steps skipped")
                    return False
            time.sleep(0.5)
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VSF-1113")
result = True

# ---- Custom Signature Capture (83-19) boundary check: fits, one pixel too wide, one pixel too tall
STEPS = [
    ("STEP", "Clear Display", "Clear Display", "General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
    ("STEP", "Clear Display", "Clear Display", "General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
    ("STEP", "Signature Capture Fits", "Signature Capture Fits", "Generic Response", "56 69 56 4F 74 65 63 68 32 00 83 00 ##"),
    ("STEP", "Clear Display", "Clear Display", "General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
    ("STEP", "Signature Capture one pixel too wide", "Signature Capture one pixel too wide", "Signature Error Response", "56 69 56 4F 74 65 63 68 32 00 83 05 ##"),
    ("STEP", "Clear Display", "Clear Display", "General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
    ("STEP", "Signature Capture one pixel too tall", "Signature Capture one pixel too tall", "Signature Error Response", "56 69 56 4F 74 65 63 68 32 00 83 05 ##"),
    ("STEP", "Reset Initial State", "Reset Initial State", "General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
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
