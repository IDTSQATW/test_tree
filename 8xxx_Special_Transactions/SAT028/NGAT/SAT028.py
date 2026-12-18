#!/usr/bin/env python
# -*- coding: utf-8 -*-
# SAT028 - Activate Transaction Event (02-15) without encryption twice: no clearing record tag E1, Wallet card W001 (VSF-1599) (converted from SAT028.pts)
# Commands are the TIDs in SAT028.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def run_steps(i, n, title, steps, box=None):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("box", title, text)                operator message (OK only)
    #   ("cmd", tid, checks[, mode])        checks = [(name, pattern), ...], or None = response not checked
    #                                       mode "check" (default): every pattern must be received
    #                                       mode "ignore": logged only, not part of the verdict (as in Docklight)
    #                                       mode "not": none of the patterns may be received
    #   ("ask", text, label[, pass_on])     operator OK/Cancel question (OK = Yes, Cancel = No);
    #                                       pass_on True (default): Yes = PASS, False: No = PASS
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "box":
                DL.ShowMessageBox(st[1], st[2], 0)
            elif st[0] == "ask":
                pass_on = st[3] if len(st) > 3 else True
                yes = (DL.ShowMessageBox("Test Step", st[1], 0) == 1)
                DL.SetWindowText("Black", "Operator answer: " + ("Yes" if yes else "No"))
                if yes == pass_on:
                    DL.SetWindowText("Green", "[" + st[2] + "] PASS (operator)")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] FAIL (operator)")
                    fail_log.append("[" + title + "] " + st[2] + " FAIL (operator)")
                    ok = False
            else:
                mode = st[3] if len(st) > 3 else "check"
                DL.SetWindowText("Black", "--- " + st[1])
                DL.SendCommand(st[1])
                if st[2] is None:
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                else:
                    data = " ".join(responses())
                    missing = []
                    for name, pat in st[2]:
                        got = has(pat, data)
                        if mode == "ignore":
                            DL.SetWindowText("Green" if got else "Black", "[" + name + "] " + ("received" if got else "not received") + " (not part of the verdict, as in Docklight)")
                        elif mode == "not":
                            if got:
                                DL.SetWindowText("Red", "[" + name + "] received unexpectedly")
                                missing.append(name + " received unexpectedly")
                            else:
                                DL.SetWindowText("Green", "[" + name + "] not received (expected)")
                        elif got:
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
DL.SetWindowText("Blue", "TEST CASE: SAT028")
result = True

# ---- UI EVENT CLEAR
section("UI EVENT CLEAR")
result = step("UI EVENT CLEAR", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "83 Response")
if not result:
    setup_fail("UI EVENT CLEAR")

# ---- [1/2] First tap: correct track data length
if result:
    STEPS = [
        ("cmd", "Activate Transaction Event with Data Encryption (02-15) no encryption", [
            ("Activate 02 Response", "56 69 56 4F 74 65 63 68 32 00 02 00 00 00 89 8F"),
        ]),
        ("box", "Advanced Activate Transaction", "Tap VIVO Wallet Test Card W001 within 10 seconds and then press Ok. "),
        ("cmd", "Get Input Event", [
            ("Input Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 11 00 03 00 06 00 00 00 00 00 00 00 00 00 00 00 00 00 14 6F"),
        ]),
        ("cmd", "Get Transaction Result (03-00)", [
            ("Wallet Response (w/ correct track data length)", "56 69 56 4F 74 65 63 68 32 00 03 00 00 69 39 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 ?? ?? ## ## ## ## ## ## ## ##"),
        ]),
    ]
    result = run_steps(1, 2, "First tap: correct track data length", STEPS)

# ---- [2/2] Second tap: no clearing record tag E1
if result:
    STEPS = [
        ("cmd", "Activate Transaction Event with Data Encryption (02-15) no encryption", [
            ("Activate 02 Response", "56 69 56 4F 74 65 63 68 32 00 02 00 00 00 89 8F"),
        ]),
        ("box", "Advanced Activate Transaction", "Tap VIVO Wallet Test Card W001 again within 10 seconds and then pressOk. "),
        ("cmd", "Get Input Event", [
            ("Input Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 11 00 03 00 06 00 00 00 00 00 00 00 00 00 00 00 00 00 14 6F"),
        ]),
        ("cmd", "Get Transaction Result (03-00)", [
            ("Wallet Response (w/ clearing record tag E1)", "56 69 56 4F 74 65 63 68 32 00 03 00 00 69 39 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00 ## ## ## ## E1 ## ## ## ## ## ##"),
        ], "not"),
    ]
    result = run_steps(2, 2, "Second tap: no clearing record tag E1", STEPS)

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
