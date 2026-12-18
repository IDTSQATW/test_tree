#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS006-T - Blackboard: load / read hash / delete transact keys with data encryption on (C7-37 = 03) (converted from BTS006-T.pts)
# Commands are the TIDs in BTS006-T.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def send_only(tid):
    # Docklight sends this command without waiting for a specific response
    DL.SendCommand(tid)
    DL.SetWindowText("Black", "[" + tid + "] sent (response not checked)")
    time.sleep(0.3)


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def test_fail(tid, label):
    DL.fails = DL.fails + 1
    fail_log.append("[" + tid + "] " + label + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", "** FAIL **")


def run_tests(steps):
    # Run test steps in order; stop at the first failure (like Docklight)
    for title, tid, expect, label in steps:
        section(title)
        try:
            ok = step(tid, expect, label)
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + tid + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            return False
        if not ok:
            test_fail(tid, (label if label else expect))
            return False
    return True


def precondition():
    # Erase all keys, set DUKPT key encryption type = TDES and read it back
    section("Erase All Keys...")
    if not step("Erase All Key", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("Set DUKPT Key Encryption Type - TDES", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT account key: 2 plaintext KPK components, KPK, then the account key
    section("Loading DUKPT key...")
    for tid, expect, item in [
            ("Load Plan Key 1", "80 00 00 00", "Load Plaintext KPK Component (the 1st)"),
            ("Load Plan Key 2", "80 00 00 00", "Load Plaintext KPK Component (the last)"),
            ("Load KPK", "80 00 00 00", "Load KPK"),
            ("Load Account key", "81 00 00 00", "Load Account key")]:
        if not step(tid, expect):
            setup_fail(item)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


NOHASH = [
    ("(C7-6A) Get BlackBoard Private Key Hash", "(C7-6A) Get BlackBoard Private Key Hash", "C7 4B 00 00", None),
    ("(C7-6A) Get BlackBoard LTPK Hash", "(C7-6A) Get BlackBoard LTPK Hash", "C7 4B 00 00", None),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS006-T")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition: on NEO2 the operator confirms the keys are prepared (OK = Yes, Cancel = No)
readercheck = True
if isNEO2:
    readercheck = (DL.ShowMessageBox("", "Does reader erase keys and reload Admin/ Data (KSN = 629949012C0004600001) keys first?", 0) == 1)

if not readercheck:
    DL.SetWindowText("Red", "Please preset...")
    DL.SetWindowText("Red", "1) Erase keys and reload Admin/ Data (KSN = 629949012C0004600001) keys first.")
    setup_fail("Key preset (operator answered No)")
    result = False

# C7-37 must report data encryption = 03
for title, tid, expect, label in [
        ("C7-37", "C7-37", "C7 00 00 01 03", "C7 37"),
        ("(C7-69) Del BlackBoard Private Key", "(C7-69) Del BlackBoard Private Key", "C7 00 00 00", None),
        ("(C7-69) Del BlackBoard LTPK", "(C7-69) Del BlackBoard LTPK", "C7 00 00 00", None)]:
    if not result:
        break
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)

if result:
    # Docklight sends this without checking the response
    section("(C7-6D) Del Key Block")
    send_only("(C7-6D) Del Key Block")

if result and not isNEO2:
    result = precondition()
    if result:
        result = loadkey_D()

for title, tid, expect in [
        ("Poll on demand", "Poll on demand", "01 00 00 00"),
        ("Burst mode off", "Burst mode off (NEO2)" if isNEO2 else "Burst mode off", "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: no hash -> load KTK private key + card key -> hash -> delete -> no hash
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/3] No key: hash must not be available ====================")
    result = run_tests(NOHASH)

if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [2/3] Load transact keys and read hash ====================")
    result = run_tests([
        ("(C7-6B) Get the next DEK KSN", "(C7-6B) Get the next DEK KSN", "C7 00 00 0A", "C7-6B resp"),
        ("(C7-6C) Set KTK Private Key KSN 01h", "(C7-6C) Set KTK Private Key KSN 01h", "C7 00 00 00", None),
        ("(C7-67) Set Card Key - Take about 15 seconds", "(C7-67) Set Card Key - Take about 15 seconds", "C7 00 00 00", None),
        ("(C7-6A) Get BlackBoard Private Key Hash", "(C7-6A) Get BlackBoard Private Key Hash", "C7 00 00 20", "C7 00 - 20 bytes data"),
        ("(C7-6A) Get BlackBoard LTPK Hash", "(C7-6A) Get BlackBoard LTPK Hash", "C7 00 00 20", "C7 00 - 20 bytes data"),
    ])

if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [3/3] Delete keys: hash must not be available ====================")
    result = run_tests([
        ("(C7-69) Del BlackBoard Private Key", "(C7-69) Del BlackBoard Private Key", "C7 00 00 00", None),
        ("(C7-69) Del BlackBoard LTPK", "(C7-69) Del BlackBoard LTPK", "C7 00 00 00", None),
    ] + NOHASH)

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
