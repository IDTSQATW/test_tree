#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM019 - Tri-color LED with ICC power on/off by 2C-12/ 2C-18 (converted from PM019.pts)
# Objective: to verify JIRA issue FUI-90: Tri-Color LED did not be turned on as correct status
# when ICC power was ON or OFF (control by cmd 2C-12/ 2C-18).
# Commands are the TIDs in PM019.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def round1():
    # Card inserted in low-power mode: tri-color LED must stay OFF
    t = "Insert card"
    if ask("Insert any test card, tri-color LED is ON?"):
        test_fail(t, ["Insert any test card, tri-color LED is ON? (must be No)"])
        return False
    return True


def round2():
    # Pass-through mode, ICC power on (2C-12): tri-color LED flashes Amber
    t = "2C-12 Get ATR (ICC power on)"
    section("2C-01 PassThrough START")
    if not step("2C-01 PassThrough-----START", "2C 00 00 00", "2C 00"):
        test_fail(t, ["2C-01 PassThrough START"])
        return False
    section("2C-12 Get ATR (ICC)")
    data = send("2C-12 Get ATR (ICC)")   # TIMEOUT 1500 = Docklight pause 500 + wait 1000
    missing = []
    if not report("2C-12 ok resp", has(HDR + " 2C 00 ?? ??", data)):
        missing.append("2C-12 ok resp")
    if not report("2C-12 90 00", has("90 00", data)):
        missing.append("2C-12 90 00")
    if missing:
        test_fail(t, missing)
        send("2C-18 Contact Power Off (ICC)")   # response ignored
        return False
    if not ask("Tri-color LED flash Amber continuously?"):
        test_fail(t, ["Tri-color LED flash Amber continuously?"])
        return False
    return True


def round3():
    # ICC power off (2C-18): tri-color LED lights Green 2 sec
    t = "2C-18 Contact Power Off (ICC)"
    section("2C-18 Contact Power Off (ICC)")
    ok = step("2C-18 Contact Power Off (ICC)", "2C 00 00 00", "2C 00")
    if not ok:
        test_fail(t, ["2C-18 Contact Power Off (ICC)"])
    elif not ask("Tri-color LED light Green 2 sec?"):
        test_fail(t, ["Tri-color LED light Green 2 sec?"])
        ok = False
    DL.ShowMessageBox("Card", "Remove card, click OK", 0)
    return ok


def round4():
    t = "2C-01 PassThrough STOP"
    stop_sent[0] = True
    section("2C-01 PassThrough STOP")
    if not step("2C-01 PassThrough-----STOP", "2C 00 00 00", "2C 00"):
        test_fail(t, ["2C-01 PassThrough STOP"])
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM019")
result = True
stop_sent = [False]   # 2C-01 STOP already sent by round 4

# ---- Pre-condition
section("18-01 Ping (wake up, response ignored)")
send("18-01 Ping")
time.sleep(1)         # TIMEOUT 2000 + 1 s = Docklight pause 3000

section("18-01 Ping")
result = step("18-01 Ping", "18 00 00 00", "18 00")
time.sleep(1)
if not result:
    setup_fail("18-01 Ping")

# ---- Start test
ROUNDS = [("Insert card", round1),
          ("2C-12 Get ATR (ICC power on)", round2),
          ("2C-18 Contact Power Off (ICC)", round3),
          ("2C-01 PassThrough STOP", round4)]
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

# ---- Clean-up: leave pass-through mode if the test stopped early (response ignored)
if not result and not stop_sent[0]:
    section("2C-01 PassThrough STOP (clean-up)")
    try:
        send("2C-01 PassThrough-----STOP")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))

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
