#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST200 - AppleVAS + SmartTap: cmd 02-40 + tags DFEF37/ DFEF3C, tap iPhone (Apple VAS) and Android phone (SmartTap) (converted from ST200.pts)
# Objective: JIRA#CS-3405
# Commands are the TIDs in ST200.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST200")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

# ---- Pre-condition
SETUP = [("Poll on demand", "poll on demand", "01 00 00 00"),
         ("Burst mode off  ***  " + ("NEO2" if isNEO2 else "not NEO2"), "burst mode off" + sfx, "04 00 00 00")]
if isNEO2:
    SETUP += [("DFEE44", "DFEE44", "04 00 00 00"),
              ("Group 80", "Group 80", "04 00 00 00")]
SETUP += [("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 00 00 00"),
          ("C7-65 set private key", "C7-65 set private key", "C7 00 00 00")]
for title, tid, expect in SETUP:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: 02-40 Apple VAS or Pay + ST Get VAS or Pay, tap iPhone (Apple VAS), then Android phone (SmartTap)
if result:
    CMD = "02-40 Apple VAS or Pay + ST Get VAS or Pay" + sfx
    # (title, setup step before the tap or None, message, expected response = Docklight receive sequence)
    ROUNDS = [
        ("02-40 Apple VAS or Pay + ST Get VAS or Pay => Apple VAS", None,
         "Click OK --> Tap iPhone w/ Panera Bread card",
         ("IDTECH ENCRYPTION YES card VAS response" + sfx,
          HDR + " 02 57 ?? ?? ??" + (" ## ## ## ## ## ##" if isNEO2 else "") + " FF EE 06 ## ## ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41" + " ??" * 65)),
        ("02-40 Apple VAS or Pay + ST Get VAS or Pay => SmartTap", ("case 0.1", "case 0.1" + sfx),
         "Click OK --> Tap Android phone w/ Merchant APP, case 0.1",
         ("02-40 case 1" + sfx,
          HDR + " 02 57 ?? ?? ??" + (" ## ## ## ## ## ##" if isNEO2 else "") + " FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34")),
    ]
    for i, (title, pre, prompt, (rname, pat)) in enumerate(ROUNDS):
        if not result:
            break
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
        try:
            if pre:
                section(pre[0])
                if not step(pre[1], "04 00 00 00"):
                    setup_fail(pre[0])
                    result = False
                    break
            DL.ShowMessageBox("Card", prompt, 0)
            DL.SendCommand(CMD)
            if has(pat, " ".join(responses())):
                DL.SetWindowText("Green", "[" + rname + "] received")
            else:
                DL.SetWindowText("Red", "[" + rname + "] not received")
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] " + rname + " FAIL, remaining tests skipped")
                DL.fails = DL.fails + 1
                result = False
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + title + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            result = False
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
