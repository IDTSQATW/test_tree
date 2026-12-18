#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM010 - do not go to LLS and power off under Auto-poll (converted from PM010.pts)
# Objective: to verify new F/W (NEO v1.01.014.00A) design "8. Add do not go to LLS and power off under Auto-poll"
# Commands are the TIDs in PM010.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    DL.SendCommand(tid)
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
DL.SendCommand("18-01 Ping")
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
            DL.SendCommand(cmd)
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

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
