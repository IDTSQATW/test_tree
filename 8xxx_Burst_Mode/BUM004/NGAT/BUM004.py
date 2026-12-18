#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BUM004 - Burst Mode (converted from BUM004.pts)
# Commands are the TIDs in BUM004.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def poll(rx, pattern, tmo_ms, label):
    # Data that arrives without a new command (burst mode output): poll DL.GetResponse()
    # until the pattern is seen or the Docklight WaitForSequence timeout expires
    data = " ".join(LAST["rsp"])
    t_end = time.time() + tmo_ms / 1000.0
    ok = has(pattern, data)
    while not ok:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            r = " ".join(str(r).upper().split())
            DL.SetWindowText("Black", "RX: " + r)
            data = data + " " + r
            ok = has(pattern, data)
            if ok:
                break
        if time.time() > t_end:
            break
        time.sleep(0.2)
    return judge(ok, rx, label, True)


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


def yes_no(title, text):
    # Docklight vbYesNo box: OK = Yes (6), Cancel = No (7)
    yes = (DL.ShowMessageBox(title, text, 0) == 1)
    DL.SetWindowText("Black", text + " -> " + ("Yes" if yes else "No"))
    if yes:
        return 6
    return 7


def ask_yn(prompt):
    # Docklight InputBox "Enter (Y / y / N / n)": OK = Y, Cancel = N
    yes = (DL.ShowMessageBox("Test Step", prompt.strip(), 0) == 1)
    if yes:
        return "Y"
    return "N"


def operator_check(confirm, prompt):
    ok = (confirm == "Y")
    if ok:
        DL.SetWindowText("Green", "[" + prompt.strip() + "] operator: Yes")
        del pending[:]
    else:
        DL.SetWindowText("Red", "[" + prompt.strip() + "] operator: No")
        pending.append("[" + prompt.strip() + "] FAIL (operator)")
    return ok


def set_result(value, label):
    # Docklight assigns result directly here
    if value:
        del pending[:]
    else:
        DL.SetWindowText("Red", "[" + label.strip() + "] result set to FAIL (as in Docklight)")
        pending.append("[" + label.strip() + "] FAIL (Docklight sets result = 0 here)")
    return value


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BUM004")
result = True
MyInput = 0
confirm = ""
prompt1 = ""
try:
    if result:
        time.sleep(0.4)
        section("Burst Mode On")
        send("Burst Mode On")
        result = check("Configuration Change Response", "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16", "Burst Mode On")
    if result:
        time.sleep(0.4)
        section("Auto Poll")
        send("Auto Poll")
        result = check("Change Poll Mode Response", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53", "Auto Poll")
    if result:
        prompt1 = prompt1 + "Place Discover Card D001 After pressing OK."
        DL.ShowMessageBox("Des GoTag Tests", prompt1, 0)
        result = True  # MsgBox OK returns 1
    if result:
        time.sleep(0.4)
        section("Burst Mode Discover Response")
        result = poll("Burst Mode Discover Response", "01 00 04 25 42 36 30 31 31 39 39 38 30 31 32 31 30 33 34 36 30 5E 43 41 52 44 2F 44 49 53 43 4F 56 45 52 20 47 49 46 54 20 20 20 20 20 20 20 20 5E 30 37 30 39 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F 3B 36 30 31 31 39 39 38 30 31 32 31 30 33 34 36 30 3D 30 37 30 39 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ##", 10000, "Burst Mode Discover Response")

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
