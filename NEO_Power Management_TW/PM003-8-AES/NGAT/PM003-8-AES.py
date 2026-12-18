#!/usr/bin/env python
# -*- coding: utf-8 -*-
# PM003-8-AES - Power management: F0-00, 02-40 MSR swipe from LLS, data encryption AES (converted from PM003-8-AES.pts)
# Commands are the TIDs in PM003-8-AES.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def norm(s):
    return " ".join(str(s).upper().split())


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
        out.append(norm(r))
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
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


def step_no_resp(tid, expect, label=None):
    # Send a TID while the reader should be in sleep mode: PASS if HDR + expect is NOT received
    DL.SendCommand(tid)
    got = has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if got:
        DL.SetWindowText("Red", "[" + name + "] received, but the reader should be in sleep mode")
    else:
        DL.SetWindowText("Green", "[" + name + "] not received (reader is in sleep mode)")
    time.sleep(0.5)
    return not got


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def wait(sec):
    DL.SetWindowText("Black", "Waiting for " + str(sec) + " sec...")
    time.sleep(sec)


def fail(item, detail="FAIL"):
    # A test step failed: count it and skip the remaining steps (as Docklight does)
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + detail + ", remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def ask(question):
    # Docklight Yes/No box: OK = Yes, Cancel = No
    yes = (DL.ShowMessageBox("", question, 0) == 1)
    DL.SetWindowText("Black", question + " -> " + ("Yes" if yes else "No"))
    return yes


def check_operator(question, expect_yes, item):
    # Operator confirmation (LED / RUN mode check); FAIL if the answer is not the expected one
    yes = ask(question)
    if yes == expect_yes:
        DL.SetWindowText("Green", "[" + item + "] PASS")
        return True
    fail(item, "operator answered " + ("Yes" if yes else "No") + " (expected " + ("Yes" if expect_yes else "No") + ")")
    return False


def wait_card_data(expect, timeout_ms, label):
    # The card data arrives after the operator swipes/taps, i.e. after the command itself timed out.
    # Check the command's own responses first, then poll DL.GetResponse() until timeout.
    # NOTE: the DL.GetResponse() path is not verified on hardware yet.
    data = " ".join(responses())
    end = time.time() + timeout_ms / 1000.0
    while not has(HDR + " " + expect, data) and time.time() < end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r is not None and str(r).strip() != "":
            data = data + " " + norm(r)
        else:
            time.sleep(0.1)
    ok = has(HDR + " " + expect, data)
    if data.strip():
        DL.SetWindowText("Black", data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    return ok


def summary(result):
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



def precondition():
    # Erase all keys, set DUKPT key encryption type = AES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00", "erase key ok"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00", "set dukpt type"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01", "get dukpt type"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT data key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect, label in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00", "load kpk ok"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00", "load kpk ok"),
            ("Load KPK", "80 00 00 00", "load kpk ok"),
            ("Load DUKPT key (key index 5)", "81 00 00 00", "dukpt ok")]:
        if not step(tid, expect, label):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PM003-8-AES")
DL.SetWindowText("Black", "Objective: cmd F0-00 test (02-40 MSR swipe wakes the reader from LLS, data encryption AES)")
result = True

DL.SendCommand("18-01 Ping")
time.sleep(3)

# ---- Pre-condition: keys, data encryption, PMC status
result = precondition()
if result:
    result = loadkey_D()

if result:
    section("Data Encryption: Enable")
    result = step("Data Encryption Enable (C7-36)", "C7 00 00 00", "enc on")
    if not result:
        setup_fail("Data Encryption Enable")

if result:
    section("F0-00 Set PMC Status (05 idle/ 14 sleep)")
    result = step("F0-00 Set PMC Status (05 idle/ 14 sleep)", "F0 00 00 00", "F0-00 ok resp")
    if not result:
        setup_fail("F0-00 Set PMC Status")
    time.sleep(1)

if result:
    section("F0-01 Get PMC Status")
    result = step("F0-01 Get PMC Status", "F0 00 00 02 05 14", "F0-01 ok resp")
    if not result:
        setup_fail("F0-01 Get PMC Status")
    time.sleep(0.5)

# ---- 2x 02-40: the reader must wake up to RUN mode, then swipe Discover (encrypted output)
RESP = ["02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A E4 4A CA A5 26 DD 68 74 E0 77 D2 64 97 64 02 AE F9 05 A6 30 FC 7E 1C B8 96 7E 51 88 26 9E CC 27 36 D4 FF E8 BF B9 14 7E BC F9 DC C2 54 87 8F B4 6D 7A 83 2C 49 26 53 B9 CD 61 8E 93 42 58 4F 8E 93 FB B2 57 35 DE A0 75 59 7C 60 BE F0 15 6B 65 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 F5 FD 93 69 15 35 7A BA BB 46 0B 23 3B 21 87 DE 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA",
        "02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A A6 66 15 8D 9F 07 91 89 B9 9F 30 4C DD 92 60 65 B7 0D 86 E6 A8 A3 B6 FD EE 1D 73 C7 8C 3E EF 81 99 56 E5 59 6C D7 39 67 65 B3 DA D1 9C 96 92 23 02 4D F3 FD BB 87 FC 9D 4B 2F A9 E3 69 19 D3 41 92 E5 CB 0A D0 9D 38 CF 27 6D B7 34 D0 94 B1 8F 9D 84 9A 12 D9 EF 40 31 2B 87 37 09 FC 71 E6 2E FB 2E 3F D8 58 E3 EB E3 FF 64 3D 07 44 7A 92 14 78 D1 C8 73 32 A3 E7 CD 41 4D 7D 69 D3 28 F5 2C 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 02 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA"]
for k in [1, 2]:
    if not result:
        break
    item = "02-40 (%d/2)" % k
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/2] 02-40 Activate Transaction Command ====================" % k)
    try:
        time.sleep(5)
        section("02-40 Activate Transaction Command")
        # TIMEOUT 5500 in the .txt = Docklight "dl.pause 5500" after sending (no response before the swipe)
        DL.SendCommand("02-40")
        if not ask("Reader is RUN mode?"):
            DL.SendCommand("05-01")
            fail(item, "reader not in RUN mode after 02-40")
            result = False
        else:
            if k == 1:
                DL.ShowMessageBox("Card", "Click OK, swipe Discover (PAN=xxxx....0125)", 0)
            else:
                DL.ShowMessageBox("Card", "Click OK, swipe Discover via contrary direction", 0)
            result = wait_card_data(RESP[k - 1], 10000, "02 00 - " + str(k))
            if not result:
                fail(item, "02 00 - " + str(k) + " FAIL")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + item + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# ---- Idle -> sleep: ping answers after 7 sec, no answer after a further 26 sec (sleep), next ping wakes the reader
if result:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== Idle -> sleep check ====================")
    try:
        wait(7)
        section("18-01 Ping")
        result = step("18-01 Ping", "18 00 00 00", "18 00")
        if not result:
            fail("18-01 Ping (after 7 sec)")
        if result:
            wait(26)
            section("18-01 Ping (reader in sleep mode: no response expected)")
            result = step_no_resp("18-01 Ping", "18 00 00 00", "18 00")
            if not result:
                fail("18-01 Ping in sleep mode", "response received")
        if result:
            section("18-01 Ping")
            result = step("18-01 Ping", "18 00 00 00", "18 00")
            if not result:
                fail("18-01 Ping (wake up)")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Sleep check] Script error: " + str(e))
        DL.fails = DL.fails + 1
        result = False

# ---------------- Result ----------------
summary(result)
