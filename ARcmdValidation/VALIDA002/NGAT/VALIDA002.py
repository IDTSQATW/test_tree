#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VALIDA002 - Commands not allowed in Native mode must return status 0Ch (converted from VALIDA002.pts)
# Commands are the TIDs in VALIDA002.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
CARD_WAIT_MS = 10000   # time allowed for the operator to present the card
_late = [False]        # True after a card transaction: unsolicited frames may still be queued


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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
    rx = ""
    opt = 0
    for tk in pattern.upper().split() + [""]:
        if tk == "##":
            opt += 1
            continue
        if opt:
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % opt
            opt = 0
        if tk == "":
            break
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def drain_rx():
    # Discard frames left over from the last card transaction (e.g. 61-01 LCD messages),
    # so they are not taken as the response of the next command
    if not _late[0]:
        return
    _late[0] = False
    for k in range(5):
        try:
            r = DL.GetResponse()
        except Exception:
            return
        if r is None or str(r).strip() == "":
            return


def report(ok, label):
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
    drain_rx()
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    report(ok, label)
    time.sleep(0.5)
    return ok


def card_step(tid, pattern, label, tmo_ms=CARD_WAIT_MS):
    # Card transaction command. The reader can send other frames first (e.g. unsolicited
    # 61-01 LCD messages) and NGAT returns at the first frame, so keep reading with
    # DL.GetResponse() until the expected frame shows up or the time runs out.
    drain_rx()
    _late[0] = True
    t0 = time.time()
    DL.SendCommand(tid)
    data = " ".join(responses())
    while not has(pattern, data) and (time.time() - t0) * 1000.0 < tmo_ms:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            chunk = " ".join(str(r).upper().split())
            DL.SetWindowText("Blue", "RX (late): " + chunk)
            data = data + " " + chunk
        else:
            time.sleep(0.3)
    ok = has(pattern, data)
    report(ok, label)
    time.sleep(0.5)
    return ok


def ask(title, text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def fail_item(item):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    DL.SetWindowText("Red", item)


def note(item):
    # A failed check that Docklight does not count: the operator answer asked later decides
    DL.SetWindowText("Orange", item + " (not part of the verdict: the operator answer decides, as in Docklight)")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VALIDA002")
result = True

try:
    DL.ShowMessageBox("PassThrough", "You are about to verify the commands that are not allowed in Native mode. Please click OK to continue.", 0)

    # Set the reader mode (Docklight does not use this result)
    section("2c-01 PT stop")
    if not step("2c-01 PT stop", "56 69 56 4F 74 65 63 68 32 00 ?? 00 ?? ?? ?? ??", "generic xx-00 resp"):
        DL.SetWindowText("Orange", "[2c-01 PT stop] generic xx-00 resp not received (not part of the verdict, as in Docklight)")

    # (send TID, label): every command must be rejected with status 0Ch in Native mode
    CMDS = [
        ("2c-02", "2c-02"),
        ("2c-06", "2c-06"),
        ("2c-07", "2c-07"),
        ("2c-08", "2c-08"),
        ("2c-0a", "2c-0a"),
        ("2c-10", "2c-10"),
        ("2c-11", "2c-11"),
        ("2c-12", "2c-12"),
        ("2c-13", "2c-13"),
        ("0A-02", "0A-02"),
        ("0B-01", "0B-01"),
        ("0B-02", "0B-02"),
        ("28-01", "28-01"),
    ]
    Err0CCounter = 0
    for tid, label in CMDS:
        section(label)
        if not step(tid, "56 69 56 4F 74 65 63 68 32 00 ?? 0C ?? ?? ?? ??", "generic xx-0C resp"):
            DL.SetWindowText("Black", "Command " + label + " does not return expected 0Ch code")
            Err0CCounter = Err0CCounter + 1
            fail_item("[" + label + "] generic xx-0C resp FAIL")

    # (no final command in the .pts: the result depends on the command checks only)

    if Err0CCounter != 0:
        DL.SetWindowText("Red", str(Err0CCounter) + " command(s) found, which did not return 0Ch code as expected in Native mode. Please check the log file for details.")
        result = False
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False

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
