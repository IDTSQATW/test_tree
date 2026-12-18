#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT014 - CS-1081 Vendi R75 and yellow LED (converted from USAT014.pts)
# Commands are the TIDs in USAT014.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT014.txt and are sent as they are.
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT014")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective: CS-1081 Vendi R75 and yellow LED
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2 (GR/ NEO1)"))

try:
    if not isNEO2:
        # 04-F0 (Docklight does not check the response), then wait 10 s
        section("04-F0")
        send("04-F0")
        DL.SetWindowText("Black", "04-F0 response: " + " ".join(responses()))
        time.sleep(10)

    section("Init LCD (F9 F9 F9)")
    raw("Init LCD (F9 F9 F9)", 0.5)
    section("Enable reader (F7 F7 F7)")
    raw("Enable reader (F7 F7 F7)", 0.5)
    section("Enable yellow LED (FB FB FB)")
    raw("Enable yellow LED (FB FB FB)", 0.5)

    if not ask("Do you see clear LCD/ Blue+Yellow LEDs ON?"):
        result = False
        fail("[After F9/ F7/ FB] Clear LCD/ Blue+Yellow LEDs ON FAIL (operator), remaining steps skipped")

    if result:
        DL.ShowMessageBox("Test Step", "Press Complete button, then click OK", 0)
        if not ask("Do you see clear LCD/ Blue+Yellow LEDs ON?"):
            result = False
            fail("[After Complete button] Clear LCD/ Blue+Yellow LEDs ON FAIL (operator), remaining steps skipped")

    if result:
        DL.ShowMessageBox("Card", "Swipe valid credit card, then click OK", 0)
        if not ask("Do you see clear LCD/ Blue+Yellow LEDs ON?"):
            result = False
            fail("[After card swipe] Clear LCD/ Blue+Yellow LEDs ON FAIL (operator)")
except Exception as e:
    script_error("USAT014", e)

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
