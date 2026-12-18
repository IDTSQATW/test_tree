#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BRB016 - Buttons (converted from BRB016.pts)
# Commands are the TIDs in BRB016.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: BRB016")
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
            section("Event queue clear")
            send("Event queue clear")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Event queue clear")
        if result:
            section("Radio button, grouip 1, Bryce")
            send("Radio button, grouip 1, Bryce")
            result = check("Command Ignored", "56 69 56 4F 74 65 63 68 32 00 83 02", "Radio button, grouip 1, Bryce")
        if result:
            section("Radio button, grouip 1, Monica")
            send("Radio button, grouip 1, Monica")
            result = check("Command Ignored", "56 69 56 4F 74 65 63 68 32 00 83 02", "Radio button, grouip 1, Monica")
        if result:
            section("Radio button, grouip 1, Buff")
            send("Radio button, grouip 1, Buff")
            result = check("Command Ignored", "56 69 56 4F 74 65 63 68 32 00 83 02", "Radio button, grouip 1, Buff")
        if result:
            section("Radio button, grouip 1, Bob")
            send("Radio button, grouip 1, Bob")
            result = check("Command Ignored", "56 69 56 4F 74 65 63 68 32 00 83 02", "Radio button, grouip 1, Bob")
    else:
        MyInput = yes_no("Test Step", "Are you testing AR 2.1 and Above? If you are running AR 2.1, please verify the content gets displayed instantly and gets flipped after 5 Seconds. If it does not dispay in 5 Seconds fail test by picking Bryce")
        if MyInput == 6:  # 6 = Yes
            section("Custom mode")
            send("Custom mode")
            time.sleep(0.6)
            section("Event queue clear")
            send("Event queue clear")
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
            time.sleep(1.0)
            if result:
                time.sleep(0.2)
                section("Get Display Refresh Rate")
                send("Get Display Refresh Rate")
                result = check("Display Refresh", "56 69 56 4F 74 65 63 68 32 00 83 00 00 04 ##", "Get Display Refresh Rate")
            if result:
                time.sleep(0.1)
                section("Set Display Refresh Rate 5 sec")
                send("Set Display Refresh Rate 5 sec")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Set Display Refresh Rate 5 sec")
            if result:
                time.sleep(0.1)
                section("Event queue clear")
                send("Event queue clear")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Event queue clear")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Bryce rev")
                send("Radio button, grouip 1, Bryce rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bryce rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Monica rev")
                send("Radio button, grouip 1, Monica rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Monica rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Buff rev")
                send("Radio button, grouip 1, Buff rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Buff rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Bob rev")
                send("Radio button, grouip 1, Bob rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bob rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, Buy More Memory rev")
                send("Radio button, grouip 2, Buy More Memory rev")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 2, Buy More Memory rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, label multiple processors rev")
                send("Radio button, grouip 2, label multiple processors rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, More Food rev")
                send("Radio button, grouip 2, More Food rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, label More Employees rev")
                send("Radio button, grouip 2, label More Employees rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, More Stock rev")
                send("Radio button, grouip 2, More Stock rev")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, label More Money rev")
                send("Radio button, grouip 2, label More Money rev")
            if result:
                time.sleep(0.1)
                DL.ShowMessageBox("Test Step", "Click Ok and then Select Monica.", 0)
                section("Get event")
                send("Get event")
                result = check("Monica Check 2", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 ?? ?? ?? ?? 01 45 6D 70 6C 6F 79 65 65 73 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D 6F 6E 69 63 61 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get event")
            if result:
                time.sleep(0.1)
                DL.ShowMessageBox("Test Step", "Click Ok and then Select More Memory", 0)
                section("Get event")
                send("Get event")
                result = check("More Memory Check", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 ?? ?? ?? ?? 01 50 75 72 63 68 61 73 65 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D 6F 72 65 20 4D 65 6D 6F 72 79 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get event")
            if result:
                time.sleep(0.1)
                section("Set display Refress rate 200ms")
                send("Set display Refress rate 200ms")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Set display Refress rate 200ms")
        else:
            section("Custom mode")
            send("Custom mode")
            section("Clear display")
            send("Clear display")
            result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Clear display")
            if result:
                time.sleep(0.1)
                section("Event queue clear")
                send("Event queue clear")
                result = check("Clear display Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", "Event queue clear")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Bryce")
                send("Radio button, grouip 1, Bryce")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bryce")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Monica")
                send("Radio button, grouip 1, Monica")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Monica")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Buff")
                send("Radio button, grouip 1, Buff")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Buff")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 1, Bob")
                send("Radio button, grouip 1, Bob")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 1, Bob")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, Buy More Memory")
                send("Radio button, grouip 2, Buy More Memory")
                result = check("General Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ##", "Radio button, grouip 2, Buy More Memory")
            if result:
                time.sleep(0.1)
                section("Radio button, grouip 2, label multiple processors")
                send("Radio button, grouip 2, label multiple processors")
            if result:
                time.sleep(0.1)
                DL.ShowMessageBox("Test Step", "Select Monica.", 0)
                section("Get event")
                send("Get event")
                result = check("Monica Check", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 00 11 ?? ?? 01 48 73 69 65 6E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D 6F 6E 69 63 61 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get event")
            if result:
                time.sleep(0.1)
                DL.ShowMessageBox("Test Step", "Select Multi Processing.", 0)
                section("Get event")
                send("Get event")
                result = check("Multi Processing", "56 69 56 4F 74 65 63 68 32 00 83 00 00 ?? ?? 03 00 07 00 11 ?? ?? 01 73 69 6C 76 65 72 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 75 6C 74 69 70 6C 65 20 70 72 6F 63 65 73 73 6F 72 73 00 00 00 00 00 00 00 00 00 00 00 00 00 ?? ??", "Get event")
    section("Set display Refress rate 200ms")
    send("Set display Refress rate 200ms")
    section("Disable Custom Mode")
    send("Disable Custom Mode")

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
