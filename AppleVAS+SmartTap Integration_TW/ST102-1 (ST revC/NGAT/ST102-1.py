#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST102-1 - SmartTap 2.1 integration test: 02-xx cmd w/ AppleVAS tags & SmartTap tags, iPhone (converted from ST102-1.pts)
# Commands are the TIDs in ST102-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary

# Docklight receive sequences (from ST102-1.ptp): "??" = any byte, "##" = any byte or none
RX = {
    "Vas only resp":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ?? ?? ?? ?? ?? ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ##",
    "Pay only resp":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ?? ?? ?? ?? ?? ?? ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ## ##",
    "9F25 - Panera Bread":
        "9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "9F27 - Vas data generic resp":
        "9F 27 41",
    "Payment AID tag 84 generic resp":
        "84 ?? A0 00 00 ?? ?? ## ## ## ## ## ##",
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


# Response checks (Docklight subs): (label, receive sequence, must be present, message if the check fails)
VAS_ONLY = [
    ("Vas only resp", "Vas only resp", True, None),
    ("9F25 - Panera Bread", "9F25 - Panera Bread", True, "9F25 is either missing or having a wrong value"),
    ("9F27 - Vas data", "9F27 - Vas data generic resp", True, "9F27 is either missing or having a wrong value"),
    ("No payment AID tag 84", "Payment AID tag 84 generic resp", False, "Unexpected payment data may come up!"),
]
PAY_ONLY = [
    ("Pay only resp", "Pay only resp", True, None),
    ("Payment AID tag 84", "Payment AID tag 84 generic resp", True, "84 is either missing or having a wrong value"),
    ("No 9F27 - Vas data", "9F27 - Vas data generic resp", False, "Unexpected VAS data may come up!"),
]
VAS_AND_PAY = [
    ("Pay only resp", "Pay only resp", True, None),
    ("Payment AID tag 84", "Payment AID tag 84 generic resp", True, "84 is either missing or having a wrong value"),
    ("9F25 - Panera Bread", "9F25 - Panera Bread", True, "9F25 is either missing or having a wrong value"),
    ("9F27 - Vas data", "9F27 - Vas data generic resp", True, "9F27 is either missing or having a wrong value"),
]

# Rounds b = 1..9: (02-xx command, card to tap on the iPhone, checks)
ROUNDS = [
    ("Apple VAS Only + ST Get VAS Only", "Panera Bread", VAS_ONLY),
    ("Apple VAS Only + ST Secure Get VAS Only", "Panera Bread", VAS_ONLY),
    ("Apple Pay Only + ST Pay Only", "Any bank card", PAY_ONLY),
    ("Apple VAS & Pay + ST Get VAS & Pay", "Any bank card AUTO SELECT Panera Bread", VAS_AND_PAY),
    ("Apple VAS & Pay + ST Secure Get VAS & Pay", "Any bank card AUTO SELECT Panera Bread", VAS_AND_PAY),
    ("Apple VAS or Pay + ST Get VAS or Pay", "Panera Bread", VAS_ONLY),
    ("Apple VAS or Pay + ST Get VAS or Pay", "Any bank card", PAY_ONLY),
    ("Apple VAS or Pay + ST Secure Get VAS or Pay", "Panera Bread", VAS_ONLY),
    ("Apple VAS or Pay + ST Secure Get VAS or Pay", "Any bank card", PAY_ONLY),
]


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST102-1")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight: platformcheck = msgbox(..., vbYesNo); Yes skips the 02-01 rounds
isSRED = (DL.ShowMessageBox("", "Is this SRED project? (or Enc ON)", 0) == 1)
DL.SetWindowText("Black", "SRED / Enc ON = " + ("Yes" if isSRED else "No"))
result = True

# ---- Pre-condition
section("Poll on demand")
result = step("poll on demand", "01 00 00 00", "01-01 resp 00")
if not result:
    setup_fail("Poll on demand")

if result:
    section("Burst mode off")
    result = step("burst mode off (NEO2)" if isNEO2 else "burst mode off", "04 00 00 00", "04-00 resp 00")
    if not result:
        setup_fail("Burst mode off")

if result:
    section("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = step("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 00 00 00", "04-00 resp 00")
    if not result:
        setup_fail("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")

# ---- Start test: 9 rounds per AT command (02-01, then 02-40); SRED readers run 02-40 only.
# As in Docklight, the first failed round stops all remaining rounds.
if result:
    cmds = ["40"] if isSRED else ["01", "40"]
    total = len(ROUNDS) * len(cmds)
    idx = 0
    for a in cmds:
        if not result:
            break
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> AT cmd 02-" + a + " <<<<<<<<<<<<<<<<<<<<<<<<<<")
        for base, card, checks in ROUNDS:
            idx += 1
            at = "02-" + a + " " + base + (" (NEO2)" if isNEO2 else "")
            name = at + " / " + card
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (idx, total, name))
            try:
                DL.ShowMessageBox("Phone", "Click OK --> Tap iPhone (Card: " + card + ")", 0)
                section(at)
                DL.SendCommand(at)
                data = " ".join(responses())
                failed = []
                for label, seq, present, msg in checks:
                    if has(RX[seq], data) == present:
                        DL.SetWindowText("Green", "[" + label + "] OK")
                    else:
                        DL.SetWindowText("Red", "[" + label + "] FAIL" + ((": " + msg) if msg else ""))
                        failed.append(label)
                if failed:
                    DL.SetWindowText("Red", "*** FAIL ***")
                    fail_log.append("[" + name + "] " + ", ".join(failed) + " FAIL")
                    DL.fails = DL.fails + 1
                    result = False
                else:
                    DL.SetWindowText("Green", "PASS")
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + name + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
                result = False
            time.sleep(1.5)
            if not result:
                if idx < total:
                    DL.SetWindowText("Red", "Remaining %d rounds skipped" % (total - idx))
                    fail_log[-1] += ", remaining %d rounds skipped" % (total - idx)
                break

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
