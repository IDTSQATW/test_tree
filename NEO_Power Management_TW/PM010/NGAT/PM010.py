#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM010 - do not go to LLS and power off under Auto-poll (converted from PM010.pts)
# Objective: to verify new F/W (NEO v1.01.014.00A) design "8. Add do not go to LLS and power off under Auto-poll"
# Commands are the TIDs in PM010.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM010.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 2000),
    "F0-00 Set PMC Status (05 idle/ 14 sleep)": ("IDG", "F0 00 05 14", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "Burst Mode Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "03-40": ("IDG", "03 40", 3000),
    "03-00": ("IDG", "03 00", 3000),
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


# MSR track data of the ViVOtech test card (track 1 and track 2)
TRK1 = "39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30"
TRK2 = "25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM010")
result = True

# Ping first (Docklight does not check the response)
section("18-01 Ping")
exchange("18-01 Ping")
time.sleep(1)

# ---- Pre-condition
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

# ---- Start test: tap the ViVOtech test card, then get the transaction result with 03-40 and 03-00
if result:
    ROUNDS = [
        ("03-40", "03 00 ?? ?? 01 FF EE 13 " + TRK1 + " FF EE 14 " + TRK2),   # 03-00 ok resp new
        ("03-00", "03 00 ?? ?? " + TRK1 + " " + TRK2),                       # 03-00 ok resp old
    ]
    for i, (cmd, card) in enumerate(ROUNDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] Get Transaction Result (%s) ====================" % (i + 1, len(ROUNDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Tap ViVOtech test card on reader, then click OK", 0)
            exchange(cmd)
            data = " ".join(responses())
            CHECKS = [
                ("Card data", HDR + " " + card),
                ("9F39", "9F 39 01 91"),
                ("FFEE01", "FF EE 01 ?? DF 30 01 00"),
                ("DFEE26", "DF EE 26 01 01"),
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
        time.sleep(0.5)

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
