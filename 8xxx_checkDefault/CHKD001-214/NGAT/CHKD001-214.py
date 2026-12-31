#!/usr/bin/env python
# -*- coding: utf-8 -*-
# CHKD001-214 - Check factory default settings (converted from CHKD001-214.pts)
# Commands are the TIDs in CHKD001-214.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = "(?:^| )"
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


GET_ALL_TIDS = {"Get all AIDs (03-05)": "03 05", "Get all Groups (03-07)": "03 07"}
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


def step(tid, expect, label):
    # Send a TID and check the response contains the expected data (Docklight receive sequence)
    ok = DL.SendCommand(tid)
    if tid in GET_ALL_TIDS:
        check_get_all_time(GET_ALL_TIDS[tid], DL.nSpentTime if ok else None)
    data = " ".join(responses())
    pats = expect if isinstance(expect, list) else [expect]
    ok = True
    for p in pats:
        if not has(p, data):
            ok = False
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def ask(question):
    # Docklight Yes/No box whose answer is used: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", question, 0) == 1


def step_fail(tid, label):
    DL.fails = DL.fails + 1
    fail_log.append("[" + tid + "] " + label + " not received, remaining steps skipped")


def run_chain(steps):
    # Run the steps in order and stop at the first failure (Docklight "If result <> 0 Then" chain)
    for s in steps:
        if s[0] == "ASK":
            # Operator confirmation (Docklight InputBox Y/N)
            if not ask(s[1]):
                DL.SetWindowText("Red", s[1] + " -> No: FAIL")
                DL.fails = DL.fails + 1
                fail_log.append("[" + s[1] + "] FAIL (operator)")
                return False
            DL.SetWindowText("Green", s[1] + " -> Yes")
        elif s[0] == "MSG":
            # Plain OK box (Docklight VBOKOnly MsgBox)
            DL.ShowMessageBox("", s[1], 0)
        elif s[0] == "PAUSE":
            time.sleep(s[1])
        else:
            tid, label, expect = s
            section(tid)
            if not step(tid, expect, label):
                step_fail(tid, label)
                return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CHKD001-214")
# This test case is intended to verify the IDG protocol visiable factory default settings for 8xxx
# with the following versions
# AR 2.1.4
#
# There are three areas are verified
# 1. Common default parameters
# 2. Default AIDs configured
# 3. Default groups configured
#
# The test will not stop in the middle if an error is detected.
# At the end of this test, number of errors will be given.
# By searching the word "missing" in the log file, you will find out where and what the error is.
#
# The test does not stop at the first error: every miss is counted and listed in the summary.
result = True
errorCounter = 0


def check(tid, name, expect, msg):
    # Send the TID and look for one expected item (Docklight WaitForSequence); a miss is counted, the test goes on
    global errorCounter
    if not step(tid, expect, name):
        DL.SetWindowText("Red", msg)
        errorCounter = errorCounter + 1
        DL.fails = DL.fails + 1
        fail_log.append("[" + tid + "] " + name + " not received")


# (section, Docklight DL.Pause after each check (s), [(TID, Docklight receive sequence, expected data, Docklight error comment), ...])
SECTIONS = [
    ("Check common params", 1.5, [
        ("Get Params (03-02)", "Get param byte count", HDR + " 03 00 01 83 ?? ??",
         "Get param byte count is missing match."),
        ("Get Params (03-02)", "Tag 5F2A resp", "5F 2A 02 08 40",
         "Parameter Tag 5F2A is missing match."),
        ("Get Params (03-02)", "Tag 5F36 resp", "5F 36 01 02",
         "Parameter Tag 5F36 is missing match."),
        ("Get Params (03-02)", "Tag 9C resp", "9C 01 00",
         "Parameter 9C 5F2A is missing match."),
        ("Get Params (03-02)", "Tag 9F02 resp", "9F 02 06 00 00 00 00 00 01",
         "Parameter Tag 9F02 is missing match."),
        ("Get Params (03-02)", "Tag 9F03 resp", "9F 03 06 00 00 00 00 00 00",
         "Parameter Tag 9F03 is missing match."),
        ("Get Params (03-02)", "Tag 9F09 resp", "9F 09 02 00 02",
         "Parameter Tag 9F09 is missing match."),
        ("Get Params (03-02)", "Tag 9F15 resp", "9F 15 02 00 00",
         "Parameter Tag 9F15 is missing match."),
        ("Get Params (03-02)", "Tag 9F1A resp", "9F 1A 02 08 40",
         "Parameter Tag 9F1A is missing match."),
        ("Get Params (03-02)", "Tag 9F1B resp", "9F 1B 04 00 00 17 70",
         "Parameter Tag 9F1B is missing match."),
        ("Get Params (03-02)", "Tag 9F33 resp", "9F 33 03 00 08 E8",
         "Parameter Tag 9F33 is missing match."),
        ("Get Params (03-02)", "Tag 9F35 resp", "9F 35 01 22",
         "Parameter Tag 9F35 is missing match."),
        ("Get Params (03-02)", "Tag 9F40 resp", "9F 40 05 60 00 00 30 00",
         "Parameter Tag 9F40 is missing match."),
        ("Get Params (03-02)", "Tag 9F4E resp", "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
         "Parameter Tag 9F4E is missing match."),
        ("Get Params (03-02)", "Tag 9F66 resp", "9F 66 04 80 00 40 00",
         "Parameter Tag 9F66 is missing match."),
        ("Get Params (03-02)", "Tag 9F6D resp", "9F 6D 02 00 01",
         "Parameter Tag 9F6D is missing match."),
        ("Get Params (03-02)", "Tag 9F7C resp", "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
         "Parameter Tag 9F7C is missing match."),
        ("Get Params (03-02)", "Tag DF28 resp", "DF 28 03 00 08 E8",
         "Parameter Tag DF28 is missing match."),
        ("Get Params (03-02)", "Tag DF29 resp", "DF 29 03 00 68 E8",
         "Parameter Tag DF29 is missing match."),
        ("Get Params (03-02)", "Tag DF45 resp", "DF 45",
         "Parameter Tag DF45 is missing match."),
        ("Get Params (03-02)", "Tag DF59 (coinCo) resp", "DF 59 01 01",
         "Tag DF59 (coinCo) is missing match."),
        ("Get Params (03-02)", "Tag DF63 resp", "DF 63 01 00",
         "Parameter Tag DF63 is missing match."),
        ("Get Params (03-02)", "Tag DF64 resp", "DF 64 01 00",
         "Parameter Tag DF64 is missing match."),
        ("Get Params (03-02)", "Tag DF65 resp", "DF 65 01 00",
         "Parameter Tag DF65 is missing match."),
        ("Get Params (03-02)", "Tag DF66 resp", "DF 66 01 00",
         "Parameter Tag DF66 is missing match."),
        ("Get Params (03-02)", "Tag FFF0 resp", "FF F0 03 02 00 00",
         "Parameter Tag FFF0 is missing match."),
        ("Get Params (03-02)", "Tag FFF1 resp", "FF F1 06 00 00 00 01 00 00",
         "Parameter Tag FFF1 is missing match."),
        ("Get Params (03-02)", "Tag FFF2 resp", "FF F2 08 30 30 30 30 30 30 30 30",
         "Parameter Tag FFF2 is missing match."),
        ("Get Params (03-02)", "Tag FFF3 resp", "FF F3 02 1F FF",
         "Parameter Tag FFF3 is missing match."),
        ("Get Params (03-02)", "Tag FFF4 resp", "FF F4 03 01 06 01",
         "Parameter Tag FFF4 is missing match."),
        ("Get Params (03-02)", "Tag FFF5 resp", "FF F5 06 00 00 00 00 80 00",
         "Parameter Tag FFF5 is missing match."),
        ("Get Params (03-02)", "Tag FFF7 resp", "FF F7 01 02",
         "Parameter Tag FFF7 is missing match."),
        ("Get Params (03-02)", "Tag FFF8 resp", "FF F8 01 03",
         "Parameter Tag FFF8 is missing match."),
        ("Get Params (03-02)", "Tag FFFA resp", "FF FA 02 10 00",
         "Parameter Tag FFFA is missing match."),
        ("Get Params (03-02)", "Tag FFFB resp", "FF FB 01 00",
         "Parameter Tag FFFB is missing match."),
        ("Get Params (03-02)", "Tag FFFC resp", "FF FC 01 01",
         "Parameter Tag FFFC is missing match."),
        ("Get Params (03-02)", "Tag FFFD resp", "FF FD 05 F8 50 AC F8 00",
         "Parameter Tag FFFD is missing match."),
        ("Get Params (03-02)", "Tag FFFE resp", "FF FE 05 F8 50 AC A0 00",
         "Parameter Tag FFFE is missing match."),
        ("Get Params (03-02)", "Tag FFFF resp", "FF FF 05 00 00 00 00 00",
         "Parameter Tag FFFF is missing match."),
        ("Get Params (03-02)", "Tag 9F53 resp", "9F 53 01 00",
         "Parameter Tag 9F53 is missing match."),
        ("Get Params (03-02)", "Tag 9F58 resp", "9F 58 01 03",
         "Parameter Tag 9F58 is missing match."),
        ("Get Params (03-02)", "Tag 9F59 (AR2.1.4) resp", "9F 59 03 9C 40 00",
         "Parameter Tag Tag 9F59 (AR2.1.4) resp is missing match."),
        ("Get Params (03-02)", "Tag 9F5A resp", "9F 5A 01 00",
         "Parameter Tag 9F5A is missing match."),
        ("Get Params (03-02)", "Tag 9F5D resp", "9F 5D 06 00 00 00 00 50 00",
         "Parameter Tag 9F5D is missing match."),
        ("Get Params (03-02)", "Tag 9F5E resp", "9F 5E 02 E0 00",
         "Parameter Tag 9F5E is missing match."),
        ("Get Params (03-02)", "Tag 9F5F resp", "9F 5F 06 00 00 00 00 80 00",
         "Parameter Tag 9F5F is missing match."),
        ("Get Params (03-02)", "Tag DF57 resp", "DF 57 02 45 4E",
         "Parameter Tag DF57 is missing match."),
        ("Get Params (03-02)", "Tag DF58 resp", "DF 58 02 20 20",
         "Parameter Tag DF58 is missing match."),
        ("Get Params (03-02)", "Tag DF2A resp", "DF 2A 06 00 00 00 00 50 00",
         "Parameter Tag DF2A is missing match."),
        ("Get Params (03-02)", "Tag DF2B resp", "DF 2B 01 32",
         "Parameter Tag DF2B is missing match."),
        ("Get Params (03-02)", "Tag DF2C resp", "DF 2C 01 0A",
         "Parameter Tag DF2C is missing match."),
    ]),
    ("Check params in group 8", 1.5, [
        ("Get all Groups (03-06) Group8", "Tag 5F2A (Grp8) resp", "5F 2A 02 08 40",
         "Parameter Tag 5F2A in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 5F36 (Grp8) resp", "5F 36 01 02",
         "Parameter Tag 5F36 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F09 (Grp8) resp", "9F 09 02 00 8C",
         "Parameter Tag 5F2A in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F1A (Grp8) resp", "9F 1A 02 08 40",
         "Parameter Tag 9F1A in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F1B (Grp8) resp", "9F 1B 04 00 00 27 10",
         "Parameter Tag 9F1B in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F1C (Grp8) resp", "9F 1C 08 30 30 30 30 30 30 30 30",
         "Parameter Tag 5F2A in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F1E (Grp8) resp", "9F 1E 08 30 30 30 30 30 30 30 30",
         "Parameter Tag 9F1E in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F33 (Grp8) resp", "9F 33 03 60 F8 C8",
         "Parameter Tag 9F33 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F35 (Grp8) resp", "9F 35 01 22",
         "Parameter Tag 9F35 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag 9F40 (Grp8) resp", "9F 40 05 70 00 90 A0 01",
         "Parameter Tag 9F40 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF10 (Grp8) resp", "DF 10 02 45 4E",
         "Parameter Tag DF10 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF13 (Grp8) resp", "DF 13 05 00 00 00 00 00",
         "Parameter Tag DF13 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF14 (Grp8) resp", "DF 14 05 00 00 00 00 00",
         "Parameter Tag DF14 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF15 (Grp8) resp", "DF 15 05 00 00 00 00 00",
         "Parameter Tag DF15 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF17 (Grp8) resp", "DF 17 04 00 00 13 88",
         "Parameter Tag DF17 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF18 (Grp8) resp", "DF 18 01 01",
         "Parameter Tag DF18 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF19 (Grp8) resp", "DF 19 01 01",
         "Parameter Tag DF19 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF22 (Grp8) resp", "DF 22 01 00",
         "Parameter Tag DF22 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF25 (Grp8) resp", "DF 25 09 9F 02 06 9F 03 06 9F 37 04",
         "Parameter Tag DF25 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF26 (Grp8) resp", "DF 26 01 01",
         "Parameter Tag DF26 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF27 (Grp8) resp", "DF 27 01 01",
         "Parameter Tag DF27 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF28 (Grp8) resp", "DF 28 08 9F 02 06 9F 03 06 8A 02",
         "Parameter Tag DF28 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF40 (Grp8) resp", "DF 40 16 50 49 4E 20 54 52 59 20 4C 49 4D 49 54 20 45 58 43 45 45 44 45 44",
         "Parameter Tag DF40 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF41 (Grp8) resp", "DF 41 0C 4C 41 53 54 20 50 49 4E 20 54 52 59",
         "Parameter Tag DF41 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF42 (Grp8) resp", "DF 42 10 50 4C 45 41 53 45 20 54 52 59 20 41 47 41 49 4E",
         "Parameter Tag DF42 in group8 is missing match."),
        ("Get all Groups (03-06) Group8", "Tag DF43 (Grp8) resp", "DF 43 0E 43 41 4C 4C 20 59 4F 55 52 20 42 41 4E 4B",
         "Parameter Tag DF43 in group8 is missing match."),
    ]),
    ("Check AID params", 0.0, [
        ("Get all AIDs (03-05)", "get all AIDs default byte count", HDR + " 03 00 01 B2",
         "get all AIDs default byte count is missing match."),
        ("Get all AIDs (03-05)", "Mc AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E2 01 03",
         "Mc AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Star AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 04 17 01 01 FF E2 01 0F FF E1 01 01 FF E5 01 10",
         "Star AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Maestro AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 04 30 60 FF E2 01 03 FF E1 01 01 FF E5 01 10",
         "Maestro AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Visa AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 03 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
         "Visa AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Electron AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 03 20 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
         "Electron AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Vintr AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 03 30 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
         "Vintr AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Vplus AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 03 80 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
         "Vplus AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Speed AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 00 65 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
         "Speed AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Disc AID (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 03 24 10 10 FF E2 01 0D FF E1 01 01 FF E5 01 08",
         "Disc AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Amex AID (CL) resp", "FF E4 01 00 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E2 01 02 FF E5 01 10",
         "Amex AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Desfire AID (CL) resp", "FF E4 01 00 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E2 01 02 FF E5 01 10",
         "Desfire AID (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Mc (CT EMV) resp", "FF E4 01 08 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E2 01 01 FF E7 01 02",
         "Mc (CT EMV) resp is missing match."),
        ("Get all AIDs (03-05)", "Visa (CT EMV) resp", "FF E4 01 08 9F 06 07 A0 00 00 00 03 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10 FF E7 01 02",
         "Visa (CT EMV) resp is missing match."),
        ("Get all AIDs (03-05)", "Gmad (CL) resp", "FF E4 01 00 9F 06 06 A0 00 00 04 76 6C FF E1 01 01 FF E2 01 16 FF E5 01 10 FF E7 01 01",
         "Gmad (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "ISIS (CL) resp", "FF E4 01 00 9F 06 09 A0 00 00 04 85 10 01 01 01 FF E2 01 17 FF E1 01 00 FF E5 01 09 FF E8 01 03",
         "ISIS (CL) resp is missing match."),
        ("Get all AIDs (03-05)", "Interac (CL) resp", "FF E4 01 00 9F 06 07 A0 00 00 02 77 10 10 FF E2 01 15 FF E1 01 01 FF E5 01 0F",
         "Interac (CL) resp is missing match."),
    ]),
    ("Check group params", 0.0, [
        ("Get all Groups (03-07)", "get all group default byte count", HDR + " 03 00 01 94 ?? ?? ?? ??",
         "get all group default byte count is missing match."),
        ("Get all Groups (03-07)", "default group 0 (CL) resp", "FF E4 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 09 02 00 02 9F 15 02 00 00 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 40 05 60 00 00 30 00 9F 66 04 80 00 40 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 28 03 00 08 E8 DF 29 03 00 68 E8 DF 5C 04 01 50 00 00 DF 73 02 00 00 DF 74 01 00 FF F1 06 00 00 00 01 00 00 FF F4 03 01 06 01 FF F5 06 00 00 00 00 80 00 FF F8 01 03 FF FB 01 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00",
         "default group 0 (CL) resp is missing match."),
        ("Get all Groups (03-07)", "default group 8 (CT) resp", "FF E4 01 08 9F 09 02 00 8C 5F 2A 02 08 40 5F 36 01 02 9F 1A 02 08 40 9F 1B 04 00 00 27 10 9F 1C 08 30 30 30 30 30 30 30 30 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 03 60 F8 C8 9F 35 01 22 9F 40 05 70 00 90 A0 01 DF 10 02 45 4E DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 17 04 00 00 13 88 DF 18 01 01 DF 19 01 01 DF 22 01 00 DF 26 01 01 DF 27 01 01 DF 25 09 9F 02 06 9F 03 06 9F 37 04 DF 28 08 9F 02 06 9F 03 06 8A 02 DF 40 16 50 49 4E 20 54 52 59 20 4C 49 4D 49 54 20 45 58 43 45 45 44 45 44 DF 41 0C 4C 41 53 54 20 50 49 4E 20 54 52 59 DF 42 10 50 4C 45 41 53 45 20 54 52 59 20 41 47 41 49 4E DF 43 0E 43 41 4C 4C 20 59 4F 55 52 20 42 41 4E 4B",
         "default group 8 (CT) resp is missing match."),
    ]),
]

if not ask("Have you had a fresh VP8xxx AR2.1.x reader ready? We are about to verify the factory default settings."):
    DL.SetWindowText("Red", "Test aborted. PLease make a fresh VP8xxx AR2.1.x reader and restart this test.")
    errorCounter = 1
    DL.fails = DL.fails + 1
    fail_log.append("[Operator] Test aborted. PLease make a fresh VP8xxx AR2.1.x reader and restart this test.")
else:
    for title, pause, checks in SECTIONS:
        section(title)
        for tid, name, expect, msg in checks:
            check(tid, name, expect, msg)
            time.sleep(pause)

if errorCounter != 0:
    DL.SetWindowText("Red", "Found " + str(errorCounter) + " errors in testing. Please check the log file for details.")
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
