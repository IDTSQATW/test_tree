#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BRB001 - Buttons (converted from BRB001.pts)
# Commands are the TIDs in BRB001.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: BRB001")
result = True
MyInput = 0
confirm = ""

try:
    MyInput = yes_no("Test Step", "Are you testing 8100?")
    if MyInput == 6:  # 6 = Yes
        section("Clear display 8100")
        send("Clear display")
        result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display 8100")
        if result:
            section("Event queue clear 8100")
            send("Event queue clear")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Event queue clear 8100")
        if result:
            section("1,1 Done Button 8100")
            send("1,1 Done Button")
            result = check("Subcommand not allowed", "56 69 56 4F 74 65 63 68 32 00 83 0C", "1,1 Done Button 8100")
        if result:
            section("1,2 Credit Button 8100")
            send("1,2 Credit Button")
            result = check("Subcommand not allowed", "56 69 56 4F 74 65 63 68 32 00 83 0C", "1,2 Credit Button 8100")
        if result:
            section("2,1 Ok Button 8100")
            send("2,1 Ok Button")
            result = check("Subcommand not allowed", "56 69 56 4F 74 65 63 68 32 00 83 0C", "2,1 Ok Button 8100")
        if result:
            section("2,2 Yes Button 8100")
            send("2,2 Yes Button")
            result = check("Subcommand not allowed", "56 69 56 4F 74 65 63 68 32 00 83 0C", "2,2 Yes Button 8100")
    else:
        section("Clear display")
        send("Clear display")
        result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Event queue clear")
            send("Event queue clear")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Event queue clear")
        if result:
            section("1,1 Done Button")
            send("1,1 Done Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "1,1 Done Button")
        if result:
            section("1,2 Credit Button")
            send("1,2 Credit Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "1,2 Credit Button")
        if result:
            section("1,3 Debit Button")
            send("1,3 Debit Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "1,3 Debit Button")
        if result:
            section("1,4 Cancel Button")
            send("1,4 Cancel Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "1,4 Cancel Button")
        if result:
            section("1,5 Clear Button")
            send("1,5 Clear Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "1,5 Clear Button")
        if result:
            section("2,1 Ok Button")
            send("2,1 Ok Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "2,1 Ok Button")
        if result:
            section("2,2 Yes Button")
            send("2,2 Yes Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "2,2 Yes Button")
        if result:
            section("2,3 NO Button")
            send("2,3 NO Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "2,3 NO Button")
        if result:
            section("2,4 Loyalty Button")
            send("2,4 Loyalty Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "2,4 Loyalty Button")
        if result:
            section("2,5 EBT Button")
            send("2,5 EBT Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "2,5 EBT Button")
        if result:
            section("3,1 Gift Card Button")
            send("3,1 Gift Card Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "3,1 Gift Card Button")
        if result:
            section("3,2 Cash Button")
            send("3,2 Cash Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "3,2 Cash Button")
        if result:
            section("3,3 Touch Button")
            send("3,3 Touch Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "3,3 Touch Button")
        if result:
            section("3,4 Accept Button")
            send("3,4 Accept Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "3,4 Accept Button")
        if result:
            section("3,5 Enter Button")
            send("3,5 Enter Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "3,5 Enter Button")
        if 0:  # constant in Docklight: 0 = if it is for pisces
            if result:
                section("4,1 Does not Appl Button")
                send("4,1 Does not Appl Button")
                result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "4,1 Does not Appl Button")
            if result:
                section("4,2 Agree Button")
                send("4,2 Agree Button")
                result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "4,2 Agree Button")
            if result:
                section("4,3 Decline Button")
                send("4,3 Decline Button")
                result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ?? ?? ?? ?? ?? ??", "4,3 Decline Button")
        if result:
            DL.ShowMessageBox("Test Step", "Click Ok and then Press Yes button.", 0)
            section("Get event")
            send("Get event")
            result = check("Yes Button Press", "56 69 56 4F 74 65 63 68 32 00 83 00 00 29 00 03 00 00 ?? ?? ?? ?? 01 59 45 53 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get event")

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
