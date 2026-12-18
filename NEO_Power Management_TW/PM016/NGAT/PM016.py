#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM016 - Power management in battery-low status with F0-00 + contact (ICC) transactions (converted from PM016.pts)
# Objective: to verify low-battery status w/ cmd F0-00
# Commands are the TIDs in PM016.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Docklight reads readerType/readerModel/fwVersion/... from Regress.Config2 but does not use them: no prompt needed.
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
rx_buf = [""]   # data collected by the last wait_unsolicited() call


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
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data.upper() + " ") is not None


def step(tid, expect, label):
    # Send a TID and check the response contains the expected frame
    DL.SendCommand(tid)
    ok = has(expect, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def no_response(tid, expect, label):
    # Send a TID and check the expected frame does NOT come back (reader is powered off)
    DL.SendCommand(tid)
    got = has(expect, " ".join(responses()))
    if got:
        DL.SetWindowText("Red", "[" + label + "] received, but the reader should be powered off")
    else:
        DL.SetWindowText("Green", "[" + label + "] not received (reader is powered off)")
    time.sleep(0.5)
    return not got


def wait_unsolicited(pattern, timeout_s, label, data=""):
    # Wait for data the reader sends without a new command (notification / late transaction result).
    # "data" = what was already received (e.g. responses() of the last command).
    # NOTE: uses DL.GetResponse() like QCM005.py; not verified on a real NGAT run for this case.
    t0 = time.time()
    while True:
        if has(pattern, data):
            rx_buf[0] = data
            DL.SetWindowText("Green", "[" + label + "] received")
            return True
        if time.time() - t0 >= timeout_s:
            rx_buf[0] = data
            if data.strip():
                DL.SetWindowText("Blue", data.strip())
            DL.SetWindowText("Red", "[" + label + "] not received")
            return False
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            data += " " + " ".join(str(r).upper().split())
        else:
            time.sleep(0.5)


def operator_yes(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def round_header(i, n, title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def step_fail(rnd, item):
    DL.fails = DL.fails + 1
    fail_log.append("[" + rnd + "] " + item + " FAIL, remaining steps skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def script_error(rnd, e):
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + rnd + "] Script error: " + str(e))
    DL.fails = DL.fails + 1


PING_OK = HDR + " 18 00 00 00 FA 83"                # 18 00
STATUS_63 = HDR + " 60 63 00 00 FF 0E"              # 60-xx 63 status (command accepted, result follows later)
DFEE26 = "DF EE 26 01 00"                            # dfee26
DFEF4C_4D = "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F"
R_60_10 = HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01"
R_60_11 = HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01"
R_60_12 = HDR + " 60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## 9F 5B 00 FF EE 01 04 DF 30 01 01"


def contact_step(rnd, title, tid, checks, card_prompt=None):
    # Send a 60-1x command: expect 60-63 status at once, then the final result (up to 20 s) and its tags.
    # The final result comes after the command response -> collected with DL.GetResponse() (unverified).
    section(title)
    DL.SendCommand(tid)
    data = " ".join(responses())
    if not has(STATUS_63, data):
        DL.SetWindowText("Red", "[60-xx 63 status] not received")
        step_fail(rnd, title + ": 60-xx 63 status")
        return False
    DL.SetWindowText("Green", "[60-xx 63 status] received")
    time.sleep(3)
    if card_prompt:
        DL.ShowMessageBox("Card", card_prompt, 0)
    missing = []
    for name, pat, tmo in checks:
        if not wait_unsolicited(pat, tmo, name, data):
            missing.append(name)
        data = rx_buf[0]
    if missing:
        DL.SetWindowText("Red", "** FAIL **")
        step_fail(rnd, title + ": " + ", ".join(missing))
        return False
    return True


def icc_round(rnd):
    # LLS -> 60-10 > insert card > 60-11 > 60-12 (contact transaction wakes the reader up)
    time.sleep(0.5)
    DL.SetWindowText("Black", "Waiting for 6 sec...")
    time.sleep(8)
    if not contact_step(rnd, "60-10 Contact Start Transaction", "60-10",
                        [("60-10 00 10", R_60_10, 20), ("dfee26", DFEE26, 2), ("dfef4c-4d", DFEF4C_4D, 2)],
                        "Click OK, insert card (EMV Test Card, T=0)"):
        return False
    if not contact_step(rnd, "60-11 Contact Authenticate Transaction", "60-11",
                        [("60-11 00 04", R_60_11, 20), ("DFEE26", DFEE26, 2)]):
        return False
    ok = contact_step(rnd, "60-12 Contact Apply Host Response", "60-12",
                      [("60-12 00 02", R_60_12, 20), ("DFEE26", DFEE26, 2)])
    DL.ShowMessageBox("Card", "Remove card, click OK", 0)
    return ok


def sleep_round(rnd):
    # Reader answers Ping after 6 sec, is powered off after 25.5 sec, next Ping wakes it up
    DL.SetWindowText("Black", "Waiting for 6 sec...")
    time.sleep(8)
    section("18-01 Ping")
    if not step("18-01 Ping", PING_OK, "18 00"):
        step_fail(rnd, "18-01 Ping")
        return False
    DL.SetWindowText("Black", "Waiting for 25.5 sec...")
    time.sleep(27)
    section("18-01 Ping")
    if not no_response("18-01 Ping", PING_OK, "18 00"):
        step_fail(rnd, "18-01 Ping while powered off (response received)")
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", PING_OK, "18 00"):
        step_fail(rnd, "18-01 Ping (wake up from power off)")
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM016")
result = True

# Ping (Docklight does not check this response)
DL.SendCommand("18-01 Ping")
time.sleep(3)

section("18-01 Ping")
# Docklight overwrites this result with the LED answer below, so it is only logged here
step("18-01 Ping", PING_OK, "18 00")

result = operator_yes("Does the Tri-color LED flash 'Green->Amber->' continuously? (Battery Low status)")
if not result:
    DL.SetWindowText("Red", "Run this case when battery is LOW status...")
    setup_fail("Battery Low status LED (operator answered No)")

for title, tid, expect, rxname, pause in [
        ("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", HDR + " F0 00 00 00 FB AA", "F0-00 ok resp", 1),
        ("F0-01 Get PMC Status", "F0-01 Get PMC Status", HDR + " F0 00 00 02 05 14 18 BB", "F0-01 ok resp", 0)]:
    if not result:
        break
    section(title)
    result = step(tid, expect, rxname)
    if not result:
        setup_fail(title)
    time.sleep(pause)

# ---- Start test: ICC transaction from LLS -> power off / wake up -> ICC transaction again
ROUNDS = [("ICC transaction from LLS", icc_round),
          ("LLS -> power off -> Ping wake up", sleep_round),
          ("ICC transaction from LLS (again)", icc_round)]
for i, (title, fn) in enumerate(ROUNDS):
    if not result:
        break
    round_header(i + 1, len(ROUNDS), title)
    try:
        result = fn(title)
        if result:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        result = False
        script_error(title, e)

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
