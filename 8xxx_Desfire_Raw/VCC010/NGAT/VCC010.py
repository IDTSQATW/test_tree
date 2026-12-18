#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VCC010 - ViVOcomm / DESFire raw data test (converted from VCC010.pts)
# Enable BC, Burst Mode Off, Poll On Demand, ViVOcomm write 250 bytes (02-04) and read back
# Commands are the TIDs in VCC010.txt (NGAT adds the ViVOtech2 header, length and CRC;
# PROTOCOL:RAWIDG entries are sent byte-for-byte).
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
SEEN = []       # every response received so far (Docklight never resets its receive counter for a polled response)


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


def send(tid):
    # Send a TID and return its responses joined as one string
    DL.SendCommand(tid)
    rsp = responses()
    SEEN.extend(rsp)
    return " ".join(rsp)


def poll(pattern, tmo_ms):
    # Data that arrives without a new command: poll DL.GetResponse() until the pattern is seen
    # or the Docklight WaitForSequence timeout expires
    data = " ".join(SEEN)
    t_end = time.time() + tmo_ms / 1000.0
    ok = has(pattern, data)
    while not ok and time.time() <= t_end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            r = " ".join(str(r).upper().split())
            DL.SetWindowText("Black", "RX: " + r)
            SEEN.append(r)
            data = data + " " + r
            ok = has(pattern, data)
            if ok:
                break
        time.sleep(0.2)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def run_setup(ops):
    # Setup commands before the test round; the first failing command skips the rest of the test.
    #   ("pause", seconds)
    #   ("cmd", tid, expected response name in RX, or None = response not checked)
    try:
        for st in ops:
            if st[0] == "pause":
                time.sleep(st[1])
                continue
            section(st[1])
            data = send(st[1])
            if st[2] is None:
                DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
            elif has(RX[st[2]], data):
                DL.SetWindowText("Green", "[" + st[2] + "] received")
            else:
                DL.SetWindowText("Red", "[" + st[2] + "] not received")
                setup_fail(st[1])
                return False
            time.sleep(0.1)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Setup] Script error: " + str(e))
        DL.fails = DL.fails + 1
        return False
    return True


def run_steps(i, n, title, steps):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("box", title, text)     operator message box (OK only)
    #   ("cmd", tid, expected response name in RX, or None = response not checked)
    #   ("poll", expected response name in RX, timeout ms)   response that comes without a command
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
                continue
            if st[0] == "box":
                DL.ShowMessageBox(st[1], st[2], 0)
                continue
            if st[0] == "poll":
                DL.SetWindowText("Black", "--- Wait for " + st[1] + " (no command sent)")
                if poll(RX[st[1]], st[2]):
                    DL.SetWindowText("Green", "[" + st[1] + "] received")
                else:
                    DL.SetWindowText("Red", "[" + st[1] + "] not received")
                    fail_log.append("[" + title + "] " + st[1] + " FAIL")
                    ok = False
            else:
                DL.SetWindowText("Black", "--- " + st[1])
                data = send(st[1])
                if st[2] is None:
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                elif has(RX[st[2]], data):
                    DL.SetWindowText("Green", "[" + st[2] + "] received")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] not received")
                    fail_log.append("[" + title + "] " + st[1] + ": " + st[2] + " FAIL")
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

# Expected responses (Docklight receive sequences from VCC010.ptp)
RX = {
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Raw Date Write Response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 00 89 8F",
    "Read Response 250 Bytes": "56 69 56 4F 74 65 63 68 32 00 02 25 00 FA 56 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 DA FF DA FA FA DF DF DF AD FD FD FD FA DF DF DF DF DA FD AF DF DF DA FA FD AF DF DA FD AF AD FD AF DA FD AF DF DF DF AF AF DA FD AF DF DA FD FD AF DA FD AF DF DF DF AD FD AF DA FA DF DF DA FD AF DA FD AF DF DF DF DF AD FD AF AD FA DF DA FD AF DA FD AF DF DF DF AD FA FD DA FD AF DA FD AF DF DD AF DA FD AF DA FD FD FD FD FD FD FD FD FD FD FD FD FD FD AF DF AD FA DF AD FD AF DF DF DF DF DF DF DF DF DF DF AD FD AF AD FD AF DA FD AF DA FD AF AD FD AF DF DA FD FD FD FD FD FD FD FD FD AF AD FA DF DF AD FA DF DF AD FD AF DF DF DF DF DF DF DF DF DF DA FD AF DA FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD FD DF DF AD FD 01 02 03 04 05 06 3F 73",
}


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VCC010")
result = True

# ---- Setup (Docklight commands before the test round)
SETUP = [
    ("pause", 0.4),
    ("cmd", "Enable BC", "Configuration Change Response"),
    ("pause", 0.4),
    ("cmd", "Burst Mode Off", "Configuration Change Response"),
    ("pause", 0.4),
    ("cmd", "Poll On Demand", "Change Poll Mode Response"),
]
result = run_setup(SETUP)

if result:
    # ---- ViVOcomm write 250, then read back
    STEPS = [
        ("box", "PAL Tests", "Place Desfire Card DES001. Lift card outside RF field and present same card again"),
        ("pause", 0.4),
        ("cmd", "ViVOcomm write 250", "Raw Date Write Response"),
        ("pause", 0.4),
        ("cmd", "Activate transaction", "Read Response 250 Bytes"),
    ]
    result = run_steps(1, 1, "ViVOcomm write 250, then read back", STEPS)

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
