#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-2 - Power management: F0-00 idle/sleep timers, contact transaction 60-10/60-11/60-12 in LLS (converted from PM003-2.pts)
# Commands are the TIDs in PM003-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def ct_command(rnd, tid, title, final_name, final_pat, tags, prompt=None):
    # 60-1x contact command: the 60 63 status comes at once, the final response later
    section(title)
    DL.SendCommand(tid)   # TIMEOUT 10000 = Docklight wait for the 60 63 status
    data = " ".join(responses())
    if not has(P_63, data):
        DL.SetWindowText("Red", "[60-xx 63 status] not received")
        round_fail(rnd, tid + " [60-xx 63 status]")
        return False
    DL.SetWindowText("Green", "[60-xx 63 status] received")
    if prompt:
        DL.ShowMessageBox("Card", prompt, 0)
    missing = []
    for name, pat, tmo in [(final_name, final_pat, 20000)] + [(n, p, 2000) for n, p in tags]:
        data = wait_data(data, pat, tmo)
        if has(pat, data):
            DL.SetWindowText("Green", "[" + name + "] received")
        else:
            DL.SetWindowText("Red", "[" + name + "] not received")
            missing.append(name)
    if missing:
        round_fail(rnd, tid + " [" + ", ".join(missing) + "]")
        return False
    return True


def ct_transaction(rnd, ask_run, tags_6010, tags, remove_prompt):
    # Docklight sub atforicc(): 60-10 > insert card > 60-11 > 60-12, 05-01 on failure
    wait_log(8, "Waiting for 6 sec...")
    ok = True
    if ask_run and is_run_mode():
        round_fail(rnd, "Reader in RUN mode before 60-10 (operator answered Yes)")
        ok = False
    if ok:
        ok = ct_command(rnd, "60-10", "60-10 Contact Start Transaction", "60-10 00 10", P_6010, tags_6010,
                        "Click OK, insert card (EMV Test Card, T=0)")
    if ok:
        ok = ct_command(rnd, "60-11", "60-11 Contact Authenticate Transaction", "60-11 00 04", P_6011, tags)
    if ok:
        ok = ct_command(rnd, "60-12", "60-12 Contact Apply Host Response", "60-12 00 02", P_6012, tags)
        if remove_prompt:
            DL.ShowMessageBox("Card", "Remove card, click OK", 0)
    if not ok:
        send_only("05-01", 2)
    return ok

P_63 = "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E"
P_6010 = "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01"
P_6011 = "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01"
P_6012 = "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 ## ## ## ## ## ## ## ## ## ## ## 9F 5B 00 FF EE 01 04 DF 30 01 01"
TAG_DFEE26 = ("tag DFEE26", "DF EE 26 01 00")
TAG_DFEF4C = ("tag DFEF4C-4D", "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F")


def round_remove(rnd):
    # CT transaction >> remove card >> check PMC
    if not ct_transaction(rnd, True, [TAG_DFEE26, TAG_DFEF4C], [TAG_DFEE26], False):
        return False
    DL.ShowMessageBox("Card", "Remove card, click OK", 0)
    return lls_check(rnd, 7, "Waiting for 6 sec...", 27, "Waiting for 25.5 sec...", False)


def round_keep(rnd):
    # CT transaction >> NOT remove card >> check PMC
    if not ct_transaction(rnd, True, [TAG_DFEE26, TAG_DFEF4C], [TAG_DFEE26], False):
        return False
    DL.ShowMessageBox("Card", "Do NOT remove card, click OK", 0)
    wait_log(27, "Waiting for 25.5 sec...")
    if not ping(True):
        round_fail(rnd, "18-01 Ping [18 00]")
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-2")
DL.SetWindowText("Black", "Objective: cmd F0-00 test")
section("18-01 Ping")
send_only("18-01 Ping", 3)
result = run_setup([
    ("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp", 1),
    ("F0-01 Get PMC Status", "F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp", 0),
])

ROUNDS = [("CT transaction >> remove card >> check PMC", round_remove),
          ("CT transaction >> NOT remove card >> check PMC", round_keep)]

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
