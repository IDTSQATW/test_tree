#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AC201 - CL common AID function (MasterCard) (converted from AC201.pts)
# Commands are the TIDs in AC201.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    "Set default config": ("04 09", 10000),
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "04-03 set group 1": ("04 03 FF E4 01 01 9F 03 06 00 00 00 00 00 00 9F 53 01 00 9F 6D 02 00 01 FF F2 08 30 30 30 30 30 30 30 30 9A 03 FF FF FF 9F 21 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 1C 08 00 00 00 00 00 00 00 00 9F 33 03 00 08 E8 9F 35 01 22 9F 40 05 60 00 00 10 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 00 DF 28 03 00 08 E8 DF 29 03 00 60 E8 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 9F 39 01 91 9F 1D 08 6C FF 00 00 00 00 00 00", 2000),
    "04-03 set group 5": ("04 03 FF E4 01 05 9F 03 06 00 00 00 00 00 00 9F 53 01 00 9F 6D 02 00 01 FF F2 08 30 30 30 30 30 30 30 30 9A 03 FF FF FF 9F 21 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 1C 08 00 00 00 00 00 00 00 00 9F 33 03 00 08 E8 9F 35 01 22 9F 40 05 60 00 00 10 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 28 03 00 08 E8 DF 29 03 00 40 E8 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 9F 39 01 91 9F 1D 08 40 FF 80 00 00 00 00 00", 2000),
    "04-03 set group 80 (NEO2)": ("04 03 DF EE 2D 01 80 5F 57 00 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 DF 81 32 02 00 00 DF 81 33 02 09 60 DF 81 34 02 0F A0 DF 81 35 02 0F A0 DF 81 36 02 0F A0 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 30 9F 6D 02 00 01 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 2C 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 00 80 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 60 00 DF 81 1F 01 08 DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 22 05 F4 50 84 80 0C 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 22 DF EE 37 01 03 DF EE 38 01 00 DF EE 44 02 00 01 DF EE 0F 01 01", 2000),
    "04-03 set group 85 (NEO2)": ("04 03 DF EE 2D 01 85 5F 57 00 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 40 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 DF 81 32 02 00 14 DF 81 33 02 09 60 DF 81 34 02 0F A0 DF 81 35 02 0F A0 DF 81 36 02 0F A0 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 30 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 01 00 DF 81 23 06 00 00 00 00 80 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 60 00 DF 81 1F 01 08 DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 22 05 F4 50 84 80 0C 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 40 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 37 01 03 DF EE 38 01 00 DF EE 44 02 00 01 DF EE 0F 01 01", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 02 00 9C 01 00 DF EF 37 01 02", 10000),
    "04-02 set MC AID - A0000000041010": ("04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 01 02 20 01 02 01 01 02 09 01 FF EA 01 02", 2000),
    "04-02 set MC AID - A0000000041010 (NEO2)": ("04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 80 02 01 80 02 09 80 02 17 80 02 20 80 DF EE 59 01 02 DF EE 4D 01 74", 2000),
    "04-02 set MC AID - A0000000042203": ("04 02 FF E4 01 05 9F 06 07 A0 00 00 00 04 22 03 FF E1 01 01 FF E2 01 03 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 01 02 20 01 02 01 01 02 09 01 FF EA 01 02", 2000),
    "04-02 set MC AID - A0000000042203 (VP3300)": ("04 02 FF E4 01 05 9F 06 07 A0 00 00 00 04 22 03 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 05 02 20 05 02 01 05 02 09 05 FF EA 01 02", 2000),
    "04-02 set MC AID - A0000000042203 (NEO2)": ("04 02 DF EE 2D 01 85 9F 06 07 A0 00 00 00 04 22 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 03 02 00 85 DF EE 59 01 02 DF EE 4D 01 74", 2000),
    "Set tag DFED48 = 02 (Prefer US Common Debit MasterCard)": ("04 00 DF ED 48 01 02", 2000),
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
DL.SetWindowText("Blue", "TEST CASE: AC201")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

RESP_02 = ("02 23", HDR + " 02 23")
TAG84_041010_01 = ("Tag 84 = A0000000041010 01", "84 08 A0 00 00 00 04 10 10 01")
TAG84_041010 = ("Tag 84 = A0000000041010", "84 07 A0 00 00 00 04 10 10")
TAG84_042203 = ("Tag 84 = A0000000042203", "84 07 A0 00 00 00 04 22 03")

setup("Set default config", "Set default config", "04 00")
setup("Poll on Demand", "Poll on Demand", "01 00")
setup("Burst Off", "Burst Off" + sfx, "04 00")

# ---- 04-03 set group (VP3300 1.10 MC groups are 1, 5)
vp3300 = False
if result and not isNEO2:
    # Docklight vbYesNo: OK = Yes, Cancel = No
    vp3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
    DL.SetWindowText("Black", "VP3300 & F/W > v1.10 = " + ("Yes" if vp3300 else "No"))
if isNEO2:
    setup("04-03 set group 80 (NEO2)", "04-03 set group 80 (NEO2)", "04 00")
    setup("04-03 set group 85 (NEO2)", "04-03 set group 85 (NEO2)", "04 00")
else:
    setup("04-03 set group 1", "04-03 set group 1", "04 00")
    setup("04-03 set group 5", "04-03 set group 5", "04 00")

# ---- Default setting
card("02-40 default setting, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_041010_01], (5000, 5000))

# ---- Set common AID (MC)
setup("04-02 set MC AID - A0000000041010", "04-02 set MC AID - A0000000041010" + sfx, "04 00")
if isNEO2:
    aid2 = "04-02 set MC AID - A0000000042203 (NEO2)"
elif vp3300:
    aid2 = "04-02 set MC AID - A0000000042203 (VP3300)"
else:
    aid2 = "04-02 set MC AID - A0000000042203"
setup("04-02 set MC AID - A0000000042203", aid2, "04 00")

card("02-40 common AID set, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_041010_01], (5000, 5000))

setup("Set tag DFED48 = 02 (Prefer US Common Debit MasterCard)", "Set tag DFED48 = 02 (Prefer US Common Debit MasterCard)", "04 00")

card("02-40 DFED48 = 02, IIN SAME card", "Click OK --> Tapped MasterCard IIN SAME card", "02-40",
     [RESP_02, TAG84_042203], (5000, 2000))
card("02-40 DFED48 = 02, IIN NOT SAME card", "Click OK --> Tapped MasterCard IIN NOT SAME card", "02-40",
     [RESP_02, TAG84_041010], (5000, 2000), last=True)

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
