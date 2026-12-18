#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DGT007 - Desfire Raw Data (converted from DGT007.pts)
# Enable BC, Burst Mode Off, Auto Poll: Desfire card DES002 data read with Get Transaction Result
# Commands are the TIDs in DGT007.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def send_only(tid):
    # Docklight sends this without waiting for a response: the response is not checked
    section(tid)
    send(tid)
    DL.SetWindowText("Black", "[" + tid + "] response not checked (as in Docklight)")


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
DL.SetWindowText("Blue", "TEST CASE: DGT007")
result = True
prompt1 = ""
try:
    send_only("Enable BC")
    time.sleep(3)
    send_only("Burst Mode Off")
    time.sleep(3)
    send_only("Auto Poll")
    time.sleep(3)
    if result:
        prompt1 = "Place Desfire Card DES002 After pressing OK."
        DL.ShowMessageBox("Des GoTag Tests", prompt1, 0)
        result = True  # MsgBox OK returns 1
    if result:
        time.sleep(4)
        section("Get Transaction Result")
        send("Get Transaction Result")
        result = check("Get Transaction Result  Response", "56 69 56 4F 74 65 63 68 32 00 03 00 00 74 4C 42 32 37 37 37 37 30 31 36 35 35 34 38 36 38 39 35 39 30 36 37 42 36 30 31 30 35 36 37 30 31 36 35 35 34 33 34 35 5E 50 52 45 50 41 49 44 2F 4D 43 4F 4D 4D 45 52 43 45 5E 32 35 30 31 30 30 30 34 30 30 30 30 37 30 37 37 38 39 35 25 30 33 37 36 30 31 30 35 36 37 30 31 36 35 35 34 38 36 30 3D 32 35 30 31 30 30 30 34 30 30 30 30 37 30 37 37 38 00 CC AE", "Get Transaction Result")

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
