#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-8 - Power management: F0-00, 02-40/02-01 MSR swipe wakes the reader from LLS (converted from PM003-8.pts)
# Commands are the TIDs in PM003-8.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


def norm(s):
    return " ".join(str(s).upper().split())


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
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    DL.SendCommand(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def step_no_resp(tid, expect, label=None):
    # Send a TID while the reader should be in sleep mode: PASS if HDR + expect is NOT received
    DL.SendCommand(tid)
    got = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but the reader should be in sleep mode")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (reader is in sleep mode)")
    time.sleep(0.5)
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def wait(sec):
    DL.SetWindowText("Black", "Waiting for " + str(sec) + " sec...")
    time.sleep(sec)


def fail(item, detail="FAIL"):
    # A test step failed: count it and skip the remaining steps (as Docklight does)
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + detail + ", remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(question):
    # Docklight Yes/No box: OK = Yes, Cancel = No
    yes = (DL.ShowMessageBox("", question, 0) == 1)
    DL.SetWindowText("Black", question + " -> " + ("Yes" if yes else "No"))
    return yes


def check_operator(question, expect_yes, item):
    # Operator confirmation (LED / RUN mode check); FAIL if the answer is not the expected one
    yes = ask(question)
    if yes == expect_yes:
        DL.SetWindowText("Green", "[" + item + "] PASS")
        return True
    fail(item, "operator answered " + ("Yes" if yes else "No") + " (expected " + ("Yes" if expect_yes else "No") + ")")
    return False


def wait_card_data(expect, timeout_ms, label):
    # The card data arrives after the operator swipes/taps, i.e. after the command itself timed out.
    # Check the command's own responses first, then poll DL.GetResponse() until timeout.
    # NOTE: the DL.GetResponse() path is not verified on hardware yet.
    data = " ".join(responses())
    end = time.time() + timeout_ms / 1000.0
    while not has(HDR + " " + expect, data) and time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r is not None and str(r).strip() != "":
            data = data + " " + norm(r)
        else:
            time.sleep(0.1)
    ok = has(HDR + " " + expect, data)
    if data.strip():
        DL.SetWindowText("Black", data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def summary(result):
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



def activate_msr(df7d_tid, cmd, resp, item):
    # DF7D = 01 + 2x 02-40, or DF7D = 00 + 2x 02-01; the reader must wake up to RUN mode, then swipe Discover twice
    section(df7d_tid)
    if not step(df7d_tid, "04 00 ?? ??", "04 00"):
        fail(item + ": " + df7d_tid)
        return False
    time.sleep(1)
    for k in [1, 2]:
        time.sleep(0.5)
        section(cmd + " Activate Transaction Command (" + str(k) + "/2)")
        # TIMEOUT 6000 in the .txt = Docklight "dl.pause 6000" after sending (no response before the swipe)
        DL.SendCommand(cmd)
        if not ask("Reader is RUN mode?"):
            DL.SendCommand("05-01")
            fail(item + ": " + cmd + " (" + str(k) + "/2)", "reader not in RUN mode after " + cmd)
            return False
        if k == 1:
            DL.ShowMessageBox("Card", "Click OK, swipe Discover", 0)
        else:
            DL.ShowMessageBox("Card", "Click OK, swipe Discover via contrary direction", 0)
        if not wait_card_data(resp, 10000, cmd + " resp"):
            fail(item + ": " + cmd + " (" + str(k) + "/2)", cmd + " resp FAIL")
            return False
        time.sleep(2)
    return True


def ping_sleep(item):
    # Idle -> sleep: ping answers after 7 sec, no answer after a further 27 sec (sleep), next ping wakes the reader
    wait(7)
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        fail(item + ": 18-01 Ping (after 7 sec)")
        return False
    wait(27)
    section("18-01 Ping (reader in sleep mode: no response expected)")
    if not step_no_resp("18-01 Ping", "18 00 00 00", "18 00"):
        fail(item + ": 18-01 Ping in sleep mode", "response received")
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", "18 00 00 00", "18 00"):
        fail(item + ": 18-01 Ping (wake up)")
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-8")
DL.SetWindowText("Black", "Objective: cmd F0-00 test (02-40 / 02-01 MSR swipe wakes the reader from LLS)")
result = True

DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: set PMC status (idle 05h / sleep 14h) and read it back
section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
if not result:
    setup_fail("F0-00 Set PMC Status")
time.sleep(1)

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- 4 rounds: 2x (DF7D=01, 02-40 x2), 2x (DF7D=00, 02-01 x2), each followed by the sleep/ping check
RESP_0240 = "02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 23 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 36 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08"
RESP_0201 = "02 00 ?? ?? 41 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 25 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08"
ROUNDS = [
    ("DF7D = 01", "02-40", RESP_0240),
    ("DF7D = 01", "02-40", RESP_0240),
    ("DF7D = 00", "02-01", RESP_0201),
    ("DF7D = 00", "02-01", RESP_0201),
]
for i, (df7d, cmd, resp) in enumerate(ROUNDS):
    if not result:
        break
    item = "Round %d" % (i + 1)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s / %s ====================" % (i + 1, len(ROUNDS), df7d, cmd))
    try:
        time.sleep(6)
        result = activate_msr(df7d, cmd, resp, item)
        if result:
            result = ping_sleep(item)
        if result:
            DL.SetWindowText("Green", item + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + item + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# ---------------- Result ----------------
summary(result)
