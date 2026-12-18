#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT016 - JIRA TS-8167: F0-F6/ F0-F7 blue LED with 02-01/ 02-40 (converted from USAT016.pts)
# Commands are the TIDs in USAT016.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT016.txt and are sent as they are.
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
RESP_0400 = "56 69 56 4F 74 65 63 68 32 00 04 00 00 00"
RESP_0100 = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00"
RESP_F000 = "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00"
RESP_0223 = "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ??"
CARD_DATA = "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F"
CARD_DATA_NEO2 = "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT016")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective: JIRA TS-8167 -- TTQ 20 00 40 00 -> F0-F6 -> 02-40 -> F0-F7, card data was incorrect
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
CARD = CARD_DATA_NEO2 if isNEO2 else CARD_DATA


def stop(item):
    # A failed step ends the test, like Docklight (each step runs only if result <> 0)
    fail(item + " FAIL, remaining steps skipped")
    return False


def blue(on, tag):
    name = "F0-F7 Enable Blue LED" if on else "F0-F6 Disable Blue LED"
    section(name)
    data = send(name)
    ok = report(has(RESP_F000, data), "F0 00")
    time.sleep(0.5)
    if not ok:
        stop("[" + tag + "] " + name + ": F0 00")
    return ok, data


def card_checks(tag, data, wait_0223):
    # '02 23' (transaction result) and the track 2 equivalent data (tag 57) of the VISA qVSDC card
    ok1, data = wait_for(RESP_0223, wait_0223, data)
    report(ok1, "02 23")
    ok2, data = wait_for(CARD, 3000, data)
    report(ok2, "card data" + (" (NEO2)" if isNEO2 else ""))
    time.sleep(1.5)
    if not (ok1 and ok2):
        missing = [n for n, ok in (("02 23", ok1), ("card data", ok2)) if not ok]
        return stop("[" + tag + "] " + ", ".join(missing))
    DL.SetWindowText("Green", "02 23/ card data: PASS")
    return True


readercheck = ask("Does reader has data key & encryption ON?")

section("Burst OFF mode")
result = step("Burst OFF mode (NEO2)" if isNEO2 else "Burst OFF mode", RESP_0400, "04 00")
if not result:
    setup_fail("Burst OFF mode")
if result:
    section("Poll on demand")
    result = step("Poll on demand", RESP_0100, "01 00")
    if not result:
        setup_fail("Poll on demand")
if result and not isNEO2:
    section("TTQ 20 00 40 00")
    result = step("04-00 TTQ 20 00 40 00", RESP_0400, "04 00")
    if not result:
        setup_fail("TTQ 20 00 40 00")

# Encryption ON: only the 02-40 rounds (Docklight skips 02-01 by k = k + 1/ m = m + 1)
cmds = ["02-40"] if readercheck else ["02-01", "02-40"]
n = 2 * len(cmds)
i = 0

# ---- Blue LED off -> on -> 02-01/ 02-40 -> tap
for cmd in cmds:
    if not result:
        break
    i += 1
    tag = "Blue off -> on -> " + cmd
    header(i, n, tag)
    try:
        result = blue(False, tag)[0]
        if result:
            result = blue(True, tag)[0]
        if result:
            DL.ShowMessageBox("Card", "Click OK -> Tap VISA qVSDC", 0)
            section(cmd)
            data = send(cmd)
            result = card_checks(tag, data, 3000)
    except Exception as e:
        result = False
        script_error(tag, e)

# ---- Blue LED off -> 02-01/ 02-40 -> on -> tap
for cmd in cmds:
    if not result:
        break
    i += 1
    tag = "Blue off -> " + cmd + " -> on"
    header(i, n, tag)
    try:
        result = blue(False, tag)[0]
        if result:
            section(cmd)
            flush()
            send(cmd + " (send only)")      # no wait for the response here, it comes after the tap
            if cmd == "02-01":
                time.sleep(1)
            ok, data = blue(True, tag)
            result = ok
            if result:
                DL.ShowMessageBox("Card", "Click OK -> Tap VISA qVSDC", 0)
                time.sleep(1)
                result = card_checks(tag, data, 5000)
    except Exception as e:
        result = False
        script_error(tag, e)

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
