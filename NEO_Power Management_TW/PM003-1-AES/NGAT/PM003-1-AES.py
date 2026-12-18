#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-1-AES - Power management: LLS -> Run with AES DUKPT data encryption on (converted from PM003-1-AES.pts)
# Commands are the TIDs in PM003-1-AES.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Note: the Docklight sequence "02-01" actually sends cmd 02-40 (kept as is).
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


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def precondition():
    # Erase all keys, set DUKPT key encryption type = AES and read it back
    for title, tid, rxname, item in [
            ("Erase All Keys...", "Erase All Keys", "erase key ok", "Erase All Keys"),
            ("Set DUKPT Key Encryption Type...", "1-use AES to encrypt (C7-32)", "set dukpt type", "Set DUKPT Key Encryption Type"),
            ("Get DUKPT Key Encryption Type...", "Get account DUKPT encryption type (C7-33)", "get dukpt type", "Get DUKPT Key Encryption Type")]:
        section(title)
        ok = step(tid, RX[rxname], rxname)
        time.sleep(0.5)
        if not ok:
            setup_fail(item)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, rxname in [
            ("Load Plaintext KPK Component (the 1st)", "load kpk ok"),
            ("Load Plaintext KPK Component (the last)", "load kpk ok"),
            ("Load KPK", "load kpk ok"),
            ("Load DUKPT key (key index 5)", "dukpt ok")]:
        ok = step(tid, RX[rxname], rxname)
        time.sleep(0.5)
        if not ok:
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def not_run_mode(rnd, text, secs):
    # Wait, then "Reader is RUN mode?" -- here the reader must NOT be in RUN mode (Yes fails)
    DL.SetWindowText("Black", text)
    time.sleep(secs)
    if ask_yes("Reader is RUN mode?"):
        DL.SetWindowText("Red", "Reader is still in RUN mode")
        DL.fails = DL.fails + 1
        fail_log.append("[" + rnd + "] " + text + " reader still in RUN mode FAIL, remaining steps skipped")
        return False
    DL.SetWindowText("Green", "Reader is not in RUN mode (expected)")
    return True


# Expected responses (Docklight receive sequences, header and CRC removed)
RX = {
    "erase key ok": "83 00 00 00",
    "set dukpt type": "C7 00 00 00",
    "get dukpt type": "C7 00 00 01 01",
    "load kpk ok": "80 00 00 00",
    "dukpt ok": "81 00 00 00",
    "enc on": "C7 00 00 00",
    "18 00": "18 00 00 00",
    "F0-00 ok resp": "F0 00 00 00",
    "F0-01 ok resp": "F0 00 00 02 05 14",
    "02 23": "02 23 ?? ?? D3 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 FF EE 13 A1 4C 2A 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1 50 47 CB A5 0E A0 98 80 00 82 F6 19 A9 20 8A CB D5 6C 55 CD CB F5 66 F6 6C E1 4F 7A A9 CE CA 6B 02 25 4C 95 63 4F 38 A5 99 5B A3 90 AD 18 16 B4 2F E4 E9 CB 55 6A 28 97 62 2E 4D ED 57 C2 43 42 E3 35 A4 34 7D BB E8 75 9F E9 FD 1C 3C ED F4 79 27 FF EE 14 A1 25 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 3D 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1 30 50 CB 08 F1 98 81 46 E8 D0 07 F9 AA DF C1 D8 C3 4A CA 79 7E 73 69 01 8F 13 CF 71 93 E8 0A C2 EC 89 A9 D1 0E 1D 76 52 DA 3F 3E C6 11 F2 53 19 93 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10",
}

PING = "18-01 Ping"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-1-AES")
result = True

# Ping the reader first (Docklight does not check this response), then wait 3 s
section("18-01 Ping")
DL.SendCommand(PING)
time.sleep(3)

# ---- Pre-condition: AES DUKPT key, data encryption on, PMC status 05 idle / 14 sleep
try:
    result = precondition()
    if result:
        result = loadkey_D()
    if result:
        result = run_steps("Setup", [
            ("chk", "Data Encryption: Enable", "Data Encryption Enable (C7-36)", "enc on"),
            ("chk", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 ok resp"),
            ("wait", 1000, ""),
            ("chk", "F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0-01 ok resp"),
        ])
except Exception as e:
    result = False
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[Setup] Script error: " + str(e))
    DL.fails = DL.fails + 1

# ---- Start test: Activate Transaction (RUN), then standby after 6 s and sleep after 25.5 s
if result:
    rnd = "02-01 / sleep / wake"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % rnd)
    try:
        # The TID timeout (5500 ms) replaces the Docklight pause after sending the command
        section("02-01 Activate Transaction Command")
        DL.SendCommand("02-01")
        data = " ".join(responses())
        if not ask_yes("Reader is RUN mode?"):
            DL.SetWindowText("Red", "[02-01 Activate Transaction Command] reader is not in RUN mode")
            DL.fails = DL.fails + 1
            fail_log.append("[" + rnd + "] 02-01 Activate Transaction Command: reader not in RUN mode FAIL, remaining steps skipped")
            DL.SendCommand("05-01")
            time.sleep(1)
            result = False
        else:
            DL.ShowMessageBox("Card", "Click OK, tap VISA MSD card", 0)
            result, data = wait_card(RX["02 23"], 5000, data)
            if result:
                DL.SetWindowText("Green", "[02 23] received")
            else:
                DL.SetWindowText("Red", "[02 23] not received")
                DL.fails = DL.fails + 1
                fail_log.append("[" + rnd + "] 02-01 Activate Transaction Command (expected 02 23) FAIL, remaining steps skipped")

        if result:
            result = not_run_mode(rnd, "Waiting for 6 sec...", 6)
        if result:
            result = run_steps(rnd, [("chk", "18-01 Ping", PING, "18 00")])
        if result:
            result = not_run_mode(rnd, "Waiting for 25.5 sec...", 25.5)
        if result:
            result = run_steps(rnd, [
                ("none", "18-01 Ping (reader should not answer)", PING, "18 00"),
                ("chk", "18-01 Ping", PING, "18 00"),
            ])
        if result:
            DL.SetWindowText("Green", rnd + ": PASS")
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
