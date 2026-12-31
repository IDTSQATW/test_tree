#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM002-2 - Power management: Standby0 = 5 sec (F0-04), wake-up to RUN by IDG cmd / ICC insert / USB plug-in,
# checked on a Type D and a Type F reader (converted from PM002-2.pts)
# Commands are the TIDs in PM002-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
# LED checks are operator confirmations: OK = Yes, Cancel = No.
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


# Commands and timeouts (same as in PM002-2.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 3000),
    "F0-04 Set Low Power Consumption 02 = 5 sec": ("IDG", "F0 04 02 00 05", 3000),
    "F0-05 Get Low Power Consumption Configuration": ("IDG", "F0 05", 3000),
    "04-0A": ("IDG", "04 0A", 3000),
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
    # (no extra pause after the step: power-management timing follows the Docklight pauses)
    exchange(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def step_none(tid, expect, label=None):
    # Send a TID and check the reader does NOT answer (it should be asleep / powered off)
    exchange(tid)
    got = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but no response is expected here")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (expected)")
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def ask_yes(text):
    # Docklight vbYesNo box whose answer is used: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


def check(rnd, title, tid, rxname):
    # One checked step; on failure record it for the summary
    section(title)
    ok = step(tid, RX[rxname], rxname)
    if not ok:
        DL.fails = DL.fails + 1
        fail_log.append("[" + rnd + "] " + title + " (expected " + rxname + ") FAIL, remaining steps skipped")
    return ok


def led_blinks(rnd, title):
    # "Does LED 0 blink?" -- No fails the step
    if ask_yes("Does LED 0 blink?"):
        DL.SetWindowText("Green", "[" + title + "] LED 0 blinks")
        return True
    DL.SetWindowText("Red", "[" + title + "] LED 0 does not blink")
    DL.fails = DL.fails + 1
    fail_log.append("[" + rnd + "] " + title + ": LED 0 did not blink FAIL, remaining steps skipped")
    return False


# Expected responses (Docklight receive sequences, header and CRC removed)
RX = {
    "18 00": "18 00 00 00",
    "F0 00": "F0 00 00 00",
    "Standby0 - 5 sec": "F0 00 00 09 04 00 00 00 05 00 00 00 00",
}

PING = "18-01 Ping"
ROUNDS = [
    ("Type D reader", "Take Type D reader, plug-in USB cable in USB Female --> Click OK"),
    ("Type F reader", "Take Type F reader, Plug-in USB cable in USB Female --> Click OK"),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM002-2")
result = True

for i, (rnd, prompt) in enumerate(ROUNDS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), rnd))
    try:
        DL.ShowMessageBox("", prompt, 0)
        if not result:
            DL.SetWindowText("Red", "Skipped: an earlier step failed")
        # Ping first (Docklight does not check this response), then wait 1 s
        exchange(PING)
        time.sleep(1)

        if result:
            result = check(rnd, "F0-04 Set Low Power Consumption 02 = 5 sec", "F0-04 Set Low Power Consumption 02 = 5 sec", "F0 00")
            time.sleep(0.5)
        if result:
            result = check(rnd, "F0-05 Get Low Power Consumption Configuration", "F0-05 Get Low Power Consumption Configuration", "Standby0 - 5 sec")
        if result:
            result = check(rnd, "18-01 Ping", PING, "18 00")

        if result:     # IDG CMD can change to RUN (USB-C female)
            DL.ShowMessageBox("", "Wait & Make sure LED 0 did not blink --> click OK", 0)
            title = "18-01 Ping #IDG CMD can change to RUN (USB-C female)"
            result = check(rnd, title, PING, "18 00")
            if result:
                result = led_blinks(rnd, title)

        if result:     # ICC Card Inserted can change to RUN
            DL.ShowMessageBox("", "Wait & Make sure LED 0 did not blink --> click OK", 0)
            section("ICC card inserted")
            DL.ShowMessageBox("", "Click OK -> insert ICC card", 0)
            result = led_blinks(rnd, "ICC card inserted")
            DL.ShowMessageBox("", "Remove card --> Click OK", 0)
            DL.SetWindowText("Black", "## Done")

        if i == 1:     # For type F reader only
            if result:     # IDG CMD can change to RUN (USB-C male)
                DL.ShowMessageBox("", "Unplug USB cable from USB female, plug-in USB cable in USB Male --> Click OK", 0)
                DL.ShowMessageBox("", "Wait & Make sure LED 0 did not blink --> click OK", 0)
                title = "18-01 Ping #IDG CMD can change to RUN  (USB-C male)"
                result = check(rnd, title, PING, "18 00")
                if result:
                    result = led_blinks(rnd, title)

            if result:     # USB-C female plug-in can change to RUN
                DL.ShowMessageBox("", "Wait & Make sure LED 0 did not blink --> click OK", 0)
                section("USB-C female plug-in")
                DL.ShowMessageBox("", "Click OK -> plug-in USB cable in USB female", 0)
                result = led_blinks(rnd, "USB-C female plug-in")
                DL.SetWindowText("Black", "## Done")

        if result:
            DL.SetWindowText("Green", rnd + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + rnd + "] Script error: " + str(e))
        DL.fails = DL.fails + 1

    # Set to default (always sent, response not checked, like Docklight)
    section(">>>>>>>>>>>>>>>>>> set to default >>>>>>>>>>>>>>>>>>")
    try:
        exchange("04-0A")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
    time.sleep(2)
    DL.SetWindowText("Black", ">>>>>>>>>>>>>>>>>> end >>>>>>>>>>>>>>>>>>")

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
