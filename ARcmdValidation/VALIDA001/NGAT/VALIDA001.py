#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VALIDA001 - Commands not allowed in PassThrough mode must return status 0Bh (converted from VALIDA001.pts)
# Commands are the TIDs in VALIDA001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


GET_ALL_TIDS = {"03-05": "03 05", "03-07": "03 07"}
GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


def fail(text):
    DL.fails = DL.fails + 1
    fail_log.append(text)
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
    drain_rx()
    ok = DL.SendCommand(tid)
    if tid in GET_ALL_TIDS:
        check_get_all_time(GET_ALL_TIDS[tid], DL.nSpentTime if ok else None)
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
DL.SetWindowText("Blue", "TEST CASE: VALIDA001")
result = True

try:
    DL.ShowMessageBox("PassThrough", "You are about to verify the commands that are not allowed in PassThrough mode. Please click OK to continue.", 0)

    # Set the reader mode (Docklight does not use this result)
    section("2c-01 PT start")
    if not step("2c-01 PT start", "56 69 56 4F 74 65 63 68 32 00 ?? 00 ?? ?? ?? ??", "generic xx-00 resp"):
        DL.SetWindowText("Orange", "[2c-01 PT start] generic xx-00 resp not received (not part of the verdict, as in Docklight)")

    # (send TID, label): every command must be rejected with status 0Bh in PassThrough mode
    CMDS = [
        ("01-02", "01-02"),
        ("02-01", "02-01"),
        ("02-05", "02-05"),
        ("02-11", "02-11"),
        ("02-15", "02-15"),
        ("02-20", "02-20"),
        ("02-08", "02-08"),
        ("03-00", "03-00"),
        ("03-02", "03-02"),
        ("03-04", "03-04"),
        ("03-05", "03-05"),
        ("03-06", "03-06"),
        ("03-07", "03-07"),
        ("04-00", "04-00"),
        ("04-02", "04-02"),
        ("04-03", "04-03"),
        ("04-04", "04-04"),
        ("04-05", "04-05"),
        ("04-09", "04-09"),
        ("05-01", "05-01"),
        ("09-20", "09-20"),
        ("12-01", "12-01"),
        ("12-02", "12-02"),
        ("80-02", "80-02"),
        ("80-04", "80-04"),
        ("80-05", "80-05"),
        ("80-06", "80-06"),
        ("80-08", "80-08"),
        ("80-09", "80-09"),
        ("80-0c", "80-0c"),
        ("81-01", "81-01"),
        ("83-01 cmd83-xx start point", "83-01"),
        ("83-02", "83-02"),
        ("83-03", "83-03"),
        ("83-04", "83-04"),
        ("83-05", "83-05"),
        ("83-06", "83-06"),
        ("83-08", "83-08"),
        ("83-09", "83-09"),
        ("83-0a", "83-0a"),
        ("83-0b", "83-0b"),
        ("83-0c", "83-0c"),
        ("83-0d", "83-0d"),
        ("83-0e", "83-0e"),
        ("83-0f", "83-0f"),
        ("83-11", "83-11"),
        ("83-12", "83-12"),
        ("83-13", "83-13"),
        ("83-14", "83-14"),
        ("83-15", "83-15"),
        ("83-16", "83-16"),
        ("83-17", "83-17"),
        ("83-18", "83-18"),
        ("83-19", "83-19"),
        ("83-1a", "83-1a"),
        ("83-1b", "83-1b"),
        ("83-1c", "83-1c"),
        ("83-1d", "83-1d"),
        ("83-1e", "83-1e"),
        ("83-1f", "83-1f"),
        ("83-20", "83-20"),
        ("83-21", "83-21"),
        ("83-22", "83-22"),
        ("83-23", "83-23"),
        ("83-24", "83-24"),
        ("83-25", "83-25"),
        ("83-26", "83-26"),
        ("83-2a", "83-2a"),
        ("83-2b", "83-2b"),
        ("83-2c", "83-2c"),
        ("84-00", "84-00"),
        ("84-01", "84-01"),
        ("84-02", "84-02"),
        ("84-03", "84-03"),
        ("84-04", "84-04"),
        ("84-05", "84-05"),
        ("84-06", "84-06"),
        ("84-07", "84-07"),
        ("84-08", "84-08"),
        ("84-09", "84-09"),
        ("84-0A", "84-0A"),
        ("84-0B", "84-0B"),
        ("84-0C", "84-0C"),
        ("D0-21", "D0-21"),
        ("D0-22", "D0-22"),
        ("D0-23", "D0-23"),
        ("D0-24", "D0-24"),
        ("D0-25", "D0-25"),
        ("D0-26", "D0-26"),
        ("D0-27", "D0-27"),
        ("80-0a start secure mode", "80-0a"),
        ("80-0b stop secure mode", "80-0b"),
    ]
    Err0BCounter = 0
    for tid, label in CMDS:
        section(label)
        if not step(tid, "56 69 56 4F 74 65 63 68 32 00 ?? 0B ?? ?? ?? ??", "generic xx-0B resp"):
            DL.SetWindowText("Black", "Command " + label + " does not return expected 0Bh code")
            Err0BCounter = Err0BCounter + 1
            fail_item("[" + label + "] generic xx-0B resp FAIL")

    # Not checked (as in Docklight, where this block is disabled): 18-01

    section("2c-01 PT stop")
    result = step("2c-01 PT stop", "56 69 56 4F 74 65 63 68 32 00 ?? 00 ?? ?? ?? ??", "generic xx-00 resp")
    if not result:
        fail_item("[2c-01 PT stop] generic xx-00 resp FAIL")

    if Err0BCounter != 0:
        DL.SetWindowText("Red", str(Err0BCounter) + " command(s) found, which did not return proper 0Bh code as expected in PassThrough mode. Please check the log file for details.")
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
