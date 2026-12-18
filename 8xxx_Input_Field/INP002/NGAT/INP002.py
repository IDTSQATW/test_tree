#!/usr/bin/env python
# -*- coding: utf-8 -*-
# INP002 - This is to verify left-right and right-left data enter (converted from INP002.pts)
# Commands are the TIDs in INP002.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: INP002")
result = True
MyInput = 0
confirm = ""

try:
    if result:
        section("Clear Display")
        send("Clear Display")
        result = check("Display CUSTOM MODE OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear Display")
    if result:
        section("Disable Custom Display Mode")
        send("Disable Custom Display Mode")
        result = check("Display CUSTOM MODE OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Disable Custom Display Mode")
    if result:
        section("UI Event Queue Clear")
        send("UI Event Queue Clear")
        result = check("Display CUSTOM MODE OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "UI Event Queue Clear")
    if result:
        section("Input Field Formatting SSN")
        send("Input Field Formatting SSN")
        result = check("Display Control OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "Input Field Formatting SSN")
    if result:
        DL.ShowMessageBox("Test Step", "Click OK, then press 12345678 and enter key. Note: the digits should go from Left to Right.", 0)
        section("Read Event Request")
        send("Read Event Request")
        result = check("1 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 31 CD C9", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("2 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 32 FD AA", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("3 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 33 ED 8B", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("4 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 34 9D 6C", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("5 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 35", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("6 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 36", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("7 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 37", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("8 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 38", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("ENTER Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 0D", "Read Event Request")
    if result:
        section("Clear Display")
        send("Clear Display")
        result = check("List Directory OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear Display")
    if result:
        section("Input Field Formatting Phone")
        send("Input Field Formatting Phone")
        result = check("Display Control OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "Input Field Formatting Phone")
    if result:
        DL.ShowMessageBox("Test Step", "Click OK, then press 1234567890 and enter key. Note: The digits should go from right to left?", 0)
        section("Read Event Request")
        send("Read Event Request")
        result = check("1 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 31 CD C9", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("2 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 32 FD AA", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("3 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 33 ED 8B", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("4 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 34 9D 6C", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("5 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 35", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("6 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 36", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("7 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 37", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("8 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 38", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("9 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 39", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("0 Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 30", "Read Event Request")
    if result:
        section("Read Event Request")
        send("Read Event Request")
        result = check("ENTER Key PRESSED", "56 69 56 4F 74 65 63 68 32 00 83 00 00 0B 00 03 00 03 00 00 00 00 01 00 0D", "Read Event Request")
    if result:
        section("Clear Display")
        send("Clear Display")
        result = check("Display CUSTOM MODE OK", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear Display")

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
