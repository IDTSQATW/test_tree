#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BRB013 - Buttons (converted from BRB013.pts)
# Commands are the TIDs in BRB013.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: BRB013")
result = True
MyInput = 0
confirm = ""

try:
    MyInput = yes_no("Test Step", "Are you testing 8100?")
    if MyInput == 6:  # 6 = Yes
        section("Clear display")
        send("Clear display")
        result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Custom mode")
            send("Custom mode")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Custom mode")
        if result:
            section("Radio button, grouip 1, Bryce")
            send("Radio button, grouip 1, Bryce")
            result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bryce")
        if result:
            section("Radio button, grouip 1, Bryce")
            send("Radio button, grouip 1, Bryce")
            result = check("Subcommand not Allowed", "56 69 56 4F 74 65 63 68 32 00 83 0C", "Radio button, grouip 1, Bryce")
        if result:
            section("Reset Initial State")
            send("Reset Initial State")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Reset Initial State")
    else:
        MyInput = yes_no("Test Step", "Are you testing AR 2.1 and Above")
        if MyInput == 6:  # 6 = Yes
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
            if result:
                section("Custom mode")
                send("Custom mode")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Custom mode")
            if result:
                section("Radio button, group 1, Bryce Rev")
                send("Radio button, group 1, Bryce Rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, group 1, Bryce Rev")
            if result:
                section("Radio button, group 1, Bryce Rev")
                send("Radio button, group 1, Bryce Rev")
                result = check("Out of Bounds Response", "56 69 56 4F 74 65 63 68 32 00 83 05 00 ##", "Radio button, group 1, Bryce Rev")
            if result:
                section("Reset Initial State")
                send("Reset Initial State")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Reset Initial State")
        else:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
            if result:
                section("Custom mode")
                send("Custom mode")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Custom mode")
            if result:
                section("Radio button, grouip 1, Bryce")
                send("Radio button, grouip 1, Bryce")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bryce")
            if result:
                section("Radio button, grouip 1, Bryce")
                send("Radio button, grouip 1, Bryce")
                result = check("Out of Bounds Response", "56 69 56 4F 74 65 63 68 32 00 83 05 00 ##", "Radio button, grouip 1, Bryce")
            if result:
                section("Reset Initial State")
                send("Reset Initial State")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Reset Initial State")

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
