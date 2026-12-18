#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST107 - JIRA GRN-156: after an AT cmd w/ AppleVAS & SmartTap tags, an inserted card must return status code A3 (converted from ST107.pts)
# Commands are the TIDs in ST107.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary

# Docklight receive sequences (from ST107.ptp): "??" = any byte, "##" = any byte or none
RX = {
    "02-01 resp":
        "56 69 56 4F 74 65 63 68 32 00 02 A3 ?? ?? 00 00 00 ##",
    "02-40 resp":
        "56 69 56 4F 74 65 63 68 32 00 02 A3 ?? ?? ?? DF EE 25 02 00 12",
    "02-40 resp (NEO2)":
        "56 69 56 4F 74 65 63 68 32 00 02 A3 ?? ?? ?? DF EE 25 02 00 13",
}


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
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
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


AT_BASE = [
    "Apple VAS Only + ST Get VAS Only",
    "Apple Pay Only + ST Pay Only",
    "Apple VAS & Pay + ST Get VAS & Pay",
    "Apple VAS or Pay + ST Get VAS or Pay",
]


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST107")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight: platformcheck = msgbox(..., vbYesNo); Yes skips the 02-01 rounds
isSRED = (DL.ShowMessageBox("", "Is this SRED project? (or Enc ON)", 0) == 1)
DL.SetWindowText("Black", "SRED / Enc ON = " + ("Yes" if isSRED else "No"))
result = True

# ---- Pre-condition
for title, tid, expect, label in [
        ("Poll on demand", "poll on demand", "01 00 00 00", "01-01 resp 00"),
        ("Burst mode off", "burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00", "04-00 resp 00"),
        ("Set tag DFEC66 = enable a3", "Set tag DFEC66 = enable a3", "04 00 00 00", "04-00 resp 00"),
        ("Set Merchant 4", "Set Merchant 4 - pass.com.apple.wallet.panera w/URL", "04 00 00 00", "04-00 resp 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)

# ---- Start test: 4 commands per AT command (02-01, then 02-40), insert the IDT test card each time;
# SRED readers run 02-40 only. As in Docklight, the first failed round stops all remaining rounds.
if result:
    cmds = ["40"] if isSRED else ["01", "40"]
    total = len(AT_BASE) * len(cmds)
    idx = 0
    for a in cmds:
        if not result:
            break
        for base in AT_BASE:
            idx += 1
            at = "02-" + a + " " + base + (" (NEO2)" if isNEO2 else "")
            seq = "02-" + a + " resp" + (" (NEO2)" if (a == "40" and isNEO2) else "")
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (idx, total, at))
            try:
                DL.ShowMessageBox("Card", "Click OK --> Insert IDT test card", 0)
                section(at)
                DL.SendCommand(at)
                if has(RX[seq], " ".join(responses())):
                    DL.SetWindowText("Green", "[" + seq + "] received")
                    DL.SetWindowText("Green", "PASS")
                else:
                    DL.SetWindowText("Red", "[" + seq + "] not received")
                    DL.SetWindowText("Red", "*** FAIL ***")
                    fail_log.append("[" + at + "] " + seq + " FAIL")
                    DL.fails = DL.fails + 1
                    result = False
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + at + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                result = False
            DL.ShowMessageBox("Card", "Remove card --> Click OK", 0)
            time.sleep(0.5)
            if not result:
                if idx < total:
                    DL.SetWindowText("Red", "Remaining %d rounds skipped" % (total - idx))
                    fail_log[-1] += ", remaining %d rounds skipped" % (total - idx)
                break

# ---- Restore: always disable A3 again (result ignored, as in Docklight)
section("Set tag DFEC66 = disable a3")
step("Set tag DFEC66 = disable a3", "04 00 00 00", "04-00 resp 00")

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
