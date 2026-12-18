#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MF000450 - Mifare Classic pass-through test (converted from MF000450.pts)
# Multi block reads (trailer blocks skipped), read past block 63 rejected, single read of trailer block 35
# Commands are the TIDs in MF000450.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected responses (Docklight receive sequences from MF000450.ptp)
RX = {
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 ## ## ## ## ## ## ##",
    "MiFare Read 1 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ??",
    "MiFare Read 3 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 ?? ??",
    "MiFare Read 5 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 50 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 ?? ??",
    "MiFare Read 15 Block - Start at Block 0 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 66 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 99 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 12 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 13 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 14 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 16 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 18 ?? ??",
    "MiFare Read next 15 Block - Start at Block 19 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 21 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 22 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 24 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 25 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 26 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 28 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 29 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 32 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 33 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 34 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 37 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 38 AC D1",
    "MiFare Read next 15 Block - Start at Block 39 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 40 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 41 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 42 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 45 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 46 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 48 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 49 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 50 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 52 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 53 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 54 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 57 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 58 68 AD",
    "MiFare Read next 2 Block - Start at Block 59 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 F3 C4",
    "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 30 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 60 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 2E E1",
    "MiFare Read next 2 Block - Start at Block 61 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 20 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 61 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 DB D5",
    "MiFare Read next 1 Block - Start at Block 62 - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 62 D7 CD",
    "MiFare Read next 1 Block - Start at Block 63 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 BC FF FF FF FF FF FF 64 4A",
    "MiFare Read Error Expected - (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 0A ##",
    "MiFare Read next 1 Block - Start at Block 35 (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10 00 00 00 00 00 00 FF 07 80 69 FF FF FF FF FF FF 5C 83",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MF000450")
result = True


if DL.ShowMessageBox("Test Step", "Did you run populate BLOCK script?", 0) != 1:
    DL.ShowMessageBox("Test Msg", "Sorry you cannot run this test until you run the populate BLOCK script with non-Zero ('00') data.", 0)
    DL.fails = DL.fails + 1
    fail_log.append("[Precondition] populate BLOCK script not run (operator)")
    result = False
else:

    # ---- Docklight PT_Start: initialize the reader in pass-through state
    SETUP = [
        # (TID, expected response name in RX or None = not checked, pause before the command in ms)
        ("PT Start", "PT command (OK)", 0),
        ("Antenna Enable", "Antenna Enable (OK)", 0),
        ("Poll for Token (10 sec)", "Poll for Token (OK)", 0),
    ]
    if not run_setup(SETUP):
        result = False
    else:
        # ---- Multi block reads
        STEPS = [
            ("Mifare Auth Sec 1", None, 0),  # Docklight sends this without waiting for a response
            ("MiFare Read 1 Block - Start at Block 0", "MiFare Read 1 Block - Start at Block 0 - (OK)", 0),
            ("MiFare Read 3 Block - Start at Block 0", "MiFare Read 3 Block - Start at Block 0 - (OK)", 0),
            ("MiFare Read 5 Block - Start at Block 0", "MiFare Read 5 Block - Start at Block 0 - (OK)", 0),
            ("MiFare Read 15 Block - Start at Block 0", "MiFare Read 15 Block - Start at Block 0 - (OK)", 0),
            ("MiFare Read next 15 Block - Start at Block 19", "MiFare Read next 15 Block - Start at Block 19 - (OK)", 0),
            ("MiFare Read next 15 Block - Start at Block 39", "MiFare Read next 15 Block - Start at Block 39 - (OK)", 0),
            ("MiFare Read next 2 Block - Start at Block 59", "MiFare Read next 2 Block - Start at Block 59 - (OK)", 0),
            ("MiFare Read next 3 Block - Start at Block 59", "MiFare Read next 3 Block - Start at Block 59 or 60 - (OK)", 0),
            ("MiFare Read next 2 Block - Start at Block 61", "MiFare Read next 2 Block - Start at Block 61 - (OK)", 0),
            ("MiFare Read next 1 Block - Start at Block 62", "MiFare Read next 1 Block - Start at Block 62 - (OK)", 0),
            ("MiFare Read next 1 Block - Start at Block 63", "MiFare Read next 1 Block - Start at Block 63 (OK)", 0),
            ("MiFare Read next 2 Block - Start at Block 63", "MiFare Read Error Expected - (OK)", 0),
        ]
        if not run_round(1, 2, "Multi block reads", STEPS):
            result = False
        # ---- Re-poll, read trailer block 35
        STEPS = [
            ("Antenna Enable", "Antenna Enable (OK)", 0),
            ("Poll for Token (10 sec)", "Poll for Token (OK)", 0),
            ("MiFare Read next 1 Block - Start at Block 35", "MiFare Read next 1 Block - Start at Block 35 (OK)", 0),
        ]
        if not run_round(2, 2, "Re-poll, read trailer block 35", STEPS):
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
