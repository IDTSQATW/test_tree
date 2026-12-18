#!/usr/bin/env python
# -*- coding: utf-8 -*-
# RIS005 - Verify activate a transaction (cmd 02-15) can be canceled by cmd 83-01 (converted from RIS005.pts)
# Commands are the TIDs in RIS005.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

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


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def run_round(i, n, title, tid, checks, box=None, pre_tid=None):
    # One test round: optional operator message box, optional command sent first
    # without a response check, then send the TID and check every expected pattern
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        if pre_tid:
            DL.SetWindowText("Black", "--- " + pre_tid + " (response not checked)")
            DL.SendCommand(pre_tid)
            time.sleep(0.1)
            DL.SetWindowText("Black", "--- " + tid)
        DL.SendCommand(tid)
        data = " ".join(responses())
        missing = []
        for name, pat in checks:
            if has(pat, data):
                DL.SetWindowText("Green", "[" + name + "] received")
            else:
                DL.SetWindowText("Red", "[" + name + "] not received")
                missing.append(name)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            ok = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok


def run_steps(i, n, title, steps, box=None):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("cmd", tid, checks)   checks = [(name, pattern), ...], or None = response not checked
    #   ("ask", text, label)   operator OK/Cancel question: OK = Yes (PASS), Cancel = No (FAIL)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "ask":
                if DL.ShowMessageBox("Test Step", st[1], 0) == 1:
                    DL.SetWindowText("Green", "[" + st[2] + "] PASS (operator)")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] FAIL (operator)")
                    fail_log.append("[" + title + "] " + st[2] + " FAIL (operator)")
                    ok = False
            else:
                DL.SetWindowText("Black", "--- " + st[1])
                DL.SendCommand(st[1])
                if st[2] is None:
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                else:
                    data = " ".join(responses())
                    missing = []
                    for name, pat in st[2]:
                        if has(pat, data):
                            DL.SetWindowText("Green", "[" + name + "] received")
                        else:
                            DL.SetWindowText("Red", "[" + name + "] not received")
                            missing.append(name)
                    if missing:
                        fail_log.append("[" + title + "] " + st[1] + ": " + ", ".join(missing) + " FAIL")
                        ok = False
                time.sleep(0.1)
            if not ok:
                DL.SetWindowText("Red", "** FAIL ** (remaining steps skipped, as in Docklight)")
                DL.fails = DL.fails + 1
                break
        if ok:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RIS005")
result = True

# ---- Reset Initial State (83-01) before the test
# Docklight waits 5000 ms for the first and 3000 ms for the second Reset Initial State response;
# one TID cannot have two timeouts, so the .txt uses 5000 ms
section("Reset Initial State")
result = step("Reset Initial State", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Reset Response")
if not result:
    setup_fail("Reset Initial State")

# ---- Verify activate a transaction (cmd 02-15) can be canceled by cmd 83-01
if result:
    STEPS = [
        ("pause", 2),
        ("cmd", "Activate Transaction Event with Data Encryption (02-15) Track 1", [
            ("Ok resp to cmd 02-xx", "56 69 56 4F 74 65 63 68 32 00 02 00 00 00 89 8F"),
        ]),
        ("ask", "Have you seen 'Please Present Card' on LCD?", "'Please Present Card' on LCD"),
        ("cmd", "Reset Initial State", [
            ("Reset Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03"),
        ]),
        ("ask", "Does the Reader just display Welcome?", "Welcome on LCD"),
    ]
    result = run_steps(1, 1, "Reset Initial State during Activate Transaction Event with Data Encryption (02-15) Track 1", STEPS)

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
