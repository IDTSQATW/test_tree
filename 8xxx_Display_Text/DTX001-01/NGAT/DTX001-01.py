#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DTX001-01 - Display Text (83-03) in fonts 01 to 18 (LCD 480x272), VP8800 (converted from DTX001-01.pts)
# Commands are the TIDs in DTX001-01.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def ask(text, title="Test Step"):
    # Docklight vbYesNo box whose answer is used: OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


def run_steps(i, n, title, steps):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("cmd", tid, checks, mode)               checks = [(name, pattern), ...]
    #   ("ask", text, label, want_yes)           operator OK/Cancel question (OK = Yes, Cancel = No),
    #                                            PASS when the answer is Yes (want_yes True) or No (False)
    # mode: "check" = part of the verdict
    #       "log"   = response logged only (Docklight overwrites this result with the next step)
    #       "none"  = response not checked (Docklight does not wait for it)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "ask":
                text = st[1]
                yes = (DL.ShowMessageBox("Test Step", text, 0) == 1)
                if yes == st[3]:
                    DL.SetWindowText("Green", "[" + st[2] + "] PASS (operator)")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] FAIL (operator)")
                    fail_log.append("[" + title + "] " + st[2] + " FAIL (operator)")
                    ok = False
            else:
                if st[0] == "cmd":
                    DL.SetWindowText("Black", "--- " + st[1])
                    DL.SendCommand(st[1])
                    checks, mode = st[2], st[3]
                data = " ".join(responses())
                if mode == "none":
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                else:
                    missing = []
                    for name, pat in checks:
                        if has(pat, data):
                            DL.SetWindowText("Green", "[" + name + "] received")
                        else:
                            DL.SetWindowText("Red", "[" + name + "] not received")
                            missing.append(name)
                    if missing and mode == "check":
                        fail_log.append("[" + title + "] " + st[1] + ": " + ", ".join(missing) + " FAIL")
                        ok = False
                    elif missing:
                        DL.SetWindowText("Black", "(not part of the verdict: Docklight overwrites this result)")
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
DL.SetWindowText("Blue", "TEST CASE: DTX001-01")
result = True

isReader = ask('Are you testing VP8800 reader?')
DL.SetWindowText("Black", 'VP8800 reader = ' + ("Yes" if isReader else "No"))
if isReader:

    # ---- Display text in different fonts, operator checks the LCD
    if result:
        STEPS = [
            ('cmd', 'Clear Display', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Disable Custom Display Mode', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'display text w/ font 1', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 2', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 3', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 4', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 5', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 6', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 7', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 8', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 9', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('ask', "Have you seen text 'vivotech-fontxx' in different fonts (.xx indicates font ID 01 to 09)?", 'Fonts 01 to 09', True),
        ]
        result = run_steps(1, 4, 'Display text page 1: fonts 1 to 9', STEPS)
    if result:
        STEPS = [
            ('cmd', 'Clear Display', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Disable Custom Display Mode', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'display text w/ font 10', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 11', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 12', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 13', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 14', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 15', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 16', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('ask', "Have you seen text 'vivotech-fontxx' in different fonts (.xx indicates font ID 10 to 16)?", 'Fonts 10 to 16', True),
        ]
        result = run_steps(2, 4, 'Display text page 2: fonts 10 to 16', STEPS)
    if result:
        STEPS = [
            ('cmd', 'Clear Display', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Disable Custom Display Mode', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'display text w/ font 17', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('cmd', 'display text w/ font 18', [('display text OK resp', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
            ('ask', "Have you seen text 'vivotech-fontxx (.xx indicates font ID 17 and 18)?", 'Fonts 17 and 18', True),
        ]
        result = run_steps(3, 4, 'Display text page 3: fonts 17 to 18', STEPS)
    if result:
        STEPS = [
            ('cmd', 'Clear Display', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Reset to Initial State', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
        ]
        result = run_steps(4, 4, 'Test house keeping', STEPS)
else:
    DL.SetWindowText("Black", 'This test case is for 8800 only (Skipped)')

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
