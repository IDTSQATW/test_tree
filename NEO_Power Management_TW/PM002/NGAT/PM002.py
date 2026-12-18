#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM002 - Power management: Run -> LLS -> Power OFF with cmd F0-00 idle/sleep timers (converted from PM002.pts)
# Commands are the TIDs in PM002.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Steps marked "none" expect NO answer to 18-01 Ping because the reader should be asleep / off.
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
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    # (no extra pause after the step: power-management timing follows the Docklight pauses)
    DL.SendCommand(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def step_none(tid, expect, label=None):
    # Send a TID and check the reader does NOT answer (it should be asleep / powered off)
    DL.SendCommand(tid)
    got = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but no response is expected here")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (expected)")
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def run_steps(phase, steps):
    # Run Docklight steps in order and stop at the first failure (Docklight "If result <> 0 Then")
    #   ("send", tid)                  sent without checking the response (Docklight SendSequence only)
    #   ("wait", ms, text)             Docklight dl.pause (text logged first, if any)
    #   ("chk",  title, tid, rxname)   response RX[rxname] expected
    #   ("none", title, tid, rxname)   NO response expected (Docklight inverts the WaitForSequence result)
    for s in steps:
        kind = s[0]
        if kind == "wait":
            if s[2]:
                DL.SetWindowText("Black", s[2])
            time.sleep(s[1] / 1000.0)
        elif kind == "send":
            DL.SendCommand(s[1])
        else:
            title, tid, rxname = s[1], s[2], s[3]
            section(title)
            if kind == "chk":
                ok = step(tid, RX[rxname], rxname)
                what = "expected " + rxname
            else:
                ok = step_none(tid, RX[rxname], rxname)
                what = "no response expected, got " + rxname
            if not ok:
                DL.fails = DL.fails + 1
                fail_log.append("[" + phase + "] " + title + " (" + what + ") FAIL, remaining steps skipped")
                DL.SetWindowText("Red", "** FAIL **")
                return False
    return True

# Expected responses (Docklight receive sequences, header and CRC removed)
RX = {
    "18 00": "18 00 00 00",
    "F0 00": "F0 00 00 00",
    "F0 00 - 0500": "F0 00 00 02 05 00",
    "F0 00 - 0514": "F0 00 00 02 05 14",
    "F0 00 - 0000": "F0 00 00 02 00 00",
}

PING = "18-01 Ping"
PHASES = [
    ("05 idle/ 00 sleep", [
        ("chk", "F0-00 Set PMC Status (05 idle/ 00 sleep)", "F0-00 Set PMC Status (05 idle/ 00 sleep)", "F0 00"),
        ("wait", 500, ""),
        ("chk", "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 - 0500"),
        ("chk", "18-01 Ping", PING, "18 00"),
        ("wait", 7000, "Waiting for 5.5 sec..."),
        ("none", "18-01 Ping (reader should not answer)", PING, "18 00"),
        ("wait", 3000, ""),
        ("chk", "18-01 Ping", PING, "18 00"),
    ]),
    ("05 idle/ 14 sleep", [
        ("chk", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00"),
        ("wait", 500, ""),
        ("chk", "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 - 0514"),
        ("chk", "18-01 Ping", PING, "18 00"),
        ("wait", 7000, "Waiting for 5.5 sec..."),
        ("chk", "18-01 Ping", PING, "18 00"),
        ("wait", 27000, "Waiting for 25.5 sec..."),
        ("none", "18-01 Ping (reader should not answer)", PING, "18 00"),
        ("wait", 3000, ""),
        ("chk", "18-01 Ping", PING, "18 00"),
    ]),
    ("00 idle/ 00 sleep", [
        ("chk", "F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0 00"),
        ("wait", 500, ""),
        ("chk", "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 - 0000"),
        ("wait", 30000, "Waiting for 30 sec..."),
        ("chk", "18-01 Ping", PING, "18 00"),
    ]),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM002")
result = True

# Ping the reader first (Docklight does not check this response), then wait 3 s
section("18-01 Ping")
DL.SendCommand(PING)
time.sleep(3)

for i, (phase, steps) in enumerate(PHASES):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(PHASES), phase))
    try:
        result = run_steps(phase, steps)
        if result:
            DL.SetWindowText("Green", phase + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + phase + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    if not result:
        break

# Restore the timers (always sent, response not checked, like Docklight)
section("Restore: F0-00 Set PMC Status (05 idle/ 14 sleep)")
try:
    DL.SendCommand("F0-00 Set PMC Status (05 idle/ 14 sleep)")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
time.sleep(1)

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
