#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM021 - ICC transaction in low-power mode, 61-01 Message ID (converted from PM021.pts)
# Objective: FUI-103 -- (Unplug USB cable) After sent cmd 60-10, reader returned cmd 61-01
# w/ incorrect Message ID 19 (USE MAGSTRIPE)
# Commands are the TIDs in PM021.txt (NGAT adds the ViVOtech2 header, length and CRC).
# 61-01 frames and the final 60-xx responses arrive after the first response (no new command
# sent); they are read with DL.GetResponse() in wait_rx(). NOTE: wait_rx() is not verified on a
# real NGAT setup yet.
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


def cancel():
    # 05-01 Cancel Transaction, TIMEOUT 10000 = Docklight wait for 05 00 (response ignored)
    send("05-01")


STATUS_63 = HDR + " 60 63 00 00"
RESP_6101 = "81 0B 1C"   # Docklight "61-01 resp" (raw bytes, no header)
RESP_6010 = (HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 "
             "5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 "
             "50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 "
             "## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01")
RESP_6011 = (HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 "
             "9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 "
             "9F 34 03 5F 03 02 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01")
RESP_6012 = (HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 "
             "9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 "
             "9F 34 03 5F 03 02 99 00 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## 9F 5B 00 FF EE 01 04 DF 30 01 01")


def atforicc(title):
    # ICC transaction: 60-10 > insert card > 60-11 > 60-12
    time.sleep(0.5)
    section("60-10 Contact Start Transaction")
    data = send("60-10")      # TIMEOUT 10000 = Docklight wait for 60-xx 63 status
    ok63 = report("60-xx 63 status", has(STATUS_63, data))
    ok61, data = wait_rx(RESP_6101, data, 10000, "61-01 resp")
    if not (ok63 and ok61):
        test_fail(title, [n for n, ok in [("60-xx 63 status", ok63), ("61-01 resp", ok61)] if not ok])
        cancel()
        return False
    time.sleep(3)
    DL.ShowMessageBox("Card", "Click OK, insert card (EMV Test Card, T=0)", 0)
    ok, data = wait_rx(RESP_6010, data, 20000, "60-10 00 10")
    time.sleep(1)
    if not ok:
        test_fail(title, ["60-10 00 10"])
        return False

    for tid, name, pat, label in [("60-11", "60-11 Contact Authenticate Transaction", RESP_6011, "60-11 00 04"),
                                  ("60-12", "60-12 Contact Apply Host Response", RESP_6012, "60-12 00 02")]:
        section(name)
        data = send(tid)
        ok = report("60-xx 63 status", has(STATUS_63, data))
        time.sleep(3)
        if not ok:
            test_fail(title, [tid + " 60-xx 63 status"])
            cancel()
            return False
        ok, data = wait_rx(pat, data, 20000, label)
        if not ok:
            test_fail(title, [label])
            return False
    return True


def run_check(title):
    # Wait 6 sec; the reader must NOT be in RUN mode
    DL.SetWindowText("Black", "Waiting for 6 sec...")
    time.sleep(6)
    if ask("Reader is RUN mode?"):
        test_fail(title, ["Reader is RUN mode? (after 6 sec: must be No)"])
        return False
    return True


def round1():
    t = "Idle 6 sec > ICC transaction"
    if not run_check(t):
        return False
    ok = atforicc(t)
    DL.ShowMessageBox("Notice", "[NOTICE] Do NOT remove card", 0)
    return ok


def round2():
    t = "Idle 6 sec (card inserted) > ICC transaction"
    if not run_check(t):
        return False
    DL.ShowMessageBox("Card", "Remove card, then click OK", 0)
    return atforicc(t)


def round3():
    t = "Remove card > idle 6 sec > 18-01 Ping"
    DL.ShowMessageBox("Card", "Remove card, then click OK", 0)
    if not run_check(t):
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        test_fail(t, ["18-01 Ping"])
        return False
    return True


def round4():
    # 25.5 sec -> sleep: 1st 18-01 gets no answer, 2nd 18-01 wakes the reader up
    t = "Idle 25.5 sec > sleep > wake up"
    DL.SetWindowText("Black", "Waiting for 25.5 sec...")
    time.sleep(25.5)
    if ask("Reader is RUN mode?"):
        test_fail(t, ["Reader is RUN mode? (after 25.5 sec: must be No)"])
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM021")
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

# ---- Start test
ROUNDS = [("Idle 6 sec > ICC transaction", round1),
          ("Idle 6 sec (card inserted) > ICC transaction", round2),
          ("Remove card > idle 6 sec > 18-01 Ping", round3),
          ("Idle 25.5 sec > sleep > wake up", round4)]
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
