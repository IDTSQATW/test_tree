#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST108 - AppleVAS + SmartTap: AT cmd (02-01/02-40) with AppleVAS & SmartTap tags both, swipe card (converted from ST108.pts)
# Objective: JIRA GRN-157. After sending the AT cmd with AppleVAS & SmartTap tags both and swiping a card,
# the reader kept returning strange data until the cmd timeout.
# Commands are the TIDs in ST108.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Expected AT cmd responses (Docklight receive sequences "02-01 resp" / "02-40 resp")
RESP = {
    "01": HDR + " 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32",
    "40": HDR + " 02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23 81 ?? 02 ?? ?? 83 ?? 4F 28 ?? ?? ?? 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30",
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST108")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight vbYesNo questions whose answers are used: OK = Yes, Cancel = No
encOn = (DL.ShowMessageBox("", "Is encryption ON status?", 0) == 1)
DL.SetWindowText("Black", "Encryption ON = " + ("Yes (02-40 only)" if encOn else "No (02-01 and 02-40)"))
isUSAT = (DL.ShowMessageBox("", "This is USAT project?", 0) == 1)
DL.SetWindowText("Black", "USAT project = " + ("Yes" if isUSAT else "No"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

# ---- Pre-condition
if isUSAT:
    # Docklight sends C7-38 without checking the response
    section("C7-38, DFEF04 = 10")
    DL.SendCommand("C7-38, DFEF04 = 10")
    DL.SetWindowText("Black", "C7-38 sent (response not checked)")
    time.sleep(0.2)

for title, tid in [
        ("Poll on demand", "poll on demand"),
        ("Burst mode off", "burst mode off (NEO2)" if isNEO2 else "burst mode off"),
        ("Set Merchant 4", "Set Merchant 4 - pass.com.apple.wallet.panera w/URL")]:
    if not result:
        break
    section(title)
    result = step(tid, "01 00 00 00" if tid == "poll on demand" else "04 00 00 00")
    if not result:
        setup_fail(title)
time.sleep(0.5)

# ---- Start test: DF7D = 00 -> 02-01 x4, DF7D = 01 -> 02-40 x4 (encryption ON: DF7D = 01 / 02-40 only)
if result:
    PHASES = [("40", "DF7D = 01")] if encOn else [("01", "DF7D = 00"), ("40", "DF7D = 01")]
    MODES = ["Apple VAS Only + ST Get VAS Only",
             "Apple Pay Only + ST Pay Only",
             "Apple VAS & Pay + ST Get VAS & Pay",
             "Apple VAS or Pay + ST Get VAS or Pay"]
    total = len(PHASES) * len(MODES)
    n = 0
    for a, df7d in PHASES:
        if not result:
            break
        section(df7d)
        result = step(df7d + sfx, "04 00 00 00")
        if not result:
            setup_fail(df7d)
            break
        time.sleep(0.5)
        for mode in MODES:
            if not result:
                break
            n = n + 1
            cmd = "02-" + a + " " + mode + sfx
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (n, total, cmd))
            try:
                DL.ShowMessageBox("Card", "Click OK --> Swipe IDT test card", 0)
                DL.SendCommand(cmd)
                data = " ".join(responses())
                if has(RESP[a], data):
                    DL.SetWindowText("Green", "[02-" + a + " resp] received")
                else:
                    DL.SetWindowText("Red", "[02-" + a + " resp] not received")
                    DL.SetWindowText("Red", "** FAIL **")
                    fail_log.append("[" + cmd + "] 02-" + a + " resp FAIL, remaining tests skipped")
                    DL.fails = DL.fails + 1
                    result = False
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + cmd + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                result = False
            time.sleep(2)

# ---- Post-condition (added to the .pts 2026-12-21): USAT -> set DFEF04 back to 08.
# Docklight sends it after the test (also when the test failed) without checking the response.
if isUSAT:
    section("C7-38, DFEF04 = 08")
    try:
        DL.SendCommand("C7-38, DFEF04 = 08")
    except Exception as e:
        # SendCommand can throw after a command that got no response: send the same bytes directly
        DL.SetWindowText("Orange", "SendCommand failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", "C7 38 DF EF 04 01 08", 3000, 1)
    DL.SetWindowText("Black", "C7-38 sent (response not checked)")
    time.sleep(0.2)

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
