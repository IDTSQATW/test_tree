#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST102 - SmartTap 2.1 integration test: 02-xx cmd w/ AppleVAS tags & SmartTap tags, ST Merchant APP (converted from ST102.pts)
# Commands are the TIDs in ST102.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary

# Docklight receive sequences (from ST102.ptp): "??" = any byte, "##" = any byte or none
RX = {
    "VP3300_liteon":
        "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35 ?? ??",
    "02-01 case 1":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-01 case 1 (NEO2)":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-40 case 1":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ## ## ## ## ## ## ## ## ## ## ## ## ## ##",
    "02-01 case 3":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00",
    "02-01 case 3 (NEO2)":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 3":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ## ## ## ## ## ## ## ## ## ## ## ## ## ##",
    "02-01 case 18":
        "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-40 case 18":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ??",
    "case 18":
        "FF EE 08 ?? ?? ?? ?? 04 ?? 00 00 ??",
    "02-01 case 6":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??",
    "02-40 case 6":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ??",
    "case 6":
        "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 8":
        "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-40 case 8":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ??",
    "case 8":
        "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 13":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-01 case 13 (NEO2)":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ## ## ## ## ## ## FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-40 case 13":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ## ## ## ## ## ## FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ## ## ## ## ## ## ## ## ## ## ## ## ## ## 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-01 case 15":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??",
    "02-40 case 15":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ??",
    "case 15":
        "FF EE 08 41 ?? ?? ?? 04 ?? 90 01 ?? DF EF 76 35 D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "case 15 (NEO2)":
        "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-01 case 14":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00",
    "02-01 case 14 (NEO2)":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 14":
        "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ## ## ## ## ## ## FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ## ## ## ## ## ## ## ## ## ## ## ## ## ## 9F 39 01 07 FF EE 01 ?? DF ## 30 01 00",
    "02-01 case 16":
        "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-40 case 16":
        "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? ??",
    "case 16":
        "FF EE 08 41 ?? ?? ?? 04 ?? 90 01 ?? DF EF 76 35 D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "case 16 (NEO2)":
        "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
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


# 02-xx command per round b (1..9); rounds 6/7 and 8/9 use the same command
AT_BASE = [
    "Apple VAS Only + ST Get VAS Only",
    "Apple VAS Only + ST Secure Get VAS Only",
    "Apple Pay Only + ST Pay Only",
    "Apple VAS & Pay + ST Get VAS & Pay",
    "Apple VAS & Pay + ST Secure Get VAS & Pay",
    "Apple VAS or Pay + ST Get VAS or Pay",
    "Apple VAS or Pay + ST Get VAS or Pay",
    "Apple VAS or Pay + ST Secure Get VAS or Pay",
    "Apple VAS or Pay + ST Secure Get VAS or Pay",
]
# Merchant APP case the operator selects on the Android phone, per round b
APP_CASE = ["0.1", "0.3", "0.18", "0.6", "0.8", "0.13", "0.15", "0.14", "0.16"]


def at_name(b, a):
    if readerType == "NEO2":
        sfx = " (NEO2)"
    elif readerType == "VP3300_liteon":
        sfx = " (Liteon)"
    else:
        sfx = ""
    return "02-" + a + " " + AT_BASE[b - 1] + sfx


def config_for(b):
    # SmartTap config sent before each round: (log title, TID)
    sfx = " (NEO2)" if readerType == "NEO2" else ""
    if b <= 3:
        return ("Set config >>> VAS Only", "case 0.1+0.3 -- VAS Only" + sfx)
    if b <= 5:
        return ("Set config >>> VAS and Pay", "case 0.6+0.8 -- VAS and Pay" + sfx)
    return ("Set config >>> VAS or Pay", "case 0.13+0.16 -- VAS or Pay" + sfx)


def expected(b, k, a):
    # Receive sequences that must all be present in the 02-xx response (Docklight WaitForSequence)
    neo2 = (readerType == "NEO2")
    n = {1: "1", 2: "3", 3: "18", 4: "6", 5: "8", 6: "13", 7: "15", 8: "14", 9: "16"}[b]
    resp = "02-" + a + " case " + n
    if b in (1, 2, 6, 8):
        if k == 1 and neo2:
            resp += " (NEO2)"
        return [resp]
    if b == 3:
        return [resp] if neo2 else [resp, "case 18"]
    if b in (4, 5):
        return [resp, "case " + n]
    # b = 7 / 9
    return [resp, "case " + n + (" (NEO2)" if neo2 else "")]


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST102")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
readerType = "NEO2" if isNEO2 else "not NEO2"
DL.SetWindowText("Black", "readerType = " + readerType)
# Docklight: platformcheck = msgbox(..., vbYesNo); Yes skips the 02-01 rounds
isSRED = (DL.ShowMessageBox("", "Is this SRED project (or Enc = ON)?", 0) == 1)
DL.SetWindowText("Black", "SRED / Enc ON = " + ("Yes" if isSRED else "No"))
result = True

# ---- Get FW version: VP3300 Liteon readers use the (Liteon) commands
section("Get FW ver (29-00)")
DL.SendCommand("Get FW ver (29-00)")
if has(RX["VP3300_liteon"], " ".join(responses())):
    readerType = "VP3300_liteon"
    DL.SetWindowText("Black", "Reader for VP3300 Liteon")
time.sleep(0.5)

# ---- Pre-condition
section("Poll on demand")
result = step("poll on demand", "01 00 00 00", "01-01 resp 00")
if not result:
    setup_fail("Poll on demand")

if result:
    section("Burst mode off  ***  " + readerType)
    result = step("burst mode off (NEO2)" if readerType == "NEO2" else "burst mode off", "04 00 00 00", "04-00 resp 00")
    if not result:
        setup_fail("Burst mode off")

if result and readerType == "NEO2":
    for title in ["DFEE44", "Group 80"]:
        section(title)
        result = step(title, "04 00 00 00", "04-00 resp 00")
        if not result:
            setup_fail(title)
            break

if result:
    section("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = step("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 00 00 00", "04-00 resp 00")
    if not result:
        setup_fail("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")

if result:
    section("C7-65 set private key")
    result = step("C7-65 set private key", "C7 00 00 00", "C7 00")
    if not result:
        setup_fail("C7-65 set private key")

# ---- Start test: 9 rounds per AT command (02-01, then 02-40); SRED readers run 02-40 only
if result:
    cmds = ["40"] if isSRED else ["01", "40"]
    total = 9 * len(cmds)
    idx = 0
    for a in cmds:
        k = 1 if a == "01" else 2
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> AT cmd 02-" + a + " <<<<<<<<<<<<<<<<<<<<<<<<<<")
        for b in range(1, 10):
            idx += 1
            at = at_name(b, a)
            name = at + " / Merchant APP case " + APP_CASE[b - 1]
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (idx, total, name))
            try:
                # Set the SmartTap config for this round; a failure stops all remaining rounds (as in Docklight)
                title, cfg = config_for(b)
                section(title)
                DL.SendCommand(cfg)
                if not has(HDR + " 04 00 00 00", " ".join(responses())):
                    DL.SetWindowText("Red", "[04-00 resp 00] not received")
                    result = False
                    break
                DL.SetWindowText("Green", "[04-00 resp 00] received")
                time.sleep(0.5)

                DL.ShowMessageBox("Phone", "Click OK --> Tap Android phone (Merchant APP: case " + APP_CASE[b - 1] + ")", 0)
                section(at)
                DL.SendCommand(at)
                data = " ".join(responses())
                missing = [s for s in expected(b, k, a) if not has(RX[s], data)]
                for s in expected(b, k, a):
                    if s in missing:
                        DL.SetWindowText("Red", "[" + s + "] not received")
                    else:
                        DL.SetWindowText("Green", "[" + s + "] received")
                if missing:
                    DL.SetWindowText("Red", "*** FAIL ***")
                    fail_log.append("[" + name + "] " + ", ".join(missing) + " FAIL")
                    DL.fails = DL.fails + 1
                else:
                    DL.SetWindowText("Green", "PASS")
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + name + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
            time.sleep(1.5)
        if not result:
            setup_fail(title + " (" + cfg + ")")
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
