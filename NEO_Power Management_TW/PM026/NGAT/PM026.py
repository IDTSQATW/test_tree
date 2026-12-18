#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM026 - 02-40 > LLS (sleep) > swipe card, 3 card types x 3 (converted from PM026.pts)
# Commands are the TIDs in PM026.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # True if the pattern is in the data ("??" = any byte, "##" = zero or one byte, as in Docklight)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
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


def wait_data(expect, label):
    # Wait for data that arrives after the command response (card read after the operator action).
    # Checks the responses of the last command first, then reads further frames with DL.GetResponse().
    # NOTE: unverified on real NGAT (same DL.GetResponse() pattern as QCM005.py)
    pat = HDR + " " + expect
    data = " ".join(responses())
    tries = 0
    while not has(pat, data) and tries < 10:
        tries += 1
        r = DL.GetResponse()
        if r is None or str(r).strip() == "":
            break
        r = " ".join(str(r).upper().split())
        DL.SetWindowText("Blue", r)
        data = data + " " + r
    ok = has(pat, data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM026")
result = True

# Ping the reader (Docklight does not check the response)
section("18-01 Ping")
DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: idle 05 / sleep 14 (sec)
section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
time.sleep(1)
if not result:
    setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test: wait for sleep, 02-40 wakes the reader up, swipe the card
# Expected 02-40 card data (Docklight receive sequences "02 xx-1/2/3", CRC not included)
CARDS = {
    1: ("Click OK, swipe Discover card (PAN=xxxx....0125)", "02 xx-1",
        "02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 23 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 36 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08"),
    2: ("Click OK, swipe JIS 2 card", "02 xx-2",
        "02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08"),
    3: ("Click OK, swipe ISO 4909 (Tracks 2 + 3 only)", "02 xx-3",
        "02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 A8 02 A2 00 80 37 00 28 69 86 00 3B 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 34 39 31 32 31 32 30 30 37 37 37 30 37 37 36 30 38 37 37 37 3F 3F 3B 39 39 36 32 32 35 38 38 37 33 31 35 33 37 32 33 33 30 3D 31 35 36 31 35 36 30 35 30 30 30 35 30 30 30 30 30 30 31 30 31 35 36 30 38 37 37 37 32 31 34 30 30 30 30 34 39 31 32 30 3D 37 33 31 35 33 37 32 33 33 30 3D 30 30 30 30 30 30 30 30 30 3D 30 38 30 30 30 30 30 30 37 33 31 30 30 30 30 30 30 30 30 30 30 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08"),
}
ROUNDS = [(ct, j) for ct in (1, 2, 3) for j in (1, 2, 3)]
for n, (cardtype, j) in enumerate(ROUNDS):
    if not result:
        # Docklight skips the remaining rounds after a failure
        break
    prompt, label, expect = CARDS[cardtype]
    name = "CardType %d - swipe %d" % (cardtype, j)
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (n + 1, len(ROUNDS), name))
    try:
        DL.SetWindowText("Black", "Waiting for 8 sec (reader enters sleep)...")
        time.sleep(8)
        section("02-40 Activate Transaction Command")
        # TIMEOUT 5500 in PM026.txt = Docklight "Waiting for 5.5 sec..." (no response expected yet)
        DL.SendCommand("02-01")
        if not ask("Reader is RUN mode?"):
            result = False
            DL.SetWindowText("Red", "Reader is not in RUN mode: ** FAIL **")
            fail_log.append("[" + name + "] Reader is RUN mode after 02-40 FAIL")
            DL.SendCommand("05-01")
            time.sleep(1)
        else:
            DL.ShowMessageBox("Card", prompt, 0)
            result = wait_data(expect, label)
            if not result:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + name + "] " + label + " card data FAIL")
                DL.SendCommand("05-01")
                time.sleep(1)
        if not result:
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", name + ": PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + name + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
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
