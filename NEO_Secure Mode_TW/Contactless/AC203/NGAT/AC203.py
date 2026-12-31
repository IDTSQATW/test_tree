#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC203 - CL common AID function (CUP) (converted from AC203.pts)
# Commands are the TIDs in AC203.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary
TOTAL_ROUNDS = 3
rounds = [0]
replies = []     # replies of the last command
sent_at = 0      # when the last command was sent, in ms
watch = Stopwatch.StartNew()
# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Set default config": ("04 09", 5000),
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "04-03 set group 0": ("04 03 FF E4 01 00 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 FF F8 01 00 FF FB 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 9F 35 01 22 9F 33 03 00 08 E8 9F 66 04 37 00 40 00 FF F0 03 02 00 00 FF F4 03 00 C7 03 FF F1 06 00 00 00 05 00 00 9F 1B 04 00 00 1F 40 FF F5 06 00 00 00 03 00 00", 2000),
    "04-03 set group 6 (VP3300)": ("04 03 FF E4 01 06 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 FF F8 01 00 FF FB 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 9F 35 01 22 9F 33 03 00 08 E8 9F 66 04 37 00 40 00 FF F0 03 02 00 00 FF F4 03 00 C7 03 FF F1 06 00 00 00 05 00 00 9F 1B 04 00 00 1F 40 FF F5 06 00 00 00 03 00 00", 2000),
    "04-00 set group 0 (NEO2)": ("04 00 DF EE 38 01 01 DF EE 44 02 FF FF DF EE 34 06 00 00 00 03 00 00 5F 2A 02 01 56 DF ED 5B 04 01 06 00 08 DF ED 5A 08 01 00 00 00 00 00 00 00 DF EE 0C 01 08 DF EE 6B 08 54 65 72 6D 30 30 30 30", 2000),
    "04-03 set group E0 (NEO2)": ("04 03 DF EE 2D 01 E0 DF 81 26 06 00 00 00 01 20 00 DF EE 34 06 00 00 00 03 00 00 9F 5F 06 00 00 00 01 50 00 9F 1B 04 00 00 3A 98 9F 66 04 37 00 40 80 9F 33 03 00 68 C8 9F 4E 14 D2 F8 BC EC D6 D0 D0 C4 20 42 43 54 43 26 30 31 30 32 30 33 9F 09 02 00 30 9F 1A 02 01 56 5F 2A 02 01 56 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 35 01 25 9C 01 00", 2000),
    "04-02 set CUP AID - A000000333010101": ("04 02 FF E4 01 00 9F 06 08 A0 00 00 03 33 01 01 01 FF E1 01 01 FF E3 01 54 FF E5 01 10 FF E9 0C 03 00 90 03 01 90 03 20 90 03 09 90 FF EA 01 03", 2000),
    "04-02 set CUP AID - A000000333010101 (VP3300)": ("56 69 56 4F 74 65 63 68 32 00 04 02 00 2E FF E4 01 06 9F 06 A0 00 00 03 33 01 01 01 FF E1 01 01 FF E3 01 54 FF E5 01 10 FF E9 0C 03 00 90 03 01 90 03 20 90 03 09 90 FF EA 01 03 DF 51", 2000),
    "04-02 set CUP AID - A000000333010101 (NEO2)": ("04 02 DF EE 2D 01 E0 9F 06 07 A0 00 00 03 33 01 01 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 07 00 E0 07 01 E0 07 09 E0 07 20 E0 DF EE 59 01 07", 2000),
    "04-02 set CUP AID - A000000333010108": ("56 69 56 4F 74 65 63 68 32 00 04 02 00 30 FF E4 01 00 9F 06 08 A0 00 00 03 33 01 01 08 FF E1 01 01 FF E2 01 06 FF E3 01 54 FF E5 01 10 FF E9 0C 03 00 90 03 01 90 03 20 90 03 09 90 FF EA 01 03 40 94", 2000),
    "04-02 set CUP AID - A000000333010108 (VP3300)": ("04 02 FF E4 01 06 9F 06 08 A0 00 00 03 33 01 01 08 FF E1 01 01 FF E2 01 06 FF E3 01 54 FF E5 01 10 FF E9 0C 03 00 90 03 01 90 03 20 90 03 09 90 FF EA 01 03", 2000),
    "04-02 set CUP AID - A000000333010108 (NEO2)": ("04 02 DF EE 2D 01 E0 9F 06 08 A0 00 00 03 33 01 01 08 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 07 00 E0 07 01 E0 07 09 E0 07 20 24 DF EE 59 01 07", 2000),
    "Set tag DFED48 = 08 (Prefer US Common Debit CUP)": ("04 00 DF ED 48 01 08", 2000),
    "02-40": ("02 40 0A 9A 03 07 11 21 9F 21 03 10 15 20 9F 02 06 00 00 00 00 02 00 9C 01 00 DF EF 37 01 02", 10000),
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
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:                   # Stop button: GetResponse only returns "STOPPED BY USER!"
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(tid):
    # Send a TID and keep its replies for wait()
    global sent_at
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[tid]
        sent_at = watch.Elapsed.TotalMilliseconds
        # a full frame (with header and CRC) needs RAWIDG
        DL.SendIOCommand("RAWIDG" if body.startswith("56 69 56") else "IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout
    if ok:
        replies.extend(responses())


def wait(pattern, limit_ms):
    # True if the pattern arrives within limit_ms after the command.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    while not has(pattern, " ".join(replies)):
        left = sent_at + limit_ms - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            return False
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    return True


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    send(tid)
    ok = wait(HDR + " " + expect, COMMANDS[tid][1])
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


def setup(title, tid, expect):
    # One setup command; on failure the rest of the test is skipped (like Docklight)
    global result
    if not result:
        return
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)


def card(title, prompt, tid, checks, limits, last=False):
    # One card tap: message box, send the TID, check all expected patterns
    # limits: Docklight limit of each check in ms; Docklight starts to wait 1 s after the command
    global result
    if not result:
        return
    rounds[0] += 1
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (rounds[0], TOTAL_ROUNDS, title))
    try:
        DL.ShowMessageBox("Card", prompt, 0)
        send(tid)
        missing = []
        limit = 1000
        for (name, pat), ms in zip(checks, limits):
            limit += ms
            if missing or not wait(pat, limit):
                missing.append(name)
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL" + ("" if last else ", remaining tests skipped"))
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", " / ".join([name for name, pat in checks]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC203")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight vbYesNo: OK = Yes, Cancel = No
isNEO3 = (DL.ShowMessageBox("", "Is Reader NEO3/ 4 project?", 0) == 1)
DL.SetWindowText("Black", "NEO3/ 4 project = " + ("Yes" if isNEO3 else "No"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

TAG84_0101 = ("Tag 84 = A000000333010101", "84 08 A0 00 00 03 33 01 01 01")
TAG84_0108 = ("Tag 84 = A000000333010108", "84 08 A0 00 00 03 33 01 01 08")

setup("Set default config", "Set default config", "04 00")
setup("Poll on Demand", "Poll on Demand", "01 00")
setup("Burst Off", "Burst Off" + sfx, "04 00")

# ---- Set common AID (CUP): only when this is NOT a NEO3/ 4 project
if not isNEO3:
    vp3300 = False
    if result and not isNEO2:
        vp3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
        DL.SetWindowText("Black", "VP3300 & F/W > v1.10 = " + ("Yes" if vp3300 else "No"))
    if isNEO2:
        setup("04-03 set group (04-00 set group 0)", "04-00 set group 0 (NEO2)", "04 00")
        setup("04-03 set group (04-03 set group E0)", "04-03 set group E0 (NEO2)", "04 00")
        vsfx = " (NEO2)"
    elif vp3300:
        setup("04-03 set group", "04-03 set group 6 (VP3300)", "04 00")
        vsfx = " (VP3300)"
    else:
        setup("04-03 set group", "04-03 set group 0", "04 00")
        vsfx = ""
    setup("04-02 set CUP AID - A000000333010101", "04-02 set CUP AID - A000000333010101" + vsfx, "04 00")
    setup("04-02 set CUP AID - A000000333010108", "04-02 set CUP AID - A000000333010108" + vsfx, "04 00")

# Docklight only checks Tag 84 here (the "02 23" check is commented out in AC203.pts)
card("02-40 IIN SAME card", "Click OK --> Tapped CUP IIN SAME card", "02-40", [TAG84_0101], (5000,))

setup("Set tag DFED48 = 08 (Prefer US Common Debit CUP)", "Set tag DFED48 = 08 (Prefer US Common Debit CUP)", "04 00")

card("02-40 DFED48 = 08, IIN SAME card", "Click OK --> Tapped CUP IIN SAME card", "02-40", [TAG84_0108], (5000,))
card("02-40 DFED48 = 08, IIN NOT SAME card", "Click OK --> Tapped CUP IIN NOT SAME card", "02-40", [TAG84_0101], (5000,), last=True)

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
