#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST109 - AppleVAS + SmartTap: AT cmd (02-01/02-40) timeout response must be sent only once (converted from ST109.pts)
# Objective: JIRA#GRN-169. After sending the AT cmd with AppleVAS and SmartTap tags and waiting for the cmd
# timeout, the reader returned the timeout data twice.
# Setup commands are the TIDs in ST109.txt (NGAT adds the ViVOtech2 header, length and CRC).
# The AT commands are sent with DL.SendIOCommand (command data in AT_CMD below) so that up to 3 responses
# can be collected: exactly one timeout response (02 08) is expected, a repeated one is a FAIL.
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary

# Docklight: wait 4000 ms for "02 08", then 2 x 2800 ms for a repeated "02 08" (must not come)
AT_TIMEOUT = 4000 + 2800 + 2800
AT_MAX_RESP = 3

# AT command data (from ST109.ptp, without header/length/CRC)
AT_CMD = {
    "02-01 Apple VAS Only + ST Get VAS Only":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00",
    "02-01 Apple VAS Only + ST Get VAS Only (NEO2)":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00",
    "02-01 Apple Pay Only + ST Pay Only":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03",
    "02-01 Apple Pay Only + ST Pay Only (NEO2)":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 05 DF EF 1A 01 03",
    "02-01 Apple VAS & Pay + ST Get VAS & Pay":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00",
    "02-01 Apple VAS & Pay + ST Get VAS & Pay (NEO2)":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00",
    "02-01 Apple VAS or Pay + ST Get VAS or Pay":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00",
    "02-01 Apple VAS or Pay + ST Get VAS or Pay (NEO2)":
        "02 01 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00",
    "02-40 Apple VAS Only + ST Get VAS Only":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00",
    "02-40 Apple VAS Only + ST Get VAS Only (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00",
    "02-40 Apple VAS Only + ST Secure Get VAS Only":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00",
    "02-40 Apple VAS Only + ST Secure Get VAS Only (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00",
    "02-40 Apple Pay Only + ST Pay Only":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03",
    "02-40 Apple Pay Only + ST Pay Only (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 05 DF EF 1A 01 03",
    "02-40 Apple VAS & Pay + ST Get VAS & Pay":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00",
    "02-40 Apple VAS & Pay + ST Get VAS & Pay (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00",
    "02-40 Apple VAS & Pay + ST Secure Get VAS & Pay":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00",
    "02-40 Apple VAS & Pay + ST Secure Get VAS & Pay (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00",
    "02-40 Apple VAS or Pay + ST Get VAS or Pay":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00",
    "02-40 Apple VAS or Pay + ST Get VAS or Pay (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00",
    "02-40 Apple VAS or Pay + ST Secure Get VAS or Pay":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00",
    "02-40 Apple VAS or Pay + ST Secure Get VAS or Pay (NEO2)":
        "02 40 02 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00",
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


def pattern_rx(pattern):
    # Regex for a Docklight pattern ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return rx


def has(pattern, data):
    # True if the pattern is in the data
    return re.search(pattern_rx(pattern), data + " ") is not None


def count_of(pattern, data):
    # Number of times the pattern is in the data
    return len(re.findall(pattern_rx(pattern), data + " "))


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


def maintest(mode):
    # Send each AT cmd without a card and check the reader sends the timeout response (02 08) only once
    # Returns False on the first failure (Docklight stops the test there)
    rounds = []
    for a in (["40"] if isSRED else ["01", "40"]):
        for b, name in enumerate(MODES):
            if a == "01" and b in (1, 4, 6):
                continue    # no Secure Get VAS with 02-01
            rounds.append((a, "02-" + a + " " + name + sfx))
    shown = ""
    for i, (a, cmd) in enumerate(rounds):
        if a != shown:
            shown = a
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", ">>>>>>>>>>>>>>>>>>>> AT cmd 02-" + a + " (" + mode + ") <<<<<<<<<<<<<<<<<<<<")
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(rounds), cmd))
        try:
            DL.SetWindowText("Black", "Do not tap/swipe any card, waiting for the cmd timeout...")
            DL.SendIOCommand("IDG", AT_CMD[cmd], AT_TIMEOUT, AT_MAX_RESP)
            n = count_of(HDR + " 02 08", " ".join(responses()))
            if n == 1:
                DL.SetWindowText("Green", "[02 08] received once (no repeated timeout data): PASS")
            else:
                if n == 0:
                    item = "02 08 not received"
                else:
                    item = "02 08 received %d times" % n
                DL.SetWindowText("Red", "[" + item + "]")
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + mode + "] [" + cmd + "] " + item + " FAIL, remaining tests skipped")
                DL.fails = DL.fails + 1
                return False
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + mode + "] [" + cmd + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            return False
        time.sleep(0.5)
    return True


MODES = ["Apple VAS Only + ST Get VAS Only",
         "Apple VAS Only + ST Secure Get VAS Only",
         "Apple Pay Only + ST Pay Only",
         "Apple VAS & Pay + ST Get VAS & Pay",
         "Apple VAS & Pay + ST Secure Get VAS & Pay",
         "Apple VAS or Pay + ST Get VAS or Pay",
         "Apple VAS or Pay + ST Secure Get VAS or Pay"]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST109")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight vbYesNo questions whose answers are used: OK = Yes, Cancel = No
hasAutoPoll = (DL.ShowMessageBox("", "Does the reader support Auto-Poll mode?", 0) == 1)
DL.SetWindowText("Black", "Auto-Poll supported = " + ("Yes" if hasAutoPoll else "No"))
isSRED = (DL.ShowMessageBox("", "Is this SRED project? (or Enc ON)", 0) == 1)
DL.SetWindowText("Black", "SRED / Enc ON = " + ("Yes (02-40 only)" if isSRED else "No (02-01 and 02-40)"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

# ---- Pre-condition
for title, tid, expect in [
        ("Set AppleVAS config: Merchant 4", "Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 00 00 00"),
        ("C7-65 set private key", "C7-65 set private key", "C7 00 00 00"),
        ("Set SmartTap config: group 0", "case 0.1+0.3 -- VAS Only" + sfx, "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: Poll on demand mode, then Auto poll mode (if supported)
PHASES = [("Poll on demand", "poll on demand")]
if hasAutoPoll:
    PHASES.append(("Auto poll", "auto poll"))
for title, tid in PHASES:
    if not result:
        break
    section(title)
    result = step(tid, "01 00 00 00")
    if not result:
        setup_fail(title)
        break
    result = maintest(title)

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
