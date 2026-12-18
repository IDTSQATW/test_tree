#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM017 - Power management in battery-low status with F0-00 + MSR transactions (converted from PM017.pts)
# Objective: to verify low-battery w/ cmd F0-00 test
# Commands are the TIDs in PM017.txt (NGAT adds the ViVOtech2 header, length and CRC).
# NOTE: TID "02-01" is named as in the .ptp but sends 02-40 Activate Transaction (timeout 0x78 = 120 s).
#       Docklight sends it, waits 5.5 sec and asks the operator; its TIMEOUT (5500 ms) replaces that pause.
#       The transaction result arrives after the swipe -> collected with DL.GetResponse() (unverified).
# Docklight reads readerType/readerModel/... from Regress.Config2 but does not use them: no prompt needed.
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
R_02_00 = HDR + " 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 ?? ??"


def msr_swipe(rnd, title, card_prompt):
    # 02-01 (02-40) from LLS: reader must wake up to RUN mode, then read the swiped card
    section(title)
    DL.SendCommand("02-01")
    data = " ".join(responses())
    if not operator_yes("Reader is RUN mode?"):
        step_fail(rnd, title + ": Reader is RUN mode? (operator answered No)")
        DL.SendCommand("05-01")     # cancel transaction, Docklight does not check the response
        time.sleep(1)
        return False
    DL.ShowMessageBox("Card", card_prompt, 0)
    if not wait_unsolicited(R_02_00, 100, "02 00", data):
        step_fail(rnd, title + ": 02 00")
        return False
    return True


def msr_round(rnd):
    time.sleep(0.5)
    if not msr_swipe(rnd, "02-01 Activate Transaction Command", "Click OK, swipe IDT test card"):
        return False
    time.sleep(2)
    return msr_swipe(rnd, "02-01 Activate Transaction Command (contrary direction)",
                     "Click OK, swipe IDT test card via contrary direction")


def sleep_round(rnd):
    # LLS after 6 sec, power off after 25.5 sec, Ping wakes the reader up
    DL.SetWindowText("Black", "Waiting for 6 sec...")
    time.sleep(6)
    if operator_yes("Reader is RUN mode?"):
        step_fail(rnd, "Reader is RUN mode? after 6 sec (operator answered Yes)")
        return False
    section("18-01 Ping")
    if not step("18-01 Ping", PING_OK, "18 00"):
        step_fail(rnd, "18-01 Ping (wake up from LLS)")
        return False
    DL.SetWindowText("Black", "Waiting for 25.5 sec...")
    time.sleep(25.5)
    if operator_yes("Reader is RUN mode?"):
        step_fail(rnd, "Reader is RUN mode? after 25.5 sec (operator answered Yes)")
        return False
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
DL.SetWindowText("Blue", "TEST CASE: PM017")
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

# ---- Start test: MSR transaction from LLS -> power off / wake up -> MSR transaction again
ROUNDS = [("MSR transaction from LLS", msr_round),
          ("LLS -> power off -> Ping wake up", sleep_round),
          ("MSR transaction from LLS (again)", msr_round)]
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
