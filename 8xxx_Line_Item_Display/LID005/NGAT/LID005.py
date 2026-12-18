#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LID005 - Line Item Display: Get Select Item returns each selected list item (converted from LID005.pts)
# Commands are the TIDs in LID005.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Commands that carry the list control ID are sent with SendIOCommand (see send()).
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


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(text, title="Test Step"):
    # Docklight vbYesNo / InputBox(Y/N): OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


# 4-byte ID of the list control, taken from the "Display Control OK" response
# (Docklight DL_OnReceive: bytes 14..17 of "83 00 00 04 <ID> <CRC>")
control_id = None

# Docklight send sequences with "?? ?? ?? ??" (filled with ControlID): command/subcommand, data after the ID
CID_CMDS = {
    'Get Select Item': ('83 15', ''),
    'Line Item 1': ('83 11', '4C 69 6E 65 20 69 74 65 6D 20 64 69 73 70 6C 61 79 20 6C 69 6E 65 20 31 00 6C 69 6E 65 20 30 31 00 00 00 00 01'),
    'Line Item 2': ('83 11', '4C 69 6E 65 20 69 74 65 6D 20 64 69 73 70 6C 61 79 20 6C 69 6E 65 20 32 00 6C 69 6E 65 20 30 32 00'),
    'Line Item 3': ('83 11', '4C 69 6E 65 20 69 74 65 6D 20 64 69 73 70 6C 61 79 20 6C 69 6E 65 20 33 00 6C 69 6E 65 20 30 33 00'),
    'Line Item 4': ('83 11', '4C 69 6E 65 20 69 74 65 6D 20 64 69 73 70 6C 61 79 20 6C 69 6E 65 20 34 00 6C 69 6E 65 20 30 34 00'),
    'Line Item 5': ('83 11', '4C 69 6E 65 20 69 74 65 6D 20 64 69 73 70 6C 61 79 20 6C 69 6E 65 20 35 00 6C 69 6E 65 20 30 35 00'),
}


def grab_control_id(data):
    global control_id
    m = re.search(HDR + " 83 00 00 04 ([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})", data)
    if m:
        control_id = m.group(1)
        DL.SetWindowText("Black", "Control ID = " + control_id)


def send(tid, tmo):
    # Send a TID from the .txt, or a control ID command with SendIOCommand; return all responses
    if tid in CID_CMDS:
        cmd, rest = CID_CMDS[tid]
        cid = control_id if control_id else "00 00 00 00"
        DL.SetWindowText("Black", tid + ": ControlID = " + cid)
        body = cmd + " " + cid
        if rest:
            body += " " + rest
        DL.SendIOCommand("IDG", body, tmo, 1)
    else:
        DL.SendCommand(tid)
    data = " ".join(responses())
    grab_control_id(data)
    return data


def run_steps(steps):
    # Run the Docklight SendSequence / WaitForSequence steps in order; the first failure skips the rest
    #   ("SETUP", label, tid, response name, pattern, timeout)  setup command (Clear / Start Custom Display Mode)
    #   ("STEP", label, tid, response name, pattern, timeout)   test command
    #   ("MSG", title, text)                                    operator message (OK only)
    #   ("ASK", title, question, expected answer Yes?)          operator check (OK = Yes, Cancel = No)
    #   ("PAUSE", seconds)
    for s in steps:
        kind = s[0]
        if kind == "MSG":
            DL.ShowMessageBox(s[1], s[2], 0)
        elif kind == "PAUSE":
            time.sleep(s[1])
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
            label, tid, rname, pattern, tmo = s[1], s[2], s[3], s[4], s[5]
            section(label)
            try:
                ok = has(pattern, send(tid, tmo))
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + label + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                return False
            if ok:
                DL.SetWindowText("Green", "[" + rname + "] received")
            else:
                DL.SetWindowText("Red", "[" + rname + "] not received")
                if kind == "SETUP":
                    setup_fail(label)
                else:
                    DL.SetWindowText("Red", "** FAIL **")
                    DL.fails = DL.fails + 1
                    fail_log.append("[" + label + "] " + rname + " not received, remaining steps skipped")
                return False
            time.sleep(0.5)
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LID005")
result = True
is8600 = ask("Are you testing 8600 and 8800?")
DL.SetWindowText("Black", "8600 / 8800 = " + ("Yes" if is8600 else "No"))

if is8600:
    STEPS = [
        ('SETUP', 'Clear Event Queue', 'Clear Even Queue', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Clear Display', 'Clear Display', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Start Custom Display Mode', 'Start Custom Display Mode', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Clear Display', 'Clear Display', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item Box', 'Line Item Box 4P', 'Display Control OK',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", 3000),
        ('STEP', 'Line Item 1', 'Line Item 1', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item 2', 'Line Item 2', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item 3', 'Line Item 3', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item 4', 'Line Item 4', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item 5', 'Line Item 5', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ("MSG", 'Line select Test', 'Select Line 1 and then hit enter or click on OK'),
        ('STEP', 'Get Select Item (Line 1)', 'Get Select Item', 'Line 1 Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 6C 69 6E 65 20 30 31 00 ?? ??", 3000),
        ("MSG", 'Line select Test', 'Select Line 2 and then hit enter or click on OK'),
        ('STEP', 'Get Select Item (Line 2)', 'Get Select Item', 'Line 2 Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 6C 69 6E 65 20 30 32 00 ?? ??", 3000),
        ("MSG", 'Line select Test', 'Select Line 3 and then hit enter or click on OK'),
        ('STEP', 'Get Select Item (Line 3)', 'Get Select Item', 'Line 3 Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 6C 69 6E 65 20 30 33 00 ?? ??", 3000),
        ("MSG", 'Line select Test', 'Select Line 4 and then hit enter or click on OK'),
        ('STEP', 'Get Select Item (Line 4)', 'Get Select Item', 'Line 4 Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 6C 69 6E 65 20 30 34 00 ?? ??", 3000),
        ("MSG", 'Line select Test', 'Select Line 5 and then hit enter or click on OK'),
        ('STEP', 'Get Select Item (Line 5)', 'Get Select Item', 'Line 5 Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 6C 69 6E 65 20 30 35 00 ?? ??", 3000),
    ]
else:
    # Not 8600 / 8800: the list commands must be rejected (83 0C)
    STEPS = [
        ('SETUP', 'Clear Event Queue', 'Clear Even Queue', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Clear Display', 'Clear Display', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Start Custom Display Mode', 'Start Custom Display Mode', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('SETUP', 'Clear Display', 'Clear Display', 'Stop/Start Response',
         "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 3000),
        ('STEP', 'Line Item Box', 'Line Item Box', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Line Item 1', 'Line Item 1', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Line Item 2', 'Line Item 2', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Line Item 3', 'Line Item 3', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Line Item 4', 'Line Item 4', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Line Item 5', 'Line Item 5', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
        ('STEP', 'Get Select Item', 'Get Select Item', 'Invaild Subcommand',
         "56 69 56 4F 74 65 63 68 32 00 83 0C ##", 3000),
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
