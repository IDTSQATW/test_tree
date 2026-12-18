#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VSF-1795 - USB keeps transmitting responses after unplug / replug (converted from VSF-1795.pts)
# Commands are the TIDs in VSF-1795.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Commands that carry the display control ID, and commands sent after a USB reconnect, use SendIOCommand (see send()).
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


# 4-byte ID of the last display control, taken from the "Display Control OK" response
# (Docklight DL_OnReceive: bytes 14..17 of "83 00 00 04 <ID> <CRC>")
control_id = None

# Docklight send sequences with "?? ?? ?? ??" (filled with ControlID): command/subcommand, data after the ID, timeout (ms)
CID_CMDS = {'Get SigCap 83 1A': ('83 1A', '', 5000)}

# Commands sent with SendIOCommand instead of SendCommand: command/subcommand + data, timeout (ms)
IO_CMDS = {'One beep with LED All On': ('01 02 FF 01 FF 01', 3000)}


def grab_control_id(data):
    global control_id
    m = re.search(HDR + " 83 00 00 04 ([0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2} [0-9A-F]{2})", data)
    if m:
        control_id = m.group(1)
        DL.SetWindowText("Black", "Control ID = " + control_id)


def send(tid):
    # Send a TID from the .txt, or a control ID / IO_CMDS command with SendIOCommand; return all responses
    if tid in CID_CMDS:
        cmd, rest, tmo = CID_CMDS[tid]
        cid = control_id if control_id else "00 00 00 00"
        DL.SetWindowText("Black", tid + ": ControlID = " + cid)
        body = cmd + " " + cid
        if rest:
            body += " " + rest
        DL.SendIOCommand("IDG", body, tmo, 1)
    elif tid in IO_CMDS:
        body, tmo = IO_CMDS[tid]
        DL.SendIOCommand("IDG", body, tmo, 1)
    else:
        DL.SendCommand(tid)
    data = " ".join(responses())
    grab_control_id(data)
    return data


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
DL.SetWindowText("Blue", "TEST CASE: VSF-1795")
result = True

# ---- Loop until the operator unplugs the USB cable (Docklight loops until the operator stops the script,
# then the operator sends a beep command by hand). Docklight overwrites every response result in the loop.
DL.ShowMessageBox("Input Event Test", "Please unplug USB cable at the point right after you see 09-00 cmd is sent out during looping. The script stops looping when the reader does not answer any more. Then reattach the USB cable when asked: the script sends a beep command. If the reader beeps along with a responding message this USB test is passed. Otherwise, failed. Please run this test multimple times to make sure no one way communication occurs. Click OK to continue...", 0)

LOOP = [
    # (tid, response name, pattern or None = not checked, pause after)
    ("Clear Display", "generic resp", "56 69 56 4F 74 65 63 68 32 00 ?? ?? ?? ??", 0),
    ("Enable Custom Display Mode", "generic resp", "56 69 56 4F 74 65 63 68 32 00 ?? ?? ?? ??", 0),
    ("Get signature text GC", "generic resp", "56 69 56 4F 74 65 63 68 32 00 ?? ?? ?? ??", 0),
    ("signature capture (83-19) GC", "Display Control OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", 1),
    ("Get SigCap 83 1A", "generic resp", "56 69 56 4F 74 65 63 68 32 00 ?? ?? ?? ??", 0),
    ("Get all variables", None, None, 0.5),
]
count = 0
lost = None
try:
    while lost is None:
        count += 1
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "----- Iteration #%d -----" % count)
        for tid, rname, pattern, pause in LOOP:
            DL.SetWindowText("Black", "--- " + tid)
            try:
                data = send(tid)
            except Exception as e:
                lost = tid + ": " + str(e)
                break
            if rname is None:
                DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")
            elif has(pattern, data):
                DL.SetWindowText("Green", "[" + rname + "] received")
            else:
                DL.SetWindowText("Black", "[" + rname + "] not received")
                if data == "":
                    # No answer at all: the USB cable was unplugged
                    lost = tid + ": no response"
                    break
            time.sleep(pause)
    DL.SetWindowText("Black", "Communication lost at " + lost + ": looping stopped after " + str(count) + " iteration(s)")

    # ---- Reattach USB: the reader must answer a beep command (sent with SendIOCommand, see IO_CMDS)
    STEPS = [
        ("MSG", "Input Event Test", "Reattach the USB cable now. Click OK when it is attached."),
        ("STEP", "One beep with LED All On (after USB reattach)", "One beep with LED All On", "generic positive resp", "56 69 56 4F 74 65 63 68 32 00 ?? 00 ?? ?? ?? ??"),
        ("ASK", "Test Step", "Did the reader beep?", True),
    ]
    result = run_steps(STEPS)
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[VSF-1795] Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False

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
