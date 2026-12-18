#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC007 - Activate Transaction (02-01), Master Card M001 (converted from AC007.pts)
# Commands are the TIDs in AC007.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def run_round(i, n, title, tid, checks, box=None, pre_tid=None):
    # One test round: optional operator message box, optional command sent first
    # without a response check, then send the TID and check every expected pattern
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        if pre_tid:
            DL.SetWindowText("Black", "--- " + pre_tid + " (response not checked)")
            DL.SendCommand(pre_tid)
            time.sleep(0.1)
            DL.SetWindowText("Black", "--- " + tid)
        DL.SendCommand(tid)
        data = " ".join(responses())
        missing = []
        for name, pat in checks:
            if has(pat, data):
                DL.SetWindowText("Green", "[" + name + "] received")
            else:
                DL.SetWindowText("Red", "[" + name + "] not received")
                missing.append(name)
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            ok = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC007")
result = True

# ---- Poll on Demand (the result is ignored, as in Docklight)
section("Poll on Demand")
step("Poll on Demand", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", "Poll Response")

isAR215 = (DL.ShowMessageBox("Test Step", "Are you testing AR2.1.5 or later?", 0) == 1)
DL.SetWindowText("Black", "AR2.1.5 or later = " + ("Yes" if isAR215 else "No"))

# ---- Activate Transaction (02-01) with the Master Card M001
if isAR215:
    BOX = "Place Master Card M001 on reader after pressing ok. When ready click on OK"
    CHECKS = [
        ('M001 Response w/ Mchp3', "56 3E 42 35 32 35 36 38 33 32 33 38 30 30 30 30 30 30 36 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 31 31 31 31 31 32 9F 6B 13 52 56 83 23 80 00 00 06 D1 21 25 02 ?? ?? ?? ?? ?? ?? 2F"),
        ('Tag 50', "50 0A 4D 61 73 74 65 72 43 61 72 64"),
        ('Tag 84', "84 07 A0 00 00 00 04 10 10"),
        ('Tag 9f 06', "9F 06 07 A0 00 00 00 04 10 10"),
        ('Tag ffee01 w/ Tag df30', "FF EE 01 ?? ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## DF 30 01 00 ?? ??"),
    ]
else:
    BOX = "Place Master Card M001 on reader before pressing ok. When ready click on OK"
    CHECKS = [
        ('M001 Response', "56 69 56 4F 74 65 63 68 32 00 02 23 00 B8 3E 42 35 32 35 36 38 33 32 33 38 30 30 30 30 30 30 36 5E 53 75 70 70 6C 69 65 64 2F 4E 6F 74 5E 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 35 32 35 36 38 33 32 33 38 30 30 30 30 30 30 36 3D 31 32 31 32 35 30 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00"),
        ('Tag 50', "50 0A 4D 61 73 74 65 72 43 61 72 64"),
        ('Tag 84', "84 07 A0 00 00 00 04 10 10"),
        ('Tag 9f 06', "9F 06 07 A0 00 00 00 04 10 10"),
        ('Tag ff ee', "FF EE 01 2F DF 30 01 00 DF 31 18 30 30 30 31 30 30 30 30 30 31 30 30 31 31 31 31 31 31 31 31 31 31 31 32 DF 32 0D 30 30 30 31 30 30 30 30 30 31 30 30 32"),
    ]
result = run_round(1, 1, "Activate Transaction", "Activate Transaction", CHECKS, box=("Advanced PassThrough", BOX))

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
