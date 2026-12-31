#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM010-TDES - do not go to LLS and power off under Auto-poll, data encryption on (TDES DUKPT) (converted from PM010-TDES.pts)
# Objective: to verify new F/W (NEO v1.01.014.00A) design "8. Add do not go to LLS and power off under Auto-poll"
# Commands are the TIDs in PM010-TDES.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM010-TDES.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 3000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Data Encryption Enable (C7-36)": ("IDG", "C7 36 03", 2000),
    "F0-00 Set PMC Status (05 idle/ 14 sleep)": ("IDG", "F0 00 05 14", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "Burst Mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Get Transaction Result": ("IDG", "03 40", 3000),
}

def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


frames = []          # replies of the last command, without display messages
watch = Stopwatch.StartNew()


def add_frame(reply):
    # 61-01 (display message) and 02-63 (contact reader) come before the answer: skip them
    if reply[30:35] not in ("61 01", "02 63"):
        frames.append(reply)


def exchange(tid):
    # Send a TID and keep its reply. True = answered within its TIMEOUT
    del frames[:]
    drain()
    protocol, body, timeout_ms = TID_COMMANDS.get(tid, ("", "", 0))
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
        if ok:
            sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - DL.nSpentTime)
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if not ok:
        return False
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_frame(" ".join(reply.upper().split()))
    while not frames and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms:
        reply = read_frame(100)
        if reply:
            add_frame(reply)
        else:
            time.sleep(0.01)
    return len(frames) > 0


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    exchange(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def precondition():
    # Erase all keys, set DUKPT key encryption type = TDES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00", "erase key ok"):
        setup_fail("Erase All Keys")
        return False
    time.sleep(0.5)
    section("Set DUKPT Key Encryption Type...")
    if not step("0-use TDES to encrypt (C7-32)", "C7 00 00 00", "set dukpt type"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    time.sleep(0.5)
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00", "get dukpt type TDES"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    time.sleep(0.5)
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect, label in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00", "load kpk ok"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00", "load kpk ok"),
            ("Load KPK", "80 00 00 00", "load kpk ok"),
            ("Load DUKPT key (key index 5)", "81 00 00 00", "dukpt ok")]:
        if not step(tid, expect, label):
            setup_fail(tid)
            return False
        time.sleep(0.5)
    DL.SetWindowText("Black", "OK!")
    return True


# Expected 03-00 response (Docklight receive sequence "03-00 ok resp", incl. the encrypted data captured in 2022)
CARD = "03 00 ?? ?? C1 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 FF EE 13 A1 39 2A 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1 40 62 AE 0A D7 CE F9 54 C6 28 4F EF 4E 31 61 1D 56 08 89 E3 0D E7 DC 4B 8C 92 25 AE AE 53 DC E7 FF 50 77 67 B7 99 9A 32 48 54 D0 A8 BF B9 2B 27 DA FF E0 16 0C 0D FB 5E 33 9F 70 F8 7C 88 6E 6E AC FF EE 14 A1 25 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 3D 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1 30 18 39 66 6D 50 B3 74 ED 2A AF A1 98 C8 60 8E 0C 79 13 F7 34 B8 AB 6A AF DE 67 B0 DF AD 9D 1E 38 F5 B3 7E 1F C7 43 BE 69 E9 5E 33 AD 68 89 81 76 9F 35 01 ??"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM010-TDES")
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
exchange("18-01 Ping")
time.sleep(3)

# ---- Pre-condition
result = precondition()
if result:
    result = loadkey_D()

if result:
    section("Data Encryption: Enable")
    result = step("Data Encryption Enable (C7-36)", "C7 00 00 00", "enc on")
    if not result:
        setup_fail("Data Encryption Enable (C7-36)")

if result:
    section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
    result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
    if not result:
        setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")

if result:
    section("Auto Poll")
    result = step("Auto Poll", "01 00 00 00", "Poll Response")
    if not result:
        setup_fail("Auto Poll")

if result:
    # Under Auto-poll the reader must stay in RUN mode (OK = Yes, Cancel = No)
    DL.SetWindowText("Black", "Waiting 25.5 sec...")
    time.sleep(25.5)
    result = (DL.ShowMessageBox("", "Reader is RUN mode?", 0) == 1)
    if not result:
        setup_fail("Reader is RUN mode? (operator answered No)")

if result:
    section("Burst Mode Off")
    result = step("Burst Mode Off", "04 00 00 00", "Set Parameter Response")
    if not result:
        setup_fail("Burst Mode Off")

# ---- Start test: tap the ViVOtech test card, then Get Transaction Result (03-40)
if result:
    cmd = "Get Transaction Result"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % cmd)
    try:
        DL.ShowMessageBox("Card", "Tap ViVOtech test card on reader, then click OK", 0)
        exchange(cmd)
        data = " ".join(responses())
        CHECKS = [
            ("Card data", HDR + " " + CARD),
            ("9F39", "9F 39 01 91"),
            ("FFEE01", "FF EE 01 ?? DF 30 01 00"),
            ("DFEE26", "DF EE 26 01 C1"),
        ]
        missing = [name for name, pat in CHECKS if not has(pat, data)]
        for name in missing:
            DL.SetWindowText("Red", name + " >> ERROR!")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "Card data / 9F39 / FFEE01 / DFEE26: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + cmd + "] Script error: " + str(e))
        DL.fails = DL.fails + 1

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
