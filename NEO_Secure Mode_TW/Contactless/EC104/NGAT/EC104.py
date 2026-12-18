#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC104 - Tap card with failed reads (2 beeps) then tap firmly; NEO2+: repeated 02-40 with amount 101 / 301 (converted from EC104.pts)
# Commands are the TIDs in EC104.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def round_fail(name, items):
    DL.SetWindowText("Red", "** FAIL **")
    fail_log.append("[" + name + "] " + ", ".join(items) + " FAIL")
    DL.fails = DL.fails + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC104")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition
section("Poll on Demand")
result = step("Poll On Demand", "01 00 00 00 12 53", "Poll on Demand")
if not result:
    setup_fail("Poll on Demand")

if result:
    section("Burst mode Off")
    result = step("burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00 AE 16", "Burst mode Off")
    if not result:
        setup_fail("Burst mode Off")

# ---- Build the card rounds: first 02-40 (MC card with failed reads), then (NEO2 and later) the amount 101 / 301 loops
ROUNDS = [("02-40 MC card", None, 0, 0)]
if isNEO2:
    for j in range(1, 3):
        for i in range(1, 3):
            how = "5 taps" if i == 1 else "failed reads, 2 taps"
            ROUNDS.append(("Pass %d - VISA, 02-40 w/ amount 101 (%s)" % (j, how), "VISA", i, j))
            ROUNDS.append(("Pass %d - MC, 02-40 w/ amount 301 (%s)" % (j, how), "MC", i, j))

done_group = False
for idx, (name, card, i, j) in enumerate(ROUNDS):
    if not result:
        break
    # NEO2 and later: set groups 80 / 90 before the amount loops (Docklight order)
    if card is not None and not done_group:
        done_group = True
        for tid, item in [("04-03 set group 80 (MasterCard), DF8124 = 300", "04-03 set group 80"),
                          ("04-03 set group 90 (VISA), DFEE34 = 100", "04-03 set group 90")]:
            section(tid)
            result = step(tid, "04 00 00 00 AE 16", item)
            if not result:
                setup_fail(item)
                break
        if not result:
            break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (idx + 1, len(ROUNDS), name))
    try:
        if card is None:
            DL.ShowMessageBox("Card", "Click OK --> Tap MC card but let reader read failed (2 beeps), try this situation about 3~5 cycles, and then tap card firmly", 0)
            DL.SetWindowText("Black", "--- 02-40 Activate Transaction")
            DL.SendCommand("02-40")
            rsp = responses()
            ok = has(HDR + " 02 23", " ".join(rsp))
            DL.SetWindowText("Green" if ok else "Red", "[02 23] " + ("received" if ok else "not received"))
            time.sleep(1)
            if not ok:
                round_fail(name, ["02-40 resp (02 23)"])
                result = False
            else:
                DL.SetWindowText("Black", "%d response(s) received" % len(rsp))
                # OK = Yes (multiple RX = FAIL), Cancel = No
                if DL.ShowMessageBox("", "Do you see multiple RX? (can check green wording)", 0) == 1:
                    round_fail(name, ["Multiple RX"])
                    result = False
                else:
                    DL.SetWindowText("Green", "02-40 resp, single RX: PASS")
        else:
            tid = "02-40 w/ amount 101" if card == "VISA" else "02-40 w/ amount 301"
            if i == 1:
                DL.ShowMessageBox("Card", "Click OK --> Tap " + card + " card (** 5 times **)", 0)
                k = 5
            else:
                DL.ShowMessageBox("Card", "Click OK --> Tap " + card + " card but let reader read failed (2 beeps), try this situation about 3~5 cycles, and then tap card firmly (** twice**)", 0)
                k = 2
            for n in range(1, k + 1):
                DL.SetWindowText("Black", "--- " + tid + ">>>>> cycle " + str(n))
                DL.SendCommand(tid)
                ok = has(HDR + " 02 0A", " ".join(responses()))
                DL.SetWindowText("Green" if ok else "Red", "[02 0A] " + ("received" if ok else "not received"))
                time.sleep(0.5)
                DL.ShowMessageBox("Card", "Remove card", 0)
                if not ok:
                    round_fail(name, ["cycle %d: 02 0A resp" % n])
                    result = False
                    break
            if result:
                DL.SetWindowText("Green", "%d x 02 0A resp: PASS" % k)
            # After both rounds of pass 1: 77-05, wait 20 s (Docklight does not check the response)
            if result and j == 1 and i == 2 and card == "MC":
                section("77-05")
                DL.SendCommand("77-05")
                time.sleep(20)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + name + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

# Always sent at the end, like Docklight (04-09 = delete all configurable groups; response not checked)
section("04-09")
DL.SendCommand("04-09")
time.sleep(3)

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
