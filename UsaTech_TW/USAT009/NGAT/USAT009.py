#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT009 - USA Tech: card data with the blue LED enabled (swipe, 03-00, 02-01) (converted from USAT009.pts)
# Commands are the TIDs in USAT009.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT009.txt and are sent as they are.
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
RESP_8300 = "56 69 56 4F 74 65 63 68 32 00 83 00 00 00"
RESP_C700 = "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00"
POLL_OK = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53"
BURST_OK = "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16"
SWIPE = "40 1B 41 02 43 41 52 44 2D 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 03 0E 0D"
RESP_0300_NO_DATA = "56 69 56 4F 74 65 63 68 32 00 03 00 00 03 00 00 00 8D D0"
RESP_0300_DATA = "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 00"
RESP_0201_OK = "40 1B 41 02 43 41 52 44 2D 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 03 0E 0D 56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 4C 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 25 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 00"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT009")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective: with the blue LED enabled, the reader returns card data for a swipe,
# get transaction result (burst OFF only) and activate transaction
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
ROUNDS = 4          # (encryption OFF, ON) x (poll on demand, auto poll)
rnd = [0]


def burst(on):
    # bon()/ boff(): set burst mode on/ off
    section("Burst ON" if on else "Burst OFF")
    tid = ("burst on" if on else "burst off") + (" (NEO2)" if isNEO2 else "")
    return step(tid, BURST_OK, "burst ok resp")


def swipe_tests(tag, burst_on):
    # sc(): swipe without a command -> e-Port format data
    flush()
    DL.ShowMessageBox("Card", "Click OK -> Swipe IDT test card", 0)
    section("Swipe card")
    ok, data = wait_for(SWIPE, 3000)
    report(ok, "swipe card: e-Port format data")
    time.sleep(0.5)
    if not ok:
        fail("[" + tag + "] Swipe card: should return 'e-Port format data' FAIL")

    # gtr(): swipe, then 03-00 -> burst ON: no transaction result; burst OFF: transaction result
    DL.ShowMessageBox("Card", "Click OK -> Swipe IDT test card", 0)
    time.sleep(3)
    section("Get Transaction result")
    data = send("03-00 get transaction result (tap card first)")
    if burst_on:
        ok = has_all(RESP_0300_NO_DATA, data)
        report(ok, "03-00 resp no data")
    else:
        ok = has_all(RESP_0300_DATA, data)
        report(ok, "03-00 resp has data")
    time.sleep(0.5)
    if not ok:
        fail("[" + tag + "] Get Transaction result: " + ("should not return" if burst_on else "should return") + " 'transaction result' FAIL")

    # at(): 02-01, swipe -> e-Port format data + transaction successful result
    DL.ShowMessageBox("Card", "Click OK -> Swipe IDT test card", 0)
    section("Activate Transaction")
    data = send("02-01-----Activate Transaction (10 sec timeout)")
    ok = has_all(RESP_0201_OK, data)
    if not ok:
        ok, data = wait_for(RESP_0201_OK, 2000, data)
    report(ok, "02-01 resp OK")
    time.sleep(0.5)
    if not ok:
        fail("[" + tag + "] Activate Transaction: should return 'e-Port format data' + transaction successful result FAIL")


def usat(enc):
    # sub usat(): enable the blue LED, then test with poll on demand and auto poll, burst ON and OFF
    section("USA Tech F7 (Enable attraction LEDs)")
    raw("USA Tech F7 (Enable attraction LEDs)", 1.0)
    for poll in ["poll on demand", "auto poll"]:
        rnd[0] += 1
        header(rnd[0], ROUNDS, enc + ", " + poll)
        try:
            ok = step(poll, POLL_OK, "poll ok resp")
            if not ok:
                fail("[" + enc + ", " + poll + "] poll ok resp FAIL")
                continue
            for on in (True, False):
                tag = enc + ", " + poll + ", Burst " + ("ON" if on else "OFF")
                if burst(on):
                    swipe_tests(tag, on)
                else:
                    # Docklight counts this twice (in bon()/boff() and after it)
                    fail("[" + tag + "] burst ok resp FAIL")
        except Exception as e:
            script_error(enc + ", " + poll, e)


if not ask("Does reader support USATech function?"):
    DL.SetWindowText("Black", "The reader does not support USATech function.")
    fail("[USA Tech functions] The reader does not support USATech function FAIL")
else:
    # DF7D = 00 (Docklight does not check the response)
    section("DF7D = 00")
    send("DF7D = 00 (NEO2)" if isNEO2 else "DF7D = 00")
    time.sleep(0.5)

    # ---- Encryption OFF (no key)
    section("Erase All Key (83-00)")
    if step("Erase All Key (83-00)", RESP_8300, "83 00"):
        section("c7-36 00 (encryption OFF)")
        if step("c7-36 00", RESP_C700, "c7 00"):
            usat("Encryption OFF")
        else:
            fail("[Encryption OFF] c7-36 00: c7 00 FAIL")
    else:
        fail("[Encryption OFF] Erase All Key (83-00): 83 00 FAIL")
        rnd[0] += 2

    # ---- Encryption ON (no key)
    section("c7-36 03 (encryption ON)")
    if step("c7-36 03", RESP_C700, "c7 00"):
        usat("Encryption ON")
    else:
        fail("[Encryption ON] c7-36 03: c7 00 FAIL")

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
