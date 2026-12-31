#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC202 - CL common AID function (Discover) (converted from AC202.pts)
# Commands are the TIDs in AC202.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
TOTAL_ROUNDS = 4
rounds = [0]
replies = []     # replies of the last command
sent_at = 0      # when the last command was sent, in ms
watch = Stopwatch.StartNew()
# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Set default config": ("04 09", 8000),
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 02 00 9C 01 00 DF EF 37 01 02", 10000),
    "04-03 set group 3": ("04 03 FF E4 01 03 5F 2A 02 08 40 9F 09 02 01 00 9F 1A 02 08 40 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 40 05 A2 00 00 30 00 9C 01 00 9F 35 01 25 9F 1B 04 00 00 3A 98 9F 33 03 E0 E8 08 9F 66 04 B6 00 C0 00 FF F1 06 00 00 00 03 00 00 FF F4 03 01 07 01 FF F5 06 00 00 00 00 20 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 DF 74 01 00", 2000),
    "04-03 set group 0 (VP3300)": ("04 03 FF E4 01 00 5F 2A 02 08 40 9F 09 02 01 00 9F 1A 02 08 40 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 40 05 A2 00 00 30 00 9C 01 00 9F 35 01 25 9F 1B 04 00 00 3A 98 9F 33 03 E0 E8 08 9F 66 04 B6 00 C0 00 FF F1 06 00 00 00 03 00 00 FF F4 03 01 07 01 FF F5 06 00 00 00 00 20 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 DF 74 01 00", 2000),
    "04-03 set group B0 (NEO2)": ("04 03 DF EE 2D 01 B0 DF 81 22 05 FC E0 9C F8 00 DF 81 20 05 DC 00 00 20 00 DF 81 21 05 00 10 00 00 00 9F 1A 02 08 40 5F 2A 02 08 40 9F 09 02 01 00 DF 81 24 06 00 00 00 03 00 00 DF 81 23 06 00 00 00 01 50 00 DF 81 26 06 00 00 00 00 20 00 9F 1B 04 00 00 3A 98 DF EE 35 03 01 07 01 9F 33 03 E0 E8 08 9F 66 04 B6 00 C0 00 DF EE 74 01 03 DF EE 37 01 03 DF EE 44 02 05 FF 9F 35 01 22", 2000),
    "04-02 set Discover AID - A0000001523010": ("04 02 FF E4 01 03 9F 06 07 A0 00 00 01 52 30 10 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 03 02 20 03 02 01 03 02 09 03 FF EA 01 06", 2000),
    "04-02 set Discover AID - A0000001523010 (VP3300)": ("04 02 FF E4 01 00 9F 06 07 A0 00 00 01 52 30 10 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 00 02 20 00 02 01 00 02 09 00 FF EA 01 06", 2000),
    "04-02 set Discover AID - A0000001523010 (NEO2)": ("04 02 DF EE 2D 01 B0 9F 06 07 A0 00 00 01 52 30 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 06 06 00 B0 06 09 B0 DF EE 4D 01 74 DF EE 59 01 06 DF EE 53 01 02", 2000),
    "04-02 set Discover AID - A0000001524010": ("04 02 FF E4 01 03 9F 06 07 A0 00 00 01 52 40 10 FF E1 01 01 FF E2 01 0D FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 03 02 20 03 02 01 03 02 09 03 FF EA 01 06", 2000),
    "04-02 set Discover AID - A0000001524010 (VP3300)": ("04 02 FF E4 01 00 9F 06 07 A0 00 00 01 52 40 10 FF E1 01 01 FF E2 01 0D FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 00 02 20 00 02 01 00 02 09 00 FF EA 01 06", 2000),
    "04-02 set Discover AID - A0000001524010 (NEO2)": ("04 02 DF EE 2D 01 B0 9F 06 07 A0 00 00 01 52 40 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 06 06 00 B0 06 09 B0 DF EE 4D 01 74 DF EE 59 01 06 DF EE 53 01 02", 2000),
    "Set tag DFED48 = 04 (Prefer US Common Debit Discover)": ("04 00 DF ED 48 01 04", 2000),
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
        DL.SendIOCommand("IDG", body, timeout, 1)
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
    # limits: Docklight limit of each check in ms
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
        limit = 0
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
DL.SetWindowText("Blue", "TEST CASE: AC202")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

RESP_02 = ("02 23", HDR + " 02 ??")   # Docklight sequence "02 23" = header + 02 + any status
TAG84_523010 = ("Tag 84 = A0000001523010", "84 07 A0 00 00 01 52 30 10")
TAG84_524010 = ("Tag 84 = A0000001524010", "84 07 A0 00 00 01 52 40 10")

setup("Set default config", "Set default config", "04 00")
setup("Poll on Demand", "Poll on Demand", "01 00")
setup("Burst Off", "Burst Off" + sfx, "04 00")

# ---- Default setting
card("02-40 default setting, IIN SAME card", "Click OK --> Tap Discover IIN SAME card", "02-40",
     [RESP_02, TAG84_523010], (5000, 5000))

# ---- Set common AID (Discover); VP3300 1.01 Discover group is 0, 1.10 Discover group is 3
vp3300 = False
if result and not isNEO2:
    # Docklight vbYesNo: OK = Yes, Cancel = No
    vp3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. v1.01?", 0) == 1)
    DL.SetWindowText("Black", "VP3300 & F/W v1.01 = " + ("Yes" if vp3300 else "No"))
if isNEO2:
    vsfx = " (NEO2)"
elif vp3300:
    vsfx = " (VP3300)"
else:
    vsfx = ""
grp = "04-03 set group B0 (NEO2)" if isNEO2 else ("04-03 set group 0 (VP3300)" if vp3300 else "04-03 set group 3")
setup("04-03 set group", grp, "04 00")
setup("04-02 set Discover AID - A0000001523010", "04-02 set Discover AID - A0000001523010" + vsfx, "04 00")
setup("04-02 set Discover AID - A0000001524010", "04-02 set Discover AID - A0000001524010" + vsfx, "04 00")

card("02-40 common AID set, IIN SAME card", "Click OK --> Tap Discover IIN SAME card", "02-40",
     [RESP_02, TAG84_523010], (5000, 5000))

setup("Set tag DFED48 = 04 (Prefer US Common Debit Discover)", "Set tag DFED48 = 04 (Prefer US Common Debit Discover)", "04 00")

card("02-40 DFED48 = 04, IIN SAME card", "Click OK --> Tap Discover IIN SAME card", "02-40",
     [RESP_02, TAG84_524010], (5000, 5000))
card("02-40 DFED48 = 04, IIN NOT SAME card", "Click OK --> Tap Discover IIN NOT SAME card", "02-40",
     [RESP_02, TAG84_523010], (5000, 5000), last=True)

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
