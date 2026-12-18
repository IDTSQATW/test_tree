#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM023 - Tri-color LED when loading keys (converted from PM023.pts)
# Objective: to verify LEDs' behavior when loading key.
# (no key: Tri-color LED flashes Red-Green-Amber; key loaded: it stops)
# Commands are the TIDs in PM023.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
YESNO = ""
LED_Q = "Tri-color LED flash 'Red-Green-Amber-' continuously?"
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
    # True if the pattern is in the data ("??" = any byte, as in Docklight)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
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


def key_step(title, sec, tid, expect, label, led_on):
    # Send a key command, check the response, then check the tri-color LED
    # (led_on = True: LED must flash Red-Green-Amber; False: it must not)
    section(sec)
    if not step(tid, expect, label):
        test_fail(title, [sec])
        return False
    time.sleep(0.5)
    if ask(LED_Q) != led_on:
        test_fail(title, [sec + ": " + LED_Q + " (must be " + ("Yes" if led_on else "No") + ")"])
        return False
    return True


def precondition(title):
    # Erase all keys: no key -> LED flashes Red-Green-Amber
    return key_step(title, "Erase All Keys...", "Erase All Keys", "83 00 00 00", "erase key ok", True)


def loadkey_KPK(title):
    section("Loading KPK key...")
    for tid in ["Load Plaintext KPK Component (the 1st)",
                "Load Plaintext KPK Component (the last)",
                "Load KPK"]:
        ok = step(tid, "80 00 00 00", "load kpk ok")
        time.sleep(0.5)
        if not ok:
            DL.SetWindowText("Red", tid + ": FAIL!")
            test_fail(title, [tid])
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def round1():
    t = "Load the last KPK component without the 1st -- ERROR"
    return (precondition(t) and
            key_step(t, "Load Plaintext KPK Component (the last) -- ERROR",
                     "Load Plaintext KPK Component (the last)", "80 0A", "80 0a", False))


def round2():
    t = "Load KPK without components -- ERROR"
    return (precondition(t) and
            key_step(t, "Load KPK -- ERROR", "Load KPK", "80 0B", "80 0b", False))


def round3():
    t = "Load KPK + ADMIN key"
    return (precondition(t) and loadkey_KPK(t) and
            key_step(t, "Loading ADMIN key...", "Vivopay Load Admin Key", "81 00 00 00", "dukpt ok", False))


def round4():
    t = "Load KPK + DUKPT key (key index 5)"
    return (precondition(t) and loadkey_KPK(t) and
            key_step(t, "Load DUKPT key (key index 5)", "Load DUKPT key (key index 5)", "81 00 00 00", "dukpt ok", False))


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM023")
result = True

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")    # TIMEOUT 3000 = Docklight pause 3000

section("F0-00 Set PMC Status (00 idle/ 00 sleep)")
result = step("F0-00 Set PMC Status (00 idle/ 00 sleep)", "F0 00 00 00", "F0 00")
if not result:
    setup_fail("F0-00 Set PMC Status (00 idle/ 00 sleep)")

# ---- Start test
ROUNDS = [("Load the last KPK component without the 1st -- ERROR", round1),
          ("Load KPK without components -- ERROR", round2),
          ("Load KPK + ADMIN key", round3),
          ("Load KPK + DUKPT key (key index 5)", round4)]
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
