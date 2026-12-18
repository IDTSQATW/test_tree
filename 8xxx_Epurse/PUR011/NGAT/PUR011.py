#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PUR011 - E-purse (Mifare value block) pass-through test (converted from PUR011.pts)
# Mifare value block operations on blocks 20h-22h with Key A / BACKUP (EP0006.00, EP0006.01, EP0006.02, EP0006.03)
# Commands are the TIDs in PUR011.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Note: Docklight overwrote "result" at every step and graded only the last one;
# here every checked response counts.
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


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def run_round(i, n, title, steps):
    # One test round: send each TID in order and check its response.
    # steps: (TID, expected response name in RX or None = response not checked, pause before the command in ms)
    # Like Docklight, a failed step does not stop the round.
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        missing = []
        for tid, name, pause in steps:
            if pause:
                time.sleep(pause / 1000.0)
            DL.SetWindowText("Black", "--- " + tid)
            DL.SendCommand(tid)
            if name is None:
                DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")
            elif has(RX[name], " ".join(responses())):
                DL.SetWindowText("Green", "[" + name + "] received")
            else:
                DL.SetWindowText("Red", "[" + name + "] not received")
                missing.append(tid + " (" + name + ")")
            time.sleep(0.5)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            ok = False
        else:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok

# Expected responses (Docklight receive sequences from PUR011.ptp)
RX = {
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Turn On Antenna (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 24 4E 4B 52 AA B0",
    "32 to 34: Read Blocks - Initialize to default (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 6A 55",
    "Read Initialized Blocks (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 87 19 00 00 78 E6 FF FF 87 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 4C D2",
    "32: Read Block - Subtract 2000 from 20H (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 B7 11 00 00 48 EE FF FF B7 11 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 8C 7A",
    "32: Increment with specified Key A (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 EB 19 00 00 14 E6 FF FF EB 19 00 00 00 FF 00 FF B7 1A 00 00 48 E5 FF FF B7 1A 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 63 04",
    "32: Decrement with specified Key A and BACKUP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 5B 18 00 00 A4 E7 FF FF 5B 18 00 00 00 FF 00 FF 88 19 00 00 77 E6 FF FF 88 19 00 00 00 FF 00 FF 7C 42",
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PUR011")
result = True

DL.ShowMessageBox("Test Step", "Please place MiFare Sample card 308-001 on reader", 0)

setup_ok = True

# ---- Initialize the reader in pass-through state (Docklight Initialize_Reader)
SETUP = [
    # (TID, expected response name in RX, pause before the command in ms)
    ("Start PT Mode", "PT Command (OK)", 0),
    ("Turn On Antenna", "Turn On Antenna (OK)", 0),
    ("Poll for Token", "Poll for Token (OK)", 0),
    ("Auth 20h = 32d", "PT Command (OK)", 0),
]
for tid, name, pause in SETUP:
    if pause:
        time.sleep(pause / 1000.0)
    section(tid)
    setup_ok = step(tid, RX[name], name)
    if not setup_ok:
        setup_fail(tid)
        break
result = setup_ok

if setup_ok:
    # ---- EP0006.00
    STEPS = [
        ("32 to 34: Initialize to default", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32 to 34: Read Blocks - Initialize to default (OK)", 200),
        ("32 to 34: Initialize Blocks", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "Read Initialized Blocks (OK)", 200),
        ("32: Subtract 2000 from 20H", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32: Read Block - Subtract 2000 from 20H (OK)", 200),
    ]
    if not run_round(1, 4, "EP0006.00", STEPS):
        result = False
    # ---- EP0006.01
    STEPS = [
        ("32 to 34: Initialize to default", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32 to 34: Read Blocks - Initialize to default (OK)", 200),
        ("32 to 34: Initialize Blocks", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "Read Initialized Blocks (OK)", 200),
        ("32: Increment with specified Key A", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32: Increment with specified Key A (OK)", 200),
    ]
    if not run_round(2, 4, "EP0006.01", STEPS):
        result = False
    # ---- EP0006.02
    STEPS = [
        ("32 to 34: Initialize to default", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32 to 34: Read Blocks - Initialize to default (OK)", 200),
        ("32 to 34: Initialize Blocks", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "Read Initialized Blocks (OK)", 200),
        ("32: Decrement with specified Key A and BACKUP", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32: Decrement with specified Key A and BACKUP (OK)", 200),
    ]
    if not run_round(3, 4, "EP0006.02", STEPS):
        result = False
    # ---- EP0006.03
    STEPS = [
        ("32 to 34: Initialize to default", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "32 to 34: Read Blocks - Initialize to default (OK)", 200),
        ("32 to 34: Initialize Blocks", "PT Command (OK)", 200),
        ("32 to 34: Read Blocks", "Read Initialized Blocks (OK)", 200),
        ("Pass-Through - STOP", "Pass-Through - START and STOP (OK)", 0),
    ]
    if not run_round(4, 4, "EP0006.03", STEPS):
        result = False
    time.sleep(2)
else:
    # Leave pass-through mode (Docklight still sends Pass-Through - STOP at the end of the test)
    try:
        DL.SendCommand("Pass-Through - STOP")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
    time.sleep(2)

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
