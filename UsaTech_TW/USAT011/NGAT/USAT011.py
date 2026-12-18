#!/usr/bin/env python
# -*- coding: utf-8 -*-
# USAT011 - USA Tech F7 F7 F7 and poll/ burst mode (VENDI-246) (converted from USAT011.pts)
# Commands are the TIDs in USAT011.txt (NGAT adds the ViVOtech2 header, length and CRC).
# USA Tech commands (F6 F6 F6, 80 ... F8, ...) are not ViVOtech2 frames: they are
# PROTOCOL:RAWIDG TIDs in USAT011.txt and are sent as they are.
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
RESP_0400 = "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16"
RESP_0100 = "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53"
RESP_0300 = "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ??"
POD_TAG = "DF 89 1B 01 01"
BURST_OFF_TAG = "FF F7 01 00"
BURST_OFF_TAG_NEO2 = "DF EE 7E 01 00"
CL_RESP = "40 1B 41 02 52 46 49 44 2D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 ?? 0D"
HAS_DATA = "40 1B 41 02 52 46 49 44 2D"


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT011")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
result = True
# Objective (VENDI-246): USA Tech F7 F7 F7 auto change to "Auto Poll" and "Burst On"
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2 (GR/ NEO1)"))


def stop(item):
    # A failed step ends the test, like Docklight (each step runs only if result <> 0)
    fail(item + " FAIL, remaining steps skipped")
    return False


def check_0302(label, after_reboot=False):
    # 03-02: the saved settings must still be poll on demand and burst off
    section("03-02")
    if after_reboot:
        # SendCommand can fail after a reader reboot; SendIOCommand keeps working
        DL.SendIOCommand("IDG", "03 02", 3000, 1)
        data = " ".join(responses())
    else:
        data = send("03-02")
    time.sleep(1)
    if not has(RESP_0300, data):
        report(False, "03 00")
        return stop("[" + label + "] 03-02: 03 00")
    report(True, "03 00")
    if not isNEO2:
        if not report(has(POD_TAG, data), "df891b -- poll on demand"):
            return stop("[" + label + "] 03-02: df891b -- poll on demand")
    tag, name = (BURST_OFF_TAG_NEO2, "fff7 -- burst mode off (NEO2)") if isNEO2 else (BURST_OFF_TAG, "fff7 -- burst mode off")
    if not report(has(tag, data), name):
        return stop("[" + label + "] 03-02: " + name)
    return True


try:
    section("Burst OFF")
    result = step("Burst OFF (NEO2)" if isNEO2 else "Burst OFF", RESP_0400, "04 00")
    if not result:
        setup_fail("Burst OFF")
    if result:
        section("Poll On Demand")
        result = step("Poll On Demand", RESP_0100, "01 00")
        if not result:
            setup_fail("Poll On Demand")
    if result:
        result = check_0302("Before F7")

    # ---- F7 F7 F7, then tap a card: the reader returns e-Port format card data
    if result:
        section("USA Tech F7 (Enable attraction LEDs)")
        raw("USA Tech F7 (Enable attraction LEDs)", 3.0)
        flush()
        DL.ShowMessageBox("Card", "Click OK, then tap card", 0)
        ok, data = wait_for(CL_RESP, 6000)
        report(ok, "USAT CL resp")
        if not ok:
            result = stop("[After F7] USAT CL resp")
    if result:
        result = check_0302("After F7")

    # ---- Power cycle: F7 is not kept, a tapped card must not return data
    if result:
        DL.ShowMessageBox("Reader", "Power off/ on the reader by manual, then click OK", 0)
        flush()
        DL.ShowMessageBox("Card", "Click OK, then tap card", 0)
        got, data = wait_for(HAS_DATA, 5000)
        if got:
            DL.SetWindowText("Red", "[has data] received, should not return card data")
            result = stop("[After power cycle] Card data received (should not return data)")
        else:
            DL.SetWindowText("Green", "[has data] not received: PASS")
    if result:
        result = check_0302("After power cycle", after_reboot=True)
except Exception as e:
    script_error("USAT011", e)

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
