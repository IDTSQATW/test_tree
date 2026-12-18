#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MF000100 - Mifare Classic pass-through test (converted from MF000100.pts)
# Read all 64 blocks of a Mifare 1K card, authenticating each sector (TC# MF0001.00)
# Commands are the TIDs in MF000100.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def run_setup(steps):
    # Setup: send each TID in order and stop at the first failure.
    # steps: (TID, expected response name in RX or None = response not checked, pause before the command in ms)
    #        or ("BOX", title, text) for an operator message
    for s in steps:
        if s[0] == "BOX":
            DL.ShowMessageBox(s[1], s[2], 0)
            continue
        tid, name, pause = s
        if pause:
            time.sleep(pause / 1000.0)
        section(tid)
        if name is None:
            DL.SendCommand(tid)
            DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")
            time.sleep(0.5)
            continue
        if not step(tid, RX[name], name):
            setup_fail(tid)
            return False
    return True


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


def pt_stop():
    # Docklight sends PT Stop at the end of the test in every case and grades its response
    section("PT Stop")
    try:
        if not step("PT Stop", RX["Pass Through Stop"], "Pass Through Stop"):
            fail_log.append("[PT Stop] PT Stop (Pass Through Stop) FAIL")
            DL.fails = DL.fails + 1
            return False
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[PT Stop] Script error: " + str(e))
        DL.fails = DL.fails + 1
        return False
    return True

# Expected responses (Docklight receive sequences from MF000100.ptp)
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 ## ## ## ## ## ## ##",
    "Read Block OK": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000100")
result = True

DL.ShowMessageBox("Message", "You are about to run TC# MF0001.00.", 0)

# ---- Docklight PT_Start: initialize the reader in pass-through state
SETUP = [
    # (TID, expected response name in RX or None = not checked, pause before the command in ms)
    ("PT Start", "PT command (OK)", 0),
    ("Antenna Enable", "Antenna Enable (OK)", 0),
    ("BOX", "Test step", "Press OK, then tap your card and leave it on landing zone."),
    ("Poll for Token (10 sec)", "Poll for Token (OK)", 0),
    ("Mifare auth - Sector 1", "PT command (OK)", 0),
]
if not run_setup(SETUP):
    result = False
else:
    DL.ShowMessageBox("Test Step", "You are about to read each block on the MiFare card", 0)
    # ---- Read all blocks
    # Docklight For i = 0 to 63 loop: read block i, Multiple Mifare Auth every 4th block
    STEPS = []
    j = 1
    for blk in range(64):
        STEPS.append(("Read Block %03d" % blk, "Read Block OK", 0))
        if blk % 4 == 3:
            # Authenticate the next sector (blocks 5, 9, ..., 61) after every 4th read; stop after block 63
            j = j + 4
            if j == 65:
                break
            STEPS.append(("Multiple Mifare Auth %03d" % j, "PT command (OK)", 0))
    if not run_round(1, 1, "Read all blocks", STEPS):
        result = False

if not pt_stop():
    result = False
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
