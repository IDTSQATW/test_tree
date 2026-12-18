#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM018 - Low-battery status with command F0-00 (converted from PM018.pts)
# Objective: to verify low-battery w/ cmd F0-00 test (run it when the battery is LOW)
# Commands are the TIDs in PM018.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Card data that arrives after the operator taps the card (no new command sent) is read
# with DL.GetResponse() in wait_rx(). NOTE: wait_rx() is not verified on a real NGAT setup yet.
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


def step_silent(tid, expect, label):
    # Send a TID; the reader must NOT answer (it is sleeping / powered off)
    if has(HDR + " " + expect, send(tid)):
        DL.SetWindowText("Red", "[" + label + "] received (the reader must not answer)")
        return False
    DL.SetWindowText("Green", "[" + label + "] not received (as expected)")
    return True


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


CARD_0223 = ("02 23 ?? ?? 11 FF EE 13 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 "
             "FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10")


def atforcl(title):
    # Activate Transaction (02-40, Docklight name "02-01") in low-power mode, then tap the VISA MSD card
    time.sleep(0.5)
    section("02-01 Activate Transaction Command")
    data = send("02-01")   # TIMEOUT 5500 = Docklight pause 5500 after the send
    if not ask("Reader is RUN mode?"):
        test_fail(title, ["Reader is RUN mode? (after 02-01)"])
        send("05-01")      # cancel transaction, TIMEOUT 1000 = Docklight pause 1000
        return False
    DL.ShowMessageBox("Card", "Click OK, tap VISA MSD card", 0)
    ok, data = wait_rx(HDR + " " + CARD_0223, data, 5000, "02 23")
    if not ok:
        test_fail(title, ["02 23 card data"])
    return ok


def idle_check(title, secs):
    # Wait, then the reader must NOT be in RUN mode any more
    DL.SetWindowText("Black", "Waiting for " + secs + " sec...")
    time.sleep(float(secs))
    if ask("Reader is RUN mode?"):
        test_fail(title, ["Reader is RUN mode? (after " + secs + " sec: must be No)"])
        return False
    return True


def round1():
    # 02-01 in low-power mode, tap card
    return atforcl("02-01 > tap card")


def round2():
    # 6 sec idle -> not RUN mode, reader still answers 18-01
    t = "Idle 6 sec > 18-01 Ping"
    if not idle_check(t, "6"):
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        test_fail(t, ["18-01 Ping"])
        return False
    return True


def round3():
    # 25.5 sec -> sleep: 1st 18-01 gets no answer, 2nd 18-01 wakes the reader up
    t = "Idle 25.5 sec > sleep > wake up"
    if not idle_check(t, "25.5"):
        return False
    section("18-01 Ping (reader is sleeping, no response expected)")
    if not step_silent("18-01 Ping", "18 00 00 00", "18 00"):
        test_fail(t, ["18-01 Ping (must not answer)"])
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        test_fail(t, ["18-01 Ping"])
        return False
    return True


def round4():
    # 02-01 again after wake-up, tap card
    return atforcl("02-01 after wake-up > tap card")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM018")
result = True

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")    # TIMEOUT 3000 = Docklight pause 3000

section("18-01 Ping")
result = step("18-01 Ping", "18 00 00 00", "18 00")
if not result:
    setup_fail("18-01 Ping")

if result:
    if not ask("Does the Tri-color LED flash 'Green->Amber->' continuously? (Battery Low status)"):
        DL.SetWindowText("Red", "Run this case when battery is LOW status...")
        setup_fail("Battery Low status (Tri-color LED Green->Amber)")
        result = False

if result:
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

# ---- Start test
ROUNDS = [("02-01 > tap card", round1),
          ("Idle 6 sec > 18-01 Ping", round2),
          ("Idle 25.5 sec > sleep > wake up", round3),
          ("02-01 after wake-up > tap card", round4)]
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
