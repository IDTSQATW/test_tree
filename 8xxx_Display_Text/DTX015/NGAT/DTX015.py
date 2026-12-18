#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DTX015 - Change Text (83-16) string is gone after leaving custom display mode (converted from DTX015.pts)
# Commands are the TIDs in DTX015.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


control_id = None   # 4-byte ID of the last displayed text (Docklight DL_OnReceive "Display Control OK")
ids = {}            # control IDs kept for later steps


def grab_control_id(data):
    # Keep the control ID from an "83 00 00 04 <ID>" display response
    global control_id
    m = re.search(HDR + " 83 00 00 04 ([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})", data)
    if m:
        control_id = m.group(1)
        DL.SetWindowText("Black", "Control ID = " + control_id)


def send_change(name, data, id_name):
    # 83-16 Change Text. The command data starts with the control ID of the displayed text
    # (Docklight fills the "?? ?? ?? ??" of the .ptp sequence with it), so it is sent with
    # SendIOCommand instead of a fixed TID.
    cid = ids.get(id_name) if id_name else control_id
    if not cid:
        DL.SetWindowText("Red", "No control ID received, 00 00 00 00 is used")
        cid = "00 00 00 00"
    DL.SetWindowText("Black", "--- " + name + " (Control ID = " + cid + ")")
    DL.SendIOCommand("IDG", "83 16 " + cid + " " + data, 3000, 1)


def run_steps(i, n, title, steps):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("cmd", tid, checks, mode)               checks = [(name, pattern), ...]
    #   ("change", name, data, id_name, checks, mode)  83-16 Change Text on the control ID
    #                                            kept as id_name (None = last control ID)
    #   ("save_id", name)                        keep the last control ID as name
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
                if "%(" in text:
                    text = text % ids
                yes = (DL.ShowMessageBox("Test Step", text, 0) == 1)
                if yes == st[3]:
                    DL.SetWindowText("Green", "[" + st[2] + "] PASS (operator)")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] FAIL (operator)")
                    fail_log.append("[" + title + "] " + st[2] + " FAIL (operator)")
                    ok = False
            elif st[0] == "save_id":
                ids[st[1]] = control_id if control_id else "(none)"
                DL.SetWindowText("Black", st[1] + " = " + ids[st[1]])
            else:
                if st[0] == "cmd":
                    DL.SetWindowText("Black", "--- " + st[1])
                    DL.SendCommand(st[1])
                    checks, mode = st[2], st[3]
                else:
                    send_change(st[1], st[2], st[3])
                    checks, mode = st[4], st[5]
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
DL.SetWindowText("Blue", "TEST CASE: DTX015")
result = True

is8100 = ask('Are you testing 8100 Series of readers?')
DL.SetWindowText("Black", '8100 Series reader = ' + ("Yes" if is8100 else "No"))

# ---- Clear Display (its result is overwritten in Docklight), then Enable Custom Display Mode
if result:
    section('Clear Display')
    if not step('Clear Display', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03', 'List Directory OK'):
        DL.SetWindowText("Black", "(not part of the verdict: Docklight overwrites this result)")
if result:
    section('Enable Custom Display Mode')
    result = step('Enable Custom Display Mode', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03', 'List Directory OK')
    if not result:
        setup_fail('Enable Custom Display Mode')
time.sleep(0.4)

# ---- Display word wrap 1 text, then change it with its control ID
if is8100:
    if result:
        STEPS = [
            ('cmd', 'Wordwrap 1', [('Display Control OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'log'),
            ('change', "Change text to 'Hello World!!!'", '48 65 6C 6C 6F 20 57 6F 72 6C 64 21 00', None, [('List Directory OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'log'),
            ('change', "Change text to '!@#$% ^&*()'", '21 40 23 24 25 20 5E 26 2A 28 29 00', None, [('List Directory OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('ask', "This test is specific to the 8100 but can run on all platforms. As long as the charcters are displayed on the 8600 and 8800 the test passes.  On the 8100 Does the LCD display '!@#$% ^&*()'?", "'!@#$% ^&*()' on the 8100 LCD", True),
            ('cmd', 'Disable Custom Display Mode', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
        ]
        result = run_steps(1, 1, 'Change text (8100)', STEPS)
else:
    if result:
        STEPS = [
            ('cmd', 'Wordwrap 1', [('Display Control OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??')], 'log'),
            ('pause', 1.2),
            ('change', "Change text to 'Hello World!!!'", '48 65 6C 6C 6F 20 57 6F 72 6C 64 21 00', None, [('List Directory OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('pause', 1.2),
            ('cmd', 'Disable Custom Display Mode', [('Display CUSTOM MODE OK', '56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03')], 'check'),
            ('ask', "Do you see a previously displayed string is replaced with 'Hello World' and then is gone?", 'String replaced, then gone', True),
        ]
        result = run_steps(1, 1, 'Change text', STEPS)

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
