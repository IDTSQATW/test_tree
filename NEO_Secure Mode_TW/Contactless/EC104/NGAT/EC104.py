#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC104 - Tap card with failed reads (2 beeps) then tap firmly; NEO2+: repeated 02-40 with amount 101 / 301 (converted from EC104.pts)
# Commands are the TIDs in EC104.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Commands and timeouts (same as in EC104.txt), used if SendCommand fails
TID_COMMANDS = {
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "02-40": ("IDG", "02 40 3C 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "04-03 set group 80 (MasterCard), DF8124 = 300": ("IDG", "04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 20 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 9F 53 01 00 DF EF 46 02 9F 41 DF EF 4F 02 9F 41 DF EF 4E 02 9F 41", 5000),
    "04-03 set group 90 (VISA), DFEE34 = 100": ("IDG", "04 03 DF EE 2D 01 90 9F 1A 02 08 40 5F 2A 02 08 40 5F 36 01 02 9F 35 01 15 9F 66 04 30 80 C0 00 DF EE 34 06 00 00 00 01 00 00 DF 81 26 06 00 00 00 00 60 00 9F 1B 04 00 00 1F 40 DF 5B 01 05 9F 33 03 E0 08 40 DF EC 2E 01 61 9F 40 05 80 00 00 00 00 9F 02 06 00 00 00 00 05 00", 5000),
    "02-40 w/ amount 101": ("IDG", "02 40 3C 9F 02 06 00 00 00 01 01 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02", 30000),
    "02-40 w/ amount 301": ("IDG", "02 40 3C 9F 02 06 00 00 00 03 01 00 9A 03 07 11 21 9F 21 03 10 15 20", 30000),
    "77-05": ("IDG", "77 05", 2000),
    "04-09": ("IDG", "04 09", 3000),
}

def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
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


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


frames = []          # replies of the last command, without display messages
watch = Stopwatch.StartNew()


def add_frame(reply):
    # 61-01 (display message) and 02-63 (contact reader) come before the answer: skip them
    if reply[30:35] not in ("61 01", "02 63"):
        frames.append(reply)


def exchange(tid):
    # Send a TID and keep its reply. True = answered within its TIMEOUT
    del frames[:]
    drain()
    protocol, body, timeout_ms = TID_COMMANDS.get(tid, ("", "", 0))
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
        if ok:
            sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - DL.nSpentTime)
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if not ok:
        return False
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_frame(" ".join(reply.upper().split()))
    while not frames and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms:
        reply = read_frame(100)
        if reply:
            add_frame(reply)
        else:
            time.sleep(0.01)
    return len(frames) > 0


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    exchange(tid)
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
            exchange("02-40")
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
                exchange(tid)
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
                exchange("77-05")
                time.sleep(20)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + name + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

# Always sent at the end, like Docklight (04-09 = delete all configurable groups; response not checked)
section("04-09")
exchange("04-09")
time.sleep(3)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
