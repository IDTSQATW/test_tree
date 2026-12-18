#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT007 - USA Tech: no CL card read when the attraction LED is disabled (converted from USAT007.pts)
# Commands are the TIDs in USAT007.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT007.txt and are sent as they are.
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
POD_OK = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53"
CL_RESP = "40 1B 41 02 52 46 49 44 2D ## ##"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT007")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective: the reader does not read a CL card when the attraction (blue) LED is disabled
DL.SetWindowText("Black", "readerType = " + ("NEO2 (GR/ NEO2 steps)" if isNEO2 else "not NEO2 (AR steps)"))


def tap_card(title, prompt):
    # Returns True if e-Port format CL card data came back within 8 s
    flush()
    DL.ShowMessageBox("Test: button", prompt, 0)
    section(title)
    data = send("USA Tech (Please tap card)")
    ok, data = wait_for(CL_RESP, 8000, data)
    return ok


usat = ask("Are you testing AR2.x.x USA Tech functions?")
if not usat:
    DL.SetWindowText("Black", "User selected 'No'. It is not for testing USA Tech functions.")
    fail("[USA Tech functions] User selected 'No' (not testing USA Tech functions) FAIL")
elif not isNEO2:
    # ---- AR reader: blue LED disabled, the card must not be read
    try:
        section("USA Tech: Enable >> Disable blue LED >> Clear LCD >> Beep once")
        raw("USA Tech F7 (Enable attraction LEDs)", 1.0)
        raw("USA Tech F6 (Disable attraction LEDs)", 1.0)
        raw("USA Tech F9 (Clear display)", 1.0)
        raw("USA Tech FE FE FE (Sound buzzer once)", 1.0)
        got = tap_card("USA Tech (Please tap card)", "Press click OK and then tap a test card within 5 seconds.")
        if got:
            DL.SetWindowText("Red", "[USAT CL resp] received, the card should not be read")
            fail("[Blue LED disabled] USAT CL resp received (card should not be read) FAIL")
        else:
            DL.SetWindowText("Green", "[USAT CL resp] not received: PASS")
        time.sleep(1)
    except Exception as e:
        script_error("Blue LED disabled", e)
else:
    # ---- GR/ NEO2 reader
    section("Auto poll")
    ok = step("auto poll", POLL_OK, "auto poll resp ok")
    time.sleep(1)
    if not ok:
        setup_fail("Auto poll")
    else:
        try:
            # 1) Blue LED enabled: the card is read
            section("Enable blue LED")
            raw("USA Tech F7 (Enable attraction LEDs)", 1.0)
            got = tap_card("USA Tech: Line 1 msg (Please tap card )", "Click OK and then tap a contactless card")
            report(got, "USAT CL resp")
            time.sleep(1)
            if not got:
                fail("[Blue LED enabled] USAT CL resp FAIL")
            else:
                # 2) Blue LED disabled: the card must not be read
                section("Disable blue LED >> Clear LCD >> Beep once")
                raw("USA Tech F6 (Disable attraction LEDs)", 1.0)
                raw("USA Tech F9 (Clear display)", 1.0)
                raw("USA Tech FE FE FE (Sound buzzer once)", 1.0)
                got = tap_card("USA Tech: Line 1 msg (Please tap card )", "Click OK and then tap a contactless card within 5 sec")
                time.sleep(1)
                if got:
                    DL.SetWindowText("Red", "[USAT CL resp] received, the card should not be read")
                    fail("[Blue LED disabled] USAT CL resp received (card should not be read) FAIL")
                else:
                    DL.SetWindowText("Green", "[USAT CL resp] not received: PASS")
        except Exception as e:
            script_error("Blue LED enabled/ disabled", e)

    # Back to poll on demand (Docklight ignores the result)
    section("Poll on demand")
    send("poll on demand")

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
