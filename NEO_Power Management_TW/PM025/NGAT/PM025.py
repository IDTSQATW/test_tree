#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM025 - sleep/ wake-up stress test with CL, MSR or CT transactions (converted from PM025.pts)
# Commands are the TIDs in PM025.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
CYCLES = 10     # Docklight "for i = 1 to 10"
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
    # True if the pattern is in the data ("??" = any byte, "##" = zero or one byte, as in Docklight)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    DL.SendCommand(tid)
    ok = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def wait_data(expect, label):
    # Wait for data that arrives after the first command response (card data, final 60-xx response).
    # Checks the responses of the last command first, then reads further frames with DL.GetResponse().
    # NOTE: unverified on real NGAT (same DL.GetResponse() pattern as QCM005.py)
    pat = HDR + " " + expect
    data = " ".join(responses())
    tries = 0
    while not has(pat, data) and tries < 10:
        tries += 1
        r = DL.GetResponse()
        if r is None or str(r).strip() == "":
            break
        r = " ".join(str(r).upper().split())
        DL.SetWindowText("Blue", r)
        data = data + " " + r
    ok = has(pat, data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", text, 0) == 1


CHOICE_TEXT = ("Choose the function to run stress test (50 cycles):\r\n\r\n"
               "1  ---  CL\r\n2  ---  MSR\r\n3  ---  CT\r\n\r\n4  ---  STOP")


def choose_function():
    # Docklight InputBox: "1" CL, "2" MSR, "3" CT, "4"/ empty = STOP
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return str(Interaction.InputBox(CHOICE_TEXT, "Reader function choice", "", -1, -1)).strip()
    except Exception:
        # No input box available: ask one OK/Cancel question per function
        for key, func in [("1", "CL"), ("2", "MSR"), ("3", "CT")]:
            if DL.ShowMessageBox("Reader function choice", "Run stress test with " + func + "?", 0) == 1:
                return key
        return "4"


# Expected data (Docklight receive sequences, CRC not included)
RX_0223 = ("02 23 ?? ?? 11 FF EE 13 4C 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E "
           "32 30 31 32 31 32 30 30 30 31 32 33 30 31 30 32 30 33 30 34 30 35 30 36 30 37 30 38 30 39 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 "
           "34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31")
RX_0200 = ("02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 "
           "36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 "
           "36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 "
           "3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 "
           "30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 "
           "36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03")
RX_63 = "60 63 00 00"
RX_6010 = ("60 00 ?? ?? 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 "
           "5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 "
           "50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 "
           "## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01 DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 "
           "31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F DF EE 26 01 00")
RX_6011 = ("60 00 ?? ?? 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? "
           "9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 "
           "## ## ## ## ## ## ## ## ## ## ## FF EE 01 04 DF 30 01 01 DF EE 26 01 00")
RX_6012 = ("60 00 ?? ?? 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? "
           "9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 "
           "## ## ## ## ## ## ## ## ## ## ## 9F 5B 00 FF EE 01 04 DF 30 01 01 DF EE 26 01 00")


def at_02_40(prompt, expect, label, failed):
    # 02-40 after sleep: reader must wake up (RUN mode), then read the card
    time.sleep(1.5)
    section("02-40 Activate Transaction Command")
    # TIMEOUT 5500 in PM025.txt = Docklight "Waiting for 5.5 sec..." (no response expected yet)
    DL.SetWindowText("Black", "Waiting for 5.5 sec...")
    DL.SendCommand("02-40")
    if not ask("Reader is RUN mode?"):
        failed.append("Reader is RUN mode after 02-40")
        DL.SendCommand("05-01")
        time.sleep(1)
        return False
    DL.ShowMessageBox("Card", prompt, 0)
    if not wait_data(expect, label):
        failed.append(label + " card data")
        return False
    return True


def at_icc(failed):
    # 60-10 > insert card > 60-11 > 60-12, each: 60-63 status first, then the final response
    time.sleep(0.5)
    ok = True
    for tid, title, expect, label in [
            ("60-10", "60-10 Contact Start Transaction", RX_6010, "60-10 00 10"),
            ("60-11", "60-11 Contact Authenticate Transaction", RX_6011, "60-11 00 04"),
            ("60-12", "60-12 Contact Apply Host Response", RX_6012, "60-12 00 02")]:
        section(title)
        ok = step(tid, RX_63, "60-xx 63 status")
        if not ok:
            failed.append("[" + tid + "] 60-xx 63 status")
        else:
            if tid == "60-10":
                DL.ShowMessageBox("Card", "Click OK, insert card (EMV Test Card, T=0)", 0)
            ok = wait_data(expect, label)
            if not ok:
                failed.append("[" + tid + "] " + label)
        if tid == "60-12":
            DL.ShowMessageBox("Card", "Remove card, click OK", 0)
        if not ok:
            break
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM025")
result = True

# Ping the reader (Docklight does not check the response)
section("18-01 Ping")
DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: idle 05 / sleep 14 (sec)
section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
time.sleep(1)
if not result:
    setup_fail("F0-00 Set PMC Status (05 idle/ 14 sleep)")

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")

# ---- Start test: operator chooses CL/ MSR/ CT, 10 sleep/ wake-up cycles each, until STOP
FUNCS = {"1": "CL", "2": "MSR", "3": "CT"}
if result:
    choice = choose_function()
    while result and choice != "4" and choice != "":
        func = FUNCS.get(choice, "unknown choice '" + choice + "'")
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "** " + choice + "=" + func + " **")
        for i in range(1, CYCLES + 1):
            name = func + " cycle " + str(i)
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, CYCLES, name))
            failed = []
            try:
                DL.SetWindowText("Black", "Waiting for 6 sec...")
                time.sleep(6)
                # After 6 sec the reader must be in sleep (not RUN) mode
                if ask("Reader is RUN mode?"):
                    failed.append("Reader is not in sleep mode before the transaction")
                    result = False
                elif choice == "1":
                    result = at_02_40("Click OK, tap VISA MSD card", RX_0223, "02 23", failed)
                elif choice == "2":
                    result = at_02_40("Click OK, swipe IDT test card", RX_0200, "02 00", failed)
                elif choice == "3":
                    result = at_icc(failed)
                # other input: Docklight runs the cycle without a transaction
            except Exception as e:
                result = False
                failed.append("Script error: " + str(e))
                DL.SetWindowText("Red", "Script error: " + str(e))
            if not result:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + name + "] " + ", ".join(failed) + " FAIL")
                DL.fails = DL.fails + 1
                break
            DL.SetWindowText("Green", name + ": PASS")
            time.sleep(0.5)
        if result:
            choice = choose_function()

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
