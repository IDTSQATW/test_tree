#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM019-1 - LEDs during an ICC transaction started in low-power mode (converted from PM019-1.pts)
# Objective: to verify LEDs' behavior during ICC transaction (LLS > 60-10 > insert card > 60-11 > 60-12)
# Commands are the TIDs in PM019-1.txt (NGAT adds the ViVOtech2 header, length and CRC).
# The final 60-xx response arrives after the 60 63 status response (no new command sent);
# it is read with DL.GetResponse() in wait_rx(). NOTE: wait_rx() is not verified on a real NGAT setup yet.
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
YESNO = ""
fail_log = []   # failed items, shown in the final summary


def norm(r):
    # Response as an upper-case "XX XX ..." string
    if r is None:
        return ""
    return " ".join(str(r).upper().split())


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
        out.append(norm(r))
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


def send(tid):
    # Send a TID and return all responses received within its TIMEOUT
    DL.SendCommand(tid)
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


def wait_rx(pattern, data, timeout_ms, label):
    # Docklight WaitForSequence on data that arrives later without a new command:
    # read it with DL.GetResponse() until the pattern is found or the timeout expires.
    end = time.time() + timeout_ms / 1000.0
    last = ""
    while not has(pattern, data) and time.time() < end:
        try:
            r = norm(DL.GetResponse())
        except Exception:
            r = ""
        if r and r != last:
            DL.SetWindowText("Black", "RX: " + r)
            data = data + " " + r
            last = r
        time.sleep(0.2)
    return report(label, has(pattern, data)), data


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


def cancel():
    # 05-01 Cancel Transaction, TIMEOUT 2000 = Docklight pause 2000 (response ignored)
    send("05-01")


def led_error(title, question):
    DL.SetWindowText("Red", "LEDs -> ERROR!")
    test_fail(title, [question])


STATUS_63 = HDR + " 60 63 00 00"
FLASH_AMBER = "LED 0 is flashing quickly & tri-color LED is flashed Amber continuously?"


def round1():
    t = "60-10 Contact Start Transaction"
    section(t)
    data = send("60-10")      # TIMEOUT 10000 = Docklight wait for 60-xx 63 status
    if not report("60-xx 63 status", has(STATUS_63, data)):
        test_fail(t, ["60-xx 63 status"])
        cancel()
        return False
    time.sleep(3)
    q = "LED 0 is steady ON & tri-color LED is OFF"
    if not ask(q):
        led_error(t, q)
        cancel()
        return False
    DL.ShowMessageBox("Card", "Click OK, insert card (EMV Test Card, T=0)", 0)
    ok, data = wait_rx(HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 10", data, 20000, "60-10 00 10")
    if not ok:
        test_fail(t, ["60-10 00 10"])
        return False
    if not ask(FLASH_AMBER):
        led_error(t, FLASH_AMBER)
        cancel()
        return False
    return True


def round2():
    t = "60-11 Contact Authenticate Transaction"
    section(t)
    data = send("60-11")
    if not report("60-xx 63 status", has(STATUS_63, data)):
        time.sleep(3)
        test_fail(t, ["60-xx 63 status"])
        cancel()
        return False
    time.sleep(3)
    ok, data = wait_rx(HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 04", data, 20000, "60-11 00 04")
    if not ok:
        test_fail(t, ["60-11 00 04"])
        cancel()
        return False
    if not ask(FLASH_AMBER):
        led_error(t, FLASH_AMBER)
        cancel()
        return False
    return True


def round3():
    t = "60-12 Contact Apply Host Response"
    section(t)
    data = send("60-12")
    if not report("60-xx 63 status", has(STATUS_63, data)):
        time.sleep(3)
        test_fail(t, ["60-xx 63 status"])
        cancel()
        return False
    time.sleep(3)
    ok, data = wait_rx(HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 02", data, 20000, "60-12 00 02")
    if not ok:
        test_fail(t, ["60-12 00 02"])
        cancel()
        return False
    q = "LED 0 is idle status & tri-color LED is lit Green 2 sec?"
    ok = ask(q)
    if not ok:
        led_error(t, q)
    DL.ShowMessageBox("Card", "Remove card, click OK", 0)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM019-1")
result = True

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")    # TIMEOUT 3000 = Docklight pause 3000

section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
if not result:
    setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")
time.sleep(1)

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test: LLS > 60-10 > insert card > 60-11 > 60-12
ROUNDS = [("60-10 Contact Start Transaction", round1),
          ("60-11 Contact Authenticate Transaction", round2),
          ("60-12 Contact Apply Host Response", round3)]
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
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
