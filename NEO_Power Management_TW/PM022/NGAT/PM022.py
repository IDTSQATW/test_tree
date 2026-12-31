#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM022 - LEDs when a swipe passes / fails (converted from PM022.pts)
# Objective: to verify LEDs' behavior if swipe card passed/ failed
# Commands are the TIDs in PM022.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
YESNO = ""
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in PM022.txt), used if SendCommand fails
TID_COMMANDS = {
    "18-01 Ping": ("IDG", "18 01", 3000),
    "F0-00 Set PMC Status (00 idle/ 00 sleep)": ("IDG", "F0 00 00 00", 2000),
    "02-40": ("IDG", "02 40 1E 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 31000),
    "60-10": ("IDG", "60 10 01 00 1E 00 1E 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 32000),
    "05-01": ("IDG", "05 01", 1500),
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


def norm(r):
    # Response as an upper-case "XX XX ..." string
    if r is None:
        return ""
    return " ".join(str(r).upper().split())


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, as in Docklight)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def send(tid):
    # Send a TID and return all responses received within its TIMEOUT
    exchange(tid)
    return " ".join(responses())


def report(name, ok):
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    ok = report(label if label else expect, has(HDR + " " + expect, send(tid)))
    time.sleep(0.5)
    return ok


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    yes = (DL.ShowMessageBox("Check", text + YESNO, 0) == 1)
    DL.SetWindowText("Black", text + " -> " + ("Yes" if yes else "No"))
    return yes


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def test_fail(title, items):
    DL.fails = DL.fails + 1
    fail_log.append("[" + title + "] " + ", ".join(items) + " FAIL")
    for item in items:
        DL.SetWindowText("Red", item + ": FAIL")
    DL.SetWindowText("Red", "** FAIL **")


LED_PASS = "Do u find '4 Green LEDs flash once/ Tri-color LED flash Green 2 sec/ 1 long beep'?"
LED_FAIL = "Do u find 'Tri-color LED flash Red 2 sec'?"


def swipe(title, prompt, tid, sec_name, expect, label, question, pause):
    # Operator swipes the IDT test card, the command response must arrive, then check the LEDs
    DL.ShowMessageBox("Card", prompt, 0)
    section(sec_name)
    ok = step(tid, expect, label)       # TIMEOUT 31000/ 32000 = Docklight wait
    time.sleep(pause)
    if not ok:
        test_fail(title, [label])
        return False
    if not ask(question):
        test_fail(title, [question])
        return False
    return True


def round1():
    return swipe("02-40 > swipe card (pass)", "Click OK, swipe IDT test card", "02-40",
                 "02-40 Activate Transaction Command", "02 00 ?? ??", "02 00", LED_PASS, 1.5)


def round2():
    return swipe("60-10 > swipe card (pass)", "Click OK, swipe IDT test card", "60-10",
                 "60-10 Contact Start Transaction", "60 ??", "60 00", LED_PASS, 1.5)


def round3():
    return swipe("02-40 > swipe card (fail)", "Click OK, swipe IDT test card but FAILED", "02-40",
                 "02-40 Activate Transaction Command", "02 ??", "02 xx", LED_FAIL, 0)


def round4():
    t = "60-10 > swipe card (fail)"
    DL.ShowMessageBox("Card", "Click OK, swipe IDT test card but FAILED", 0)
    section("60-10 Contact Start Transaction")
    if not step("60-10", "60 ??", "60 00"):
        test_fail(t, ["60 00"])
        return False
    ok = ask(LED_FAIL)
    if not ok:
        test_fail(t, [LED_FAIL])
    # Docklight sends 05-01 after the LED question (whatever the answer)
    section("05-01 Cancel Transaction")
    send("05-01")       # TIMEOUT 1500 = Docklight pause 1500 (response ignored)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM022")
result = True

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")    # TIMEOUT 3000 = Docklight pause 3000

section("F0-00 Set PMC Status (00 idle/ 00 sleep)")
result = step("F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0 00 ?? ??", "F0 00")
if not result:
    setup_fail("F0-00 Set PMC Status (00 idle/ 00 sleep)")

# ---- Start test
ROUNDS = [("02-40 > swipe card (pass)", round1),
          ("60-10 > swipe card (pass)", round2),
          ("02-40 > swipe card (fail)", round3),
          ("60-10 > swipe card (fail)", round4)]
reached4 = False
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    if fn == round4:
        reached4 = True
    try:
        result = fn()
        if result:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)

# ---- Clean-up: the test stopped before round 4, cancel the transaction (response ignored)
if not reached4:
    section("05-01 Cancel Transaction (clean-up)")
    try:
        send("05-01")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))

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
