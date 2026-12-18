#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DRF005 - Display Refresh Rate (83-2A/83-2B) 5 s with Clear Content (83-2C): first group replaced by the second (converted from DRF005.pts)
# Commands are the TIDs in DRF005.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    #   ("cmd", tid, checks, mode)     checks = [(name, pattern), ...]
    #   ("msg", text)                  operator instruction (Docklight vbOKOnly box), answer not used
    #   ("ask", text, label, want_yes) operator OK/Cancel question (OK = Yes, Cancel = No),
    #                                  PASS when the answer is Yes (want_yes True) or No (False)
    # mode: "check" = part of the verdict
    #       "none"  = response not checked (Docklight does not wait for it)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "msg":
                DL.ShowMessageBox("Test Step", st[1], 0)
            elif st[0] == "ask":
                yes = (DL.ShowMessageBox("Test Step", st[1], 0) == 1)
                if yes == st[3]:
                    DL.SetWindowText("Green", "[" + st[2] + "] PASS (operator)")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] FAIL (operator)")
                    fail_log.append("[" + title + "] " + st[2] + " FAIL (operator)")
                    ok = False
            else:
                DL.SetWindowText("Black", "--- " + st[1])
                DL.SendCommand(st[1])
                checks, mode = st[2], st[3]
                if mode == "none":
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                else:
                    data = " ".join(responses())
                    missing = []
                    for name, pat in checks:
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
DL.SetWindowText("Blue", "TEST CASE: DRF005")
result = True

is8100 = ask('Are you testing 8100?')
DL.SetWindowText("Black", '8100 reader = ' + ("Yes" if is8100 else "No"))
if is8100:

    # ---- 8100: radio buttons are ignored (83 02)
    if result:
        STEPS = [
            ('cmd', 'Clear display', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Event queue clear', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('cmd', 'Radio button, grouip 1, Bryce', [('Command Ignored', '56 69 56 4F 74 65 63 68 32 00 83 02')], 'check'),
            ('cmd', 'Radio button, grouip 1, Monica', [('Command Ignored', '56 69 56 4F 74 65 63 68 32 00 83 02')], 'check'),
            ('cmd', 'Radio button, grouip 1, Buff', [('Command Ignored', '56 69 56 4F 74 65 63 68 32 00 83 02')], 'check'),
            ('cmd', 'Radio button, grouip 1, Bob', [('Command Ignored', '56 69 56 4F 74 65 63 68 32 00 83 02')], 'check'),
        ]
        result = run_steps(1, 1, '8100: radio buttons ignored', STEPS)
else:

    isAR21 = ask('Are you running AR 2.1 or greater? Verify if the first group of GUI elements gets displayed at the same time and then replaced by the second GUI elements ')
    DL.SetWindowText("Black", 'AR 2.1 or greater = ' + ("Yes" if isAR21 else "No"))
    if isAR21:

        # ---- Set and read back the display refresh rate, paint GUI elements, operator checks the LCD
        if result:
            STEPS = [
                ('cmd', 'Custom mode', None, 'none'),
                ('cmd', 'Clear display', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Get Display Refresh Rate', [('Display Refresh', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Set Display Refresh Rate 5 sec', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Get Display Refresh Rate', [('Get Refresh 5000ms', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 00 13 88 4C D0')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Event queue clear', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Get Text 1', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Get Amount 1', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Input Field', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Check Box 1', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Check Box 2', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Check Box 3', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Clear Content', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button 1', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Button 1', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Button 2', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Button 3', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Clear Content', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Set display Refress rate 200ms', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('ask', 'Did the first group of GUI elements get cleared after the second group is displayed?', 'First group cleared after the second group', True),
                ('pause', 0.1),
                ('cmd', 'Reset Initial State', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ]
            result = run_steps(1, 1, 'Display refresh rate', STEPS)
    else:

        # ---- Radio buttons in two groups, operator selects them, Get Event (83-06) reports the selection
        if result:
            STEPS = [
                ('cmd', 'Custom mode', None, 'none'),
                ('cmd', 'Clear display', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Event queue clear', [('Clear display Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 1, Bryce', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 1, Monica', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 1, Buff', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 1, Bob', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 2, Buy More Memory', [('General Response', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ##')], 'check'),
                ('pause', 0.1),
                ('cmd', 'Radio button, grouip 2, label multiple processors', None, 'none'),
                ('pause', 0.1),
                ('msg', 'Select Monica.'),
                ('cmd', 'Get event', [('Monica Check', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 00 11 ?? ?? 01 48 73 69 65 6E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D 6F 6E 69 63 61 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??')], 'check'),
                ('pause', 0.1),
                ('msg', 'Select Multi Processing.'),
                ('cmd', 'Get event', [('Multi Processing', '56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 00 11 ?? ?? 01 73 69 6C 76 65 72 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 75 6C 74 69 70 6C 65 20 70 72 6F 63 65 73 73 6F 72 73 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??')], 'check'),
            ]
            result = run_steps(1, 1, 'Radio buttons and Get Event', STEPS)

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
