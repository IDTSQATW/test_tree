#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECA15-0 - NEO Secure Mode, contactless: VISA qVSDC with 02-01 and/or 02-40 for data encryption C7-36 = 00 (AES DUKPT key loaded), 02 and 03 (keys erased), check the EMV tags and DFEE26 (converted from ECA15-0.pts)
# Commands are the TIDs in ECA15-0.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def precondition():
    # Erase all keys, set DUKPT key encryption type = AES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00"),
            ("Load KPK", "80 00 00 00"),
            ("Load DUKPT key (key index 5)", "81 00 00 00")]:
        if not step(tid, expect):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def setup_steps(items):
    # Run (title, TID, expected) setup commands in order; stop at the first failure
    for title, tid, expect in items:
        section(title)
        if not step(tid, expect):
            setup_fail(title)
            return False
    return True


# Expected data in the 02-01/ 02-40 response (Docklight receive sequences)
CHECKS = [
    ("CR",          "E1 ??"),
    ("Tag 50",      "50 0C 56 49 53 41 20 54 45 53 54 20 30 31"),
    ("Tag 57",      "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F"),
    ("Tag 5A",      "5A 08 47 61 73 90 01 01 00 10"),
    ("Tag 82",      "82 02 ?? ??"),
    ("Tag 84",      "84 07 A0 00 00 00 03 10 10"),
    ("Tag 95",      "95 05 00 00 00 00 00"),
    ("Tag 9A",      "9A 03 07 11 21"),
    ("Tag 9C",      "9C 01 00"),
    ("Tag 5F24",    "5F 24 03 ?? ?? ??"),
    ("Tag 5F2A",    "5F 2A 02 08 40"),
    ("Tag 5F2D",    "5F 2D 04 65 73 65 6E"),
    ("Tag 5F34",    "5F 34 01 01"),
    ("Tag 9F02",    "9F 02 06 00 00 00 00 10 00"),
    ("Tag 9F03",    "9F 03 06 00 00 00 00 00 00"),
    ("Tag 9F06",    "9F 06 07 A0 00 00 00 03 10 10"),
    ("Tag 9F09",    "9F 09 02 00 02"),
    ("Tag 9F10",    "9F 10 07 06 01 11 03 90 00 00"),
    ("Tag 9F1A",    "9F 1A 02 08 40"),
    ("Tag 9F21",    "9F 21 03 10 15 ??"),
    ("Tag 9F26",    "9F 26 08 AA BB CC DD EE FF 11 22"),
    ("Tag 9F27",    "9F 27 01 40"),
    ("Tag 9F35",    "9F 35 01 ??"),
    ("Tag 9F36",    "9F 36 02 00 03"),
    ("Tag 9F37",    "9F 37 04 ?? ?? ?? ??"),
    ("Tag 9F39",    "9F 39 01 07"),
    ("Tag 9F5D",    "9F 5D 06 00 00 00 01 00 00"),
    ("Tag 9F66",    "9F 66 04 20 00 40 00"),
    ("Tag 9F6C",    "9F 6C 02 20 00"),
    ("Tag FFEE01",  "EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08"),
]
# DFEE26 / 02-40 response status byte for each data encryption setting (C7-36)
DE_BYTE = {0: "03", 1: "83", 2: "43", 3: "C3"}
MAIN_0201 = HDR + " 02 23 ?? ?? 00 00 01 E1"
MAIN_0240 = HDR + " 02 23 ?? ?? XX E1"   # "XX" = DE_BYTE[de]
DFEE26 = "DF EE 26 01 XX"            # "XX" = DE_BYTE[de]
CR_LABEL = "Clearing Record"


def transaction(cmd, de):
    # Tap VISA qVSDC with 02-01 or 02-40. Returns False if the main response is missing
    # (Docklight then skips everything after it).
    global rnd
    rnd = rnd + 1
    label = cmd + " Activate Transaction (C7-36 = 0%d)" % de
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (rnd, N_ROUNDS, label))
    try:
        DL.ShowMessageBox("Card", "Click OK and then Tap VISA qVSDC", 0)
        DL.SendCommand(cmd)
        data = " ".join(responses())
        if cmd == "02-01":
            main_name, main_pat = "02-01 resp", MAIN_0201
        else:
            main_name, main_pat = "02-40 resp de%d" % de, MAIN_0240.replace("XX", DE_BYTE[de])
        if not has(main_pat, data):
            DL.SetWindowText("Red", "[" + main_name + "] not received")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + label + "] " + main_name + " not received, remaining tests skipped")
            DL.fails = DL.fails + 1
            return False
        DL.SetWindowText("Green", "[" + main_name + "] received")
        checks = CHECKS + [("Tag DFEE26", DFEE26.replace("XX", DE_BYTE[de]))]
        missing = []
        for name, pat in checks:
            if not has(pat, data):
                missing.append(CR_LABEL if name == "CR" else name)
        for name in missing:
            DL.SetWindowText("Red", name + "...FAIL!")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + label + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "Clearing Record / all EMV tags / DFEE26: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + label + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)
    return True


def transactions(de):
    # Docklight: fc = 1 or 3 -> 02-01, fc = 2 or 3 -> 02-40
    ok = True
    if use0201 and ok:
        ok = transaction("02-01", de)
    if use0240 and ok:
        ok = transaction("02-40", de)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECA15-0")
# Docklight input box: "The reader support: 1) 02-01 ONLY 2) 02-40 ONLY 3) 02-01/ 02-40 BOTH"
use0201 = (DL.ShowMessageBox("", "Does the reader support 02-01?", 0) == 1)
use0240 = (DL.ShowMessageBox("", "Does the reader support 02-40?", 0) == 1)
DL.SetWindowText("Black", "02-01: " + ("yes" if use0201 else "no") + ", 02-40: " + ("yes" if use0240 else "no"))
N_ROUNDS = 3 * ((1 if use0201 else 0) + (1 if use0240 else 0))
rnd = 0
result = True

# ---- 04-F0, then pre-condition: erase keys, set DUKPT key type, load the DUKPT key
result = setup_steps([("04-F0", "04-F0", "04 00 00 00")])
time.sleep(7)
if result:
    result = precondition()
if result:
    result = loadkey_D()

# ---- Data encryption off (C7-36 = 00), poll on demand, burst mode off
de = 0
if result:
    result = setup_steps([
        ("Data Encryption: Enable 00", "C7-36 00", "C7 00 00 00"),
        ("Poll on Demand", "Poll On Demand", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00")])

# Docklight vbYesNo box: Yes -> TTQ (VP3300) command, No -> TTQ command
isVP3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
TTQ = "TTQ 20 00 40 00 (VP3300)" if isVP3300 else "TTQ 20 00 40 00"
if result:
    result = setup_steps([("Set TTQ (9F66) = 20 00 40 00", TTQ, "04 00 00 00")])

# ---- Start test: C7-36 = 00
if result:
    result = transactions(de)

# ---- C7-36 = 02 and 03: reload the key, then erase all keys before the tap
for k in (2, 3):
    if not result:
        break
    section("04-F0")
    result = step("04-F0", "04 00 00 00")
    time.sleep(8)
    if not result:
        setup_fail("04-F0 (C7-36 = 0%d)" % k)
        break
    de = k
    result = setup_steps([
        ("Data Encryption: Enable %d" % k, "C7-36 0%d" % k, "C7 00 00 00"),
        ("Poll on Demand", "Poll On Demand", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00"),
        ("Set TTQ (9F66) = 20 00 40 00", TTQ, "04 00 00 00")])
    if result:
        result = precondition()
    if result:
        result = loadkey_D()
    if result:
        result = setup_steps([("Erase All Keys...", "Erase All Keys", "83 00 00 00")])
    if result:
        result = transactions(de)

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
