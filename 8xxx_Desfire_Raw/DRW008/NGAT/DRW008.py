#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DRW008 - Desfire Raw Data (converted from DRW008.pts)
# Raw Write 16 bytes, then Enable BC, Auto Poll, Burst Mode Off: card data read with Get Transaction Result
# Commands are the TIDs in DRW008.txt (NGAT adds the ViVOtech2 header, length and CRC).
# As in Docklight, each step runs only while result is still True; the final result is the verdict.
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
pending = []    # failed checks since result was last True (Docklight keeps only the last result)
LAST = {"rsp": []}   # responses of the last command sent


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


def send(tid):
    # Send a TID; its responses are checked by the next check()
    DL.SendCommand(tid)
    LAST["rsp"] = responses()


def judge(ok, rx, label, verdict):
    if ok:
        DL.SetWindowText("Green", "[" + rx + "] received")
    elif verdict:
        DL.SetWindowText("Red", "[" + rx + "] not received")
    else:
        DL.SetWindowText("Black", "[" + rx + "] not received (not part of the verdict, as in Docklight)")
    if verdict:
        if ok:
            del pending[:]
        else:
            pending.append("[" + label + "] " + rx + " not received")
    return ok


def check(rx, pattern, label, verdict=True):
    # Check the responses of the last command for the expected pattern
    return judge(has(pattern, " ".join(LAST["rsp"])), rx, label, verdict)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: DRW008")
result = True
prompt1 = ""
prompt2 = ""
try:
    if result:
        prompt1 = prompt1 + "Place Desfire Card DES001 After pressing OK. "
        DL.ShowMessageBox("PAL Tests", prompt1, 0)
        result = True  # MsgBox OK returns 1
    if result:
        time.sleep(0.4)
        section("Disable BC")
        send("Disable BC")
        result = check("Configuration Change Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", "Disable BC")
    if result:
        time.sleep(0.4)
        section("Raw Write 16 bytes")
        send("Raw Write 16 bytes")
        result = check("Successful Write Response", "56 69 56 4F 74 65 63 68 32 00 02 00 ##", "Raw Write 16 bytes")
    if result:
        time.sleep(0.4)
        section("Enable BC")
        send("Enable BC")
        result = check("Configuration Change Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", "Enable BC")
    if result:
        time.sleep(0.4)
        section("Auto Poll")
        send("Auto Poll")
        result = check("Auto Poll Response", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", "Auto Poll")
    if result:
        time.sleep(0.4)
        section("Burst Mode Off")
        send("Burst Mode Off")
        result = check("Configuration Change Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", "Burst Mode Off")
    if result:
        prompt2 = prompt2 + "Place Desfire Card DES001 before pressing OK. "
        DL.ShowMessageBox("PAL Tests", prompt2, 0)
        result = True  # MsgBox OK returns 1
    if result:
        time.sleep(0.4)
        section("Get Transaction Result")
        send("Get Transaction Result")
        result = check("Get Transaction Results", "56 69 56 4F 74 65 63 68 32 00 03 00 00 10 00 11 22 33 44 55 66 77 88 99 AA BB CC DD EE FF 83 EA", "Get Transaction Result")

except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    pending.append("Script error: " + str(e))
    result = False

if not result:
    DL.SetWindowText("Red", "** FAIL **")
    for item in (pending or ["[Result] FAIL"]):
        fail_log.append(item)
        DL.fails = DL.fails + 1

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
