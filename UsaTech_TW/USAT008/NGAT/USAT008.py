#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT008 - USA Tech: no card data with the blue LED disabled (swipe, 03-00, 02-01) (converted from USAT008.pts)
# Commands are the TIDs in USAT008.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT008.txt and are sent as they are.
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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def has_all(pattern, data):
    # The pattern is cut before each ViVOtech2 header and every part must be in the data
    # (a USA Tech frame and the ViVOtech2 frame behind it can come as separate responses)
    parts = [p.strip() for p in re.split("(?=" + HDR + ")", pattern) if p.strip()]
    for p in parts:
        if not has(p, data):
            return False
    return True


def send(tid):
    # Send a TID and return all its responses as one string
    DL.SendCommand(tid)
    return " ".join(responses())


def raw(tid, pause):
    # Send a USA Tech command (no response expected), then wait like Docklight did
    DL.SendCommand(tid)
    time.sleep(pause)


def flush():
    # Drop data already received (Docklight: DL.ResetReceiveCounter)
    try:
        DL.GetResponse()
    except Exception:
        pass


def wait_for(pattern, timeout_ms, data=""):
    # Data that comes without a new command (card tap/ swipe, late frames):
    # poll DL.GetResponse() until the pattern is in the data or the time is over
    for i in range(int(timeout_ms / 200)):
        if has_all(pattern, data):
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r:
            data = (data + " " + " ".join(str(r).upper().split())).strip()
        time.sleep(0.2)
    return has_all(pattern, data), data


def report(ok, name):
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    return ok


def step(tid, pattern, label):
    # Send a TID and check its response (with a short extra wait for late frames)
    data = send(tid)
    ok = has_all(pattern, data)
    if not ok:
        ok, data = wait_for(pattern, 1000, data)
    report(ok, label)
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def header(i, n, title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def fail(item):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    DL.SetWindowText("Red", "** FAIL ** " + item)


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("Test Step", text, 0) == 1


def script_error(item, e):
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[" + item + "] Script error: " + str(e))
    DL.fails = DL.fails + 1


# Expected data (Docklight receive sequences)
POLL_OK = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53"
BURST_OK = "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16"
SWIPE = "42 42 42"
RESP_0300 = "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? 00 00 00 ??"
RESP_0201 = "42 42 42 56 69 56 4F 74 65 63 68 32 00 02 08 00 00 20 2E"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT008")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective: with the blue LED disabled, the reader does not return card data for a swipe,
# get transaction result or activate transaction (only '42 42 42')
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2 (GR/ NEO1/ USAT)"))


def burst(on):
    # bon()/ boff(): set burst mode on/ off
    name = "Burst ON" if on else "Burst OFF"
    section(name)
    tid = ("burst on" if on else "burst off") + (" (NEO2)" if isNEO2 else "")
    return step(tid, BURST_OK, "burst ok resp")


def swipe_tests(tag):
    # sc(): swipe without a command -> only '42 42 42'
    flush()
    DL.ShowMessageBox("Card", "Swipe card after clicked OK", 0)
    section("Swipe card")
    ok, data = wait_for(SWIPE, 3000)
    report(ok, "swipe card: 42 42 42")
    if not ok:
        fail("[" + tag + "] Swipe card: should return '42 42 42' FAIL")

    # gtr(): swipe, then 03-00 -> no transaction result
    DL.ShowMessageBox("Card", "Swipe card after clicked OK", 0)
    time.sleep(3)
    section("Get Transaction result")
    data = send("03-00 get transaction result (tap card first)")
    ok = has_all(RESP_0300, data)
    report(ok, "03-00 resp")
    if not ok:
        fail("[" + tag + "] Get Transaction result: 03-00 resp (should not return transaction result) FAIL")

    # at(): 02-01, swipe -> '42 42 42' + transaction timeout result
    DL.ShowMessageBox("Card", "Swipe card after clicked OK", 0)
    section("Activate Transaction")
    data = send("02-01-----Activate Transaction (10 sec timeout)")
    ok = has_all(RESP_0201, data)
    if not ok:
        ok, data = wait_for(RESP_0201, 2000, data)
    report(ok, "02-01 resp: 42 42 42 + 02 08")
    if not ok:
        fail("[" + tag + "] Activate Transaction: should return '42 42 42' + transaction timeout result FAIL")


if not ask("Are you testing AR2.x.x USA Tech functions?"):
    DL.SetWindowText("Black", "It is not for testing USA Tech functions.")
    fail("[USA Tech functions] User selected 'No' (not testing USA Tech functions) FAIL")
else:
    section("USA Tech F6 (Disable attraction LEDs)")
    raw("USA Tech F6 (Disable attraction LEDs)", 1.0)
    POLLS = ["poll on demand", "auto poll"]
    for i, poll in enumerate(POLLS):
        header(i + 1, len(POLLS), poll)
        try:
            ok = step(poll, POLL_OK, "poll ok resp")
            if not ok:
                fail("[" + poll + "] poll ok resp FAIL")
                continue
            for on in (True, False):
                tag = poll + ", Burst " + ("ON" if on else "OFF")
                if burst(on):
                    swipe_tests(tag)
                else:
                    fail("[" + tag + "] burst ok resp FAIL")
        except Exception as e:
            script_error(poll, e)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0:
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
