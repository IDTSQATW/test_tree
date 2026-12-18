#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BRB031 - Buttons (converted from BRB031.pts)
# Commands are the TIDs in BRB031.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: BRB031")
result = True
MyInput = 0
confirm = ""
prompt = ""
prompt1 = ""
prompt10 = ""
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt2 = ""
prompt3 = ""
prompt4 = ""
prompt5 = ""
prompt6 = ""
prompt7 = ""
prompt8 = ""
prompt9 = ""
try:
    MyInput = yes_no("Test Step", "Are you testing 8100?")
    if MyInput == 6:  # 6 = Yes
        section("Not a Valid Test Case")
    else:
        section("Clear display")
        send("Clear display")
        result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Decline Button Y")
            send("Decline Button Y")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Decline Button Y")
        if result:
            prompt = prompt + "Do you see Decline?"
            confirm = ask_yn(prompt)
            result = operator_check(confirm, prompt)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Back Button")
            send("Back Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Back Button")
        if result:
            prompt1 = prompt1 + "Do you see Back?"
            confirm = ask_yn(prompt1)
            result = operator_check(confirm, prompt1)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Next Button")
            send("Next Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Next Button")
        if result:
            prompt2 = prompt2 + "Do you see Next?"
            confirm = ask_yn(prompt2)
            result = operator_check(confirm, prompt2)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Previous Button")
            send("Previous Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Previous Button")
        if result:
            prompt3 = prompt3 + "Do you see Previous?"
            confirm = ask_yn(prompt3)
            result = operator_check(confirm, prompt3)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Home Button")
            send("Home Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Home Button")
        if result:
            prompt4 = prompt4 + "Do you see Home?"
            confirm = ask_yn(prompt4)
            result = operator_check(confirm, prompt4)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Agree Button Y")
            send("Agree Button Y")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Agree Button Y")
        if result:
            prompt5 = prompt5 + "Do you see Agree?"
            confirm = ask_yn(prompt5)
            result = operator_check(confirm, prompt5)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Disagree Button")
            send("Disagree Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Disagree Button")
        if result:
            prompt6 = prompt6 + "Do you see Disagree?"
            confirm = ask_yn(prompt6)
            result = operator_check(confirm, prompt6)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Reject Button")
            send("Reject Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Reject Button")
        if result:
            prompt7 = prompt7 + "Do you see Reject?"
            confirm = ask_yn(prompt7)
            result = operator_check(confirm, prompt7)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Continue Button")
            send("Continue Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Continue Button")
        if result:
            prompt8 = prompt8 + "Do you see Continue?"
            confirm = ask_yn(prompt8)
            result = operator_check(confirm, prompt8)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Use Button")
            send("Use Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Use Button")
        if result:
            prompt9 = prompt9 + "Do you see Use?"
            confirm = ask_yn(prompt9)
            result = operator_check(confirm, prompt9)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Don't Use Button")
            send("Don't Use Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Don't Use Button")
        if result:
            prompt10 = prompt10 + "Do you see Don't Use?"
            confirm = ask_yn(prompt10)
            result = operator_check(confirm, prompt10)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Select Button")
            send("Select Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Select Button")
        if result:
            prompt11 = prompt11 + "Do you see Select?"
            confirm = ask_yn(prompt11)
            result = operator_check(confirm, prompt11)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("No Thank You Button")
            send("No Thank You Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "No Thank You Button")
        if result:
            prompt12 = prompt12 + "Do you see No Thank You?"
            confirm = ask_yn(prompt12)
            result = operator_check(confirm, prompt12)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Page Up Button")
            send("Page Up Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Page Up Button")
        if result:
            prompt13 = prompt13 + "Do you see Page Up?"
            confirm = ask_yn(prompt13)
            result = operator_check(confirm, prompt13)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
        if result:
            section("Page Down Button")
            send("Page Down Button")
            result = check("Good Box Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 00 ##", "Page Down Button")
        if result:
            prompt14 = prompt14 + "Do you see Page Down?"
            confirm = ask_yn(prompt14)
            result = operator_check(confirm, prompt14)
        if result:
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")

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
