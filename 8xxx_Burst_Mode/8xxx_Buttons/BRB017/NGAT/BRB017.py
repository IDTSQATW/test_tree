#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BRB017 - Buttons: 5 x 5 "NO" button grid, counts the button presses (converted from BRB017.pts)
# Commands are the TIDs in BRB017.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Diagnostic test, as in Docklight: the hit counts are shown for the operator and there is no
# pass/fail check. Docklight reads events in an endless loop; here the operator stops the loop.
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

ID_RESPONSE = "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??"
NO_BUTTON_PRESSED = "56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? 00 03 00 00 ?? ?? ?? ?? 01 6E 6F 42 75 74 74 6F 6E 00 00 00 00 00"
COMMAND_83_TIMEOUT = "56 69 56 4F 74 65 63 68 32 00 83 08 00 04 00 00 00 0A 38 97"
SUCCESS_RESPONSE = "56 69 56 4F 74 65 63 68 32 00 83 00"
EVENTS_PER_QUESTION = 10   # ask the operator whether to continue after this many button events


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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def frame_bytes(r):
    # Bytes of a response, starting at the ViVOtech2 header
    i = r.find(HDR)
    if i < 0:
        return []
    return r[i:].split()


def show_counts(names, ids, hits, timeouts):
    # Docklight DL_OnReceive output: button list and the two 5 x 5 matrices
    for i in range(16):
        DL.SetWindowText("Black", names[i] + " --- ID = " + ids[i] + " --- Hit Count = " + str(hits[i]))
    DL.SetWindowText("Black", "================= MATRIX FORMAT 1 ================= ")
    for x in range(1, 6):
        line = ""
        for nb in range(x, 26, 5):
            if nb < 10:
                line += "[ " + str(nb) + " - " + str(hits[nb - 1]) + "]"
            else:
                line += "[" + str(nb) + " - " + str(hits[nb - 1]) + "]"
        DL.SetWindowText("Black", line)
    DL.SetWindowText("Black", "Timeout_Counter = " + str(timeouts))
    DL.SetWindowText("Black", "================= MATRIX FORMAT 2 ================= ")
    for x in range(1, 6):
        line = ""
        for nb in range(x, 26, 5):
            n = hits[nb - 1]
            if n == 0:
                line += "[  ] "
            elif n < 10:
                line += "[ " + str(n) + "] "
            else:
                line += "[" + str(n) + "] "
        DL.SetWindowText("Black", line)
    DL.SetWindowText("Black", "Timeout_Counter = " + str(timeouts))


def keep_reading():
    return DL.ShowMessageBox("Test Step", "Continue reading button events?", 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BRB017")
result = True
try:
    # ---- Clear Display, Cancel Command, Clear Event Queue (Docklight waits for "Success Response" and ignores the result)
    section("Clear Display / Cancel Command / Clear Event Queue")
    DL.SendCommand("Clear Display")
    DL.SendCommand("Cancel Command")
    DL.SendCommand("Clear Event Queue")
    if has(SUCCESS_RESPONSE, " ".join(responses())):
        DL.SetWindowText("Green", "[Success Response] received")
    else:
        DL.SetWindowText("Black", "[Success Response] not received (not part of the verdict, as in Docklight)")

    # ---- Create the 5 x 5 button grid; keep each Control ID (bytes 14..17 of "ID Response Received")
    section("Create buttons")
    names = []
    ids = []
    ControlID = ""
    for column in range(1, 6):
        for row in range(1, 6):
            name = str(column) + "," + str(row) + " - No button"
            DL.SendCommand(name)
            for r in responses():
                if has(ID_RESPONSE, r):
                    b = frame_bytes(r)
                    if len(b) >= 18:
                        ControlID = " ".join(b[14:18])
            time.sleep(0.5)
            names.append(name)
            ids.append(ControlID)   # as in Docklight, the last Control ID is kept if none was received
            DL.SetWindowText("Black", name + " --- ID = " + ControlID)
    for i in range(25):
        DL.SetWindowText("Black", names[i] + " --- ID = " + ids[i])

    # ---- Read button events and count the presses per button
    section("Read Event (count button presses)")
    DL.ShowMessageBox("Test Step", "Press the buttons on the display. Each press is counted and the hit counts are shown in the log. Click OK to start.", 0)
    hits = [0] * 25
    timeouts = 0
    events = 0
    while True:
        DL.SendCommand("Read Event")
        rsp = responses()
        if not rsp:
            DL.SetWindowText("Black", "No response to Read Event")
            if not keep_reading():
                break
            continue
        for r in rsp:
            if has(NO_BUTTON_PRESSED, r):
                b = frame_bytes(r)
                no_id = " ".join(b[18:22])
                DL.SetWindowText("Black", "No_Control ID = " + no_id)
                for i in range(25):
                    if no_id == ids[i]:
                        hits[i] = hits[i] + 1
                show_counts(names, ids, hits, timeouts)
                events = events + 1
            elif has(COMMAND_83_TIMEOUT, r):
                timeouts = timeouts + 1
                DL.SetWindowText("Black", "Command 83 Timeout (Timeout_Counter = " + str(timeouts) + ")")
                events = EVENTS_PER_QUESTION
        if events >= EVENTS_PER_QUESTION:
            events = 0
            if not keep_reading():
                break
    show_counts(names, ids, hits, timeouts)
    DL.SetWindowText("Black", "Diagnostic test: no pass/fail check (as in Docklight)")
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
