#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-1 - Power management: LLS -> Run, wake up by Activate Transaction (02-40 / 02-01) and card tap
# (converted from PM003-1.pts)
# Commands are the TIDs in PM003-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Steps marked "none" expect NO answer to 18-01 Ping because the reader should be asleep / off.
# "Reader is RUN mode?" is an operator confirmation: OK = Yes, Cancel = No.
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


def ask_yes(text):
    # Docklight vbYesNo box whose answer is used: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


def wait_card(expect, timeout_ms, data=""):
    # The card data arrives after the Activate Transaction TID has already returned (unsolicited frame).
    # Poll DL.GetResponse() until HDR + expect is seen or the Docklight timeout ends.
    # NOTE: unverified on NGAT -- the DL.GetResponse() pattern is taken from QCM005.py.
    end = time.time() + timeout_ms / 1000.0
    while True:
        if has(HDR + " " + expect, data):
            return True, data
        if time.time() >= end:
            return False, data
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            data = (data + " " + " ".join(str(r).upper().split())).strip()
        time.sleep(0.2)


def activate(rnd, title, tid, rxname):
    # Docklight sub atforcl0240 / atforcl0201: send the Activate Transaction command, wait (TID timeout
    # = Docklight pause), ask if the reader is in RUN mode, then tap the card and check the card data
    time.sleep(0.5)
    section(title)
    DL.SendCommand(tid)
    data = " ".join(responses())
    if not ask_yes("Reader is RUN mode?"):
        DL.SetWindowText("Red", "[" + title + "] reader is not in RUN mode")
        DL.fails = DL.fails + 1
        fail_log.append("[" + rnd + "] " + title + ": reader not in RUN mode FAIL, remaining steps skipped")
        DL.SendCommand("05-01")
        time.sleep(1)
        return False
    DL.ShowMessageBox("Card", "Click OK, tap VISA MSD card", 0)
    ok, data = wait_card(RX[rxname], 5000, data)
    if ok:
        DL.SetWindowText("Green", "[" + rxname + "] received")
    else:
        DL.SetWindowText("Red", "[" + rxname + "] not received")
        DL.fails = DL.fails + 1
        fail_log.append("[" + rnd + "] " + title + " (expected " + rxname + ") FAIL, remaining steps skipped")
    return ok

# Expected responses (Docklight receive sequences, header and CRC removed)
RX = {
    "18 00": "18 00 00 00",
    "F0-00 ok resp": "F0 00 00 00",
    "F0-01 ok resp": "F0 00 00 02 05 14",
    "02-40 resp": "02 23 ?? ?? 11 FF EE 13 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31",
    "02-01 resp": "02 23 ?? ?? 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 00",
}

PING = "18-01 Ping"
# Docklight sub ping(): idle -> standby (ping answers), then sleep (ping does not answer), then wake up
PING_STEPS = [
    ("wait", 7000, "Waiting for 6 sec..."),
    ("chk", "18-01 Ping", PING, "18 00"),
    ("wait", 27000, "Waiting for 25.5 sec..."),
    ("none", "18-01 Ping (reader should not answer)", PING, "18 00"),
    ("chk", "18-01 Ping", PING, "18 00"),
]
ROUNDS = [
    ("02-40 Activate Transaction Command", "02-40", "02-40 resp"),
    ("02-40 Activate Transaction Command", "02-40", "02-40 resp"),
    ("02-01 Activate Transaction Command", "02-01", "02-01 resp"),
    ("02-01 Activate Transaction Command", "02-01", "02-01 resp"),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-1")
result = True

# Ping the reader first (Docklight does not check this response), then wait 3 s
section("18-01 Ping")
DL.SendCommand(PING)
time.sleep(3)

# ---- Pre-condition: PMC status 05 idle / 14 sleep
try:
    result = run_steps("Setup", [
        ("chk", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 ok resp"),
        ("wait", 1000, ""),
        ("chk", "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0-01 ok resp"),
    ])
except Exception as e:
    result = False
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[Setup] Script error: " + str(e))
    DL.fails = DL.fails + 1

# ---- Start test: 4 rounds of Activate Transaction + sleep/wake ping checks
for i, (title, tid, rxname) in enumerate(ROUNDS):
    if not result:
        break
    rnd = "%d/%d %s" % (i + 1, len(ROUNDS), tid)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    try:
        time.sleep(6)
        result = activate(rnd, title, tid, rxname)
        if result:
            result = run_steps(rnd, PING_STEPS)
        if result:
            DL.SetWindowText("Green", title + " / sleep / wake: PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + rnd + "] Script error: " + str(e))
        DL.fails = DL.fails + 1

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
