#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-1-TDES - Power management: F0-00 idle/sleep timers, 02-40 + tap card wakes LLS (data encryption on, TDES) (converted from PM003-1-TDES.pts)
# Commands are the TIDs in PM003-1-TDES.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Each step stops the test at the first failure, as the Docklight script does.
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
result = True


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
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none, as in Docklight)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk.upper()) + " ?"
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


def send_only(tid, pause):
    # Send a TID without checking the response (as in Docklight), then wait
    DL.SendCommand(tid)
    time.sleep(pause)


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def wait_log(sec, text):
    DL.SetWindowText("Black", text)
    time.sleep(sec)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def round_fail(rnd, item):
    DL.fails = DL.fails + 1
    fail_log.append("[" + rnd + "] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def is_run_mode():
    # Docklight vbYesNo box "Reader is RUN mode?": OK = Yes, Cancel = No
    return DL.ShowMessageBox("LED", "Reader is RUN mode?", 0) == 1


def ping(expect_resp):
    # 18-01 Ping. expect_resp=False: the reader is in sleep mode and must NOT answer
    section("18-01 Ping")
    DL.SendCommand("18-01 Ping")
    got = has(HDR + " 18 00 00 00", " ".join(responses()))
    if expect_resp:
        DL.SetWindowText("Green" if got else "Red", "[18 00] " + ("received" if got else "not received"))
    else:
        DL.SetWindowText("Red" if got else "Green", "[18 00] " + ("received (reader should be in sleep mode)" if got else "not received (reader in sleep mode, as expected)"))
    time.sleep(0.5)
    return got == expect_resp


def run_setup(items):
    # items: (title, TID, expected data, label, pause after [s]); stop at the first failure
    for title, tid, expect, label, pause in items:
        section(title)
        if not step(tid, expect, label):
            setup_fail(title)
            return False
        time.sleep(pause)
    return True


def run_round(i, n, title, func):
    # One test round; an earlier failure skips it (the Docklight script stops at the first failure)
    global result
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    if not result:
        DL.SetWindowText("Black", "Skipped (an earlier step failed)")
        return
    try:
        result = func(title)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False
    time.sleep(0.5)


def wait_data(data, pattern, timeout_ms):
    # Docklight WaitForSequence for data that arrives after the command (card data, final 60-xx
    # response): use what SendCommand already collected, then read unsolicited data with
    # DL.GetResponse() until the pattern is found or the timeout expires.
    # NOTE: the DL.GetResponse() part is not verified on a real reader yet.
    end = time.time() + timeout_ms / 1000.0
    last = ""
    while not has(pattern, data) and time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        r = " ".join(str(r).upper().split()) if r else ""
        if r and r != last:
            data = data + " " + r
            last = r
        time.sleep(0.2)
    return data


def precondition(fail, set_tid, get_label, get_expect):
    # Erase all keys, set the DUKPT key encryption type and read it back
    for title, tid, expect, label in [
            ("Erase All Keys", "Erase All Keys", "83 00 00 00", "erase key ok"),
            ("Set DUKPT Key Encryption Type", set_tid, "C7 00 00 00", "set dukpt type"),
            ("Get DUKPT Key Encryption Type", "Get account DUKPT encryption type (C7-33)", get_expect, get_label)]:
        section(title + "...")
        if not step(tid, expect, label):
            fail(title)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D(fail):
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect, label in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00", "load kpk ok"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00", "load kpk ok"),
            ("Load KPK", "80 00 00 00", "load kpk ok"),
            ("Load DUKPT key (key index 5)", "81 00 00 00", "dukpt ok")]:
        if not step(tid, expect, label):
            fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def activate(rnd, tid, title, resp_name, resp_pat, prompt, wait_ms):
    # Activate Transaction: the reader must enter RUN mode, then the operator taps/swipes a card.
    # SendCommand TIMEOUT = the Docklight pause after sending (the card response comes later).
    section(title)
    DL.SendCommand(tid)
    data = " ".join(responses())
    if not is_run_mode():
        DL.SetWindowText("Red", "Reader is not in RUN mode after " + tid)
        round_fail(rnd, tid + ": reader not in RUN mode (operator answered No)")
        send_only("05-01", 1)
        return False
    DL.ShowMessageBox("Card", prompt, 0)
    data = wait_data(data, resp_pat, wait_ms)
    if has(resp_pat, data):
        DL.SetWindowText("Green", "[" + resp_name + "] received")
        return True
    DL.SetWindowText("Red", "[" + resp_name + "] not received")
    round_fail(rnd, tid + " [" + resp_name + "]")
    return False


def lls_check(rnd, wait1, text1, wait2, text2, ask):
    # Reader returns to LLS (low-level sleep): ping answered, then after the sleep timer
    # a ping must get NO response, and the next ping (reader woken up) is answered again.
    wait_log(wait1, text1)
    if ask and is_run_mode():
        round_fail(rnd, "Reader in RUN mode after " + text1.split("for ")[-1].rstrip(".") + " (operator answered Yes)")
        return False
    if not ping(True):
        round_fail(rnd, "18-01 Ping [18 00]")
        return False
    wait_log(wait2, text2)
    if ask and is_run_mode():
        round_fail(rnd, "Reader in RUN mode after " + text2.split("for ")[-1].rstrip(".") + " (operator answered Yes)")
        return False
    if not ping(False):
        round_fail(rnd, "18-01 Ping in sleep mode (response received, none expected)")
        return False
    if not ping(True):
        round_fail(rnd, "18-01 Ping after wake-up [18 00]")
        return False
    return True

P_0223 = "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D1 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 FF EE 13 A1 4C 2A 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1 50 F7 F1 3C 6E 00 C2 1B 07 7D 17 24 2E E1 28 D0 B2 9C 53 39 8C 1E E2 16 0F 94 6E 0C 61 C2 28 AC 04 11 45 CA 6E 08 9B 8E BD 33 3D 62 18 A7 D6 D5 BF D6 85 8A 9F 0A 77 A8 90 71 87 3B 87 AA 74 A4 52 6F 7F 90 32 D8 5D 57 69 F4 FD E9 98 2F DF 54 58 FF EE 14 A1 25 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 3D 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1 30 F3 A1 96 1A 40 2E 5C BA 56 65 46 97 D8 19 42 FD 20 A9 23 04 5D 13 7E 4C A9 9F 81 C6 25 57 EA BC 5A AF D0 62 A2 47 80 DF F6 32 C6 40 5E 4F 82 CF 4F 07 A0 00 00 00 03 10 10 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 84 07 A0 00 00 00 03 10 10"


def round_tap(rnd):
    # Docklight: pause 6000, sub atforcl0240() (02-01 sends 02-40), sub ping()
    time.sleep(6)
    if not activate(rnd, "02-01", "02-01 Activate Transaction Command", "02 23", P_0223,
                    "Click OK, tap VISA MSD card", 10000):
        return False
    return lls_check(rnd, 6, "Waiting for 6 sec...", 25.5, "Waiting for 25.5 sec...", True)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-1-TDES")
DL.SetWindowText("Black", "Objective: cmd F0-00 test")
section("18-01 Ping")
send_only("18-01 Ping", 3)
result = precondition(setup_fail, "0-use TDES to encrypt (C7-32)", "get dukpt type TDES", "C7 00 00 01 00")
if result:
    result = loadkey_D(setup_fail)
if result:
    result = run_setup([
    ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00", "enc on", 0),
    ("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp", 1),
    ("F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp", 0),
    ])

ROUNDS = [("02-01 > LLS > tap card (1)", round_tap),
          ("02-01 > LLS > tap card (2)", round_tap)]

for i, (title, func) in enumerate(ROUNDS):
    run_round(i + 1, len(ROUNDS), title, func)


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
