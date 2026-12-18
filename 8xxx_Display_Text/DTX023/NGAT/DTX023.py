#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DTX023 - Display Text (83-03) with clear screen clears the paragraph (VSF-1856) (converted from DTX023.pts)
# Commands are the TIDs in DTX023.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: DTX023")
result = True

# ---- Clear the display and begin custom mode
if result:
    section('Clear display')
    result = step('Clear display', '56 69 56 4F 74 65 63 68 32 00 83 ?? ?? ??', 'common 83-xx resp')
    if not result:
        setup_fail('Clear display')
if result:
    section('Begin custom mode')
    result = step('Begin custom mode', '56 69 56 4F 74 65 63 68 32 00 83 ?? ?? ??', 'common 83-xx resp')
    if not result:
        setup_fail('Begin custom mode')

# ---- Text display with clear screen enabled clears the screen as Clear Display does (VSF-1856)
if result:
    STEPS = [
        ('pause', 1),
        ('cmd', 'Auto service authorzation text', [('common 83-28 resp sts=00', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
        ('pause', 1),
        ('cmd', 'Display paragraph at xy in specified area (multi pages) font 2 up', [('common 83-28 resp sts=00', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
        ('ask', 'Do you see a text title and a paragraph displayed? ', 'Title and paragraph displayed', True),
        ('pause', 1),
        ('cmd', 'Auto service authorzation text', [('common 83-28 resp sts=00', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
        ('ask', 'Do you only see the same text title displayed? ', 'Only the title displayed', True),
        ('pause', 1),
        ('cmd', 'Display paragraph at xy in specified area (multi pages) font 2 up', [('common 83-28 resp sts=00', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'check'),
        ('ask', 'Do you see the same text title and the same paragraph displayed? ', 'Same title and paragraph displayed', True),
    ]
    result = run_steps(1, 1, 'Text with clear screen, then paragraph', STEPS)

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
