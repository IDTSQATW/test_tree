#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AMT007 - Display amounts on line 1 and line 2, then change the last one to $11.22 (83-04, 83-17) (converted from AMT007.pts)
# Commands are the TIDs in AMT007.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    DL.SetWindowText("Black", "--- " + tid)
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


control_id = None   # 4-byte ID of the last displayed amount (Docklight DL_OnReceive "Display Control OK")


def grab_control_id(data):
    # Keep the control ID from an "83 00 00 04 <ID>" display response (the last one wins, as in Docklight)
    global control_id
    for m in re.finditer(HDR + " 83 00 00 04 ([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})", data):
        control_id = m.group(1)
    if control_id:
        DL.SetWindowText("Black", "Control ID = " + control_id)


def send_change(name, data):
    # 83-17 Change Amount Text. The command data starts with the control ID of the displayed amount
    # (Docklight fills the "?? ?? ?? ??" of the .ptp sequence with it), so it is sent with
    # SendIOCommand instead of a fixed TID.
    cid = control_id
    if not cid:
        DL.SetWindowText("Red", "No control ID received, 00 00 00 00 is used")
        cid = "00 00 00 00"
    DL.SetWindowText("Black", "--- " + name + " (Control ID = " + cid + ")")
    DL.SendIOCommand("IDG", "83 17 " + cid + " " + data, 3000, 1)


def run_steps(i, n, title, steps):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("cmd", tid, checks, mode)            checks = [(name, pattern), ...]
    #   ("change", name, data, checks, mode) 83-17 Change Amount Text on the last control ID
    #   ("ask", text, label, want_yes)        operator OK/Cancel question (OK = Yes, Cancel = No),
    #                                         PASS when the answer is Yes (want_yes True) or No (False)
    # mode: "check" = part of the verdict
    #       "log"   = response logged only (Docklight overwrites this result with the operator answer)
    #       "none"  = response not checked (Docklight does not wait for it)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "ask":
                yes = (DL.ShowMessageBox("Test Step", st[1], 0) == 1)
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
                else:
                    send_change(st[1], st[2])
                    checks, mode = st[3], st[4]
                data = " ".join(responses())
                grab_control_id(data)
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
DL.SetWindowText("Blue", "TEST CASE: AMT007")
result = True

if result:
    section('Clear Display')
    result = step('Clear Display', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03', 'Display CUSTOM MODE OK')
    if not result:
        setup_fail('Clear Display')

if result:
    section('Disable Custom Display Mode')
    result = step('Disable Custom Display Mode', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03', 'Display CUSTOM MODE OK')
    if not result:
        setup_fail('Disable Custom Display Mode')

if result:
    STEPS = [
        ('cmd', 'VP8100: Display Amount $55.66 - Line 1', [('Display Control OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'none'),
        ('cmd', 'VP8100: Display Amount $77.88 - Line 2', [('Display Control OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'log'),
        ('pause', 5),
        ('change', 'VP8100: Change Amount - Line 1 - Part 1', '24 00 31 31 2E 32 32 00', [('Display Control OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'log'),
        ('ask', '<1> For VP8100: Was $77.88 displayed on line 2 then replaced by $11.22 and line one displays $55.66? <2> For VP8800: Was $55.66 displayed on line 1 then replaced by $11.22?', 'Amount replaced by $11.22', True),
    ]
    result = run_steps(1, 1, 'Two amounts, change the last one to $11.22', STEPS)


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
