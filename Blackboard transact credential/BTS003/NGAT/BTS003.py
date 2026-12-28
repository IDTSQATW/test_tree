#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS003 - Blackboard ECP 2.0: Mifare Classic card, plaintext data (converted from BTS003.pts)
# Commands are the TIDs in BTS003.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def card_replies(start, limit_ms):
    # Replies of a 02-40. A reader with contact (CT) support answers 02 63 first and sends
    # the card result later: keep reading until it comes, up to limit_ms after the send.
    out = responses()
    while out and not [r for r in out if HDR + " 02 " in r and HDR + " 02 63" not in r]:
        if (time.time() - start) * 1000 >= limit_ms:
            DL.SetWindowText("Orange", "No card result after 02 63 within %d ms" % limit_ms)
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        r = " ".join(re.findall("..", "".join(str(r or "").upper().split())))
        if r:
            DL.SetWindowText("Black", "RX: " + r)
            out.append(r)
        else:
            time.sleep(0.05)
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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def precondition():
    # Erase all keys, set DUKPT key encryption type = TDES and read it back
    section("Erase All Keys...")
    if not step("Erase All Key", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("Set DUKPT Key Encryption Type - TDES", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT account key: 2 plaintext KPK components, KPK, then the account key
    section("Loading DUKPT key...")
    for tid, expect, item in [
            ("Load Plan Key 1", "80 00 00 00", "Load Plaintext KPK Component (the 1st)"),
            ("Load Plan Key 2", "80 00 00 00", "Load Plaintext KPK Component (the last)"),
            ("Load KPK", "80 00 00 00", "Load KPK"),
            ("Load Account key", "81 00 00 00", "Load Account key")]:
        if not step(tid, expect):
            setup_fail(item)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS003")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition
# NEO2: the operator must confirm the reader already has the transact keys (OK = Yes, Cancel = No)
readercheck = True
if isNEO2:
    readercheck = (DL.ShowMessageBox("", "Did reader has transact keys already?", 0) == 1)

if readercheck:
    section("Data Encrypt disable")
    result = step("Data Encrypt disable", "C7 00 00 00")
    if not result:
        DL.SetWindowText("Red", "** Please set data encryption off first... (C7-36 = 00)")
        setup_fail("Data Encrypt disable")

    if result and not isNEO2:
        result = precondition()
        if result:
            result = loadkey_D()

    if result:
        # Delete the key block; the response is not checked (as in Docklight)
        section("(C7-6D) Del Key Block")
        DL.SendCommand("(C7-6D) Del Key Block")
        DL.SetWindowText("Black", "Sent (response not checked)")
        time.sleep(0.5)

    for title, tid, expect in [
            ("(04-00) DFED3F disable VAS Encryption", "(04-00) DFED3F disable VAS Encryption", "04 00 00 00"),
            ("(04-00) DFEF4B Enable Transact Output", "(04-00) DFEF4B Enable Transact Output", "04 00 00 00"),
            ("Poll on demand", "Poll on demand", "01 00 00 00"),
            ("Burst mode off", "Burst mode off (NEO2)" if isNEO2 else "Burst mode off", "04 00 00 00")]:
        if not result:
            break
        section(title)
        result = step(tid, expect)
        if not result:
            setup_fail(title)

    # ---- Start test: load the transact card key (not NEO2 only)
    if not isNEO2:
        for tid, expect, label in [
                ("(C7-6B) Get the next DEK KSN", "C7 00 00 0A 62 99 49 01 2C 00 04 60 00 01 CD 01", "C7-6B resp"),
                ("(C7-6C) Set KTK Private Key KSN 01h", "C7 00 00 00", "C7 00"),
                ("(C7-67) Set Card Key - Take about 15 seconds", "C7 00 00 00", "C7 00")]:
            if not result:
                break
            section(tid)
            result = step(tid, expect, label)
            if not result:
                setup_fail(tid)

    # ---- Tap the Blackboard Mifare Classic card with 6 different 02-40 commands
    if result:
        sfx = " (NEO2)" if isNEO2 else ""
        CARD_CMDS = [
            "(02-40) Apple VAS" + sfx,
            "(02 40) SmartTap 2",
            "02-40 w/ AppleVAS -- VAS or PAY" + sfx,
            "02-40 w/ AppleVAS -- VAS and PAY" + sfx,
            "02-40 w/ SmartTAP -- VAS or PAY",
            "02-40 w/ SmartTAP -- VAS and PAY",
        ]
        # Expected data in the 02-40 response (Docklight receive sequences)
        CHECKS = [
            ("02-40 resp", HDR + " 02 00 ?? ?? " + ("21" if isNEO2 else "01")),
            ("Tag DFEF4C/ DFEF4D", "DF EF 4C 06 00 00 00 00 10 00 DF EF 4D 10 39 39 39 38 38 38 30 32 32 36 32 30 30 35 39 39"),
            ("Tag DFEE26", "DF EE 26 02 21 00" if isNEO2 else "DF EE 26 01 01"),
            ("Tag 9F39", "9F 39 01 07"),
            ("Tag DF30", "DF EE 30 01 00" if isNEO2 else "DF 30 01 00"),
        ]
        for i, cmd in enumerate(CARD_CMDS):
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
            try:
                DL.ShowMessageBox("Card", "Click OK --> Tap Blackboard Mifare Classic card (226200599)", 0)
                start = time.time()
                sent = DL.SendCommand(cmd)   # False = no reply
                data = " ".join(card_replies(start, 10000)) if sent else ""   # same as TIMEOUT: in the .txt
                missing = [name for name, pat in CHECKS if not has(pat, data)]
                for name in missing:
                    DL.SetWindowText("Red", name + ": FAIL")
                if missing:
                    DL.SetWindowText("Red", "** FAIL **")
                    fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                    DL.fails = DL.fails + 1
                else:
                    DL.SetWindowText("Green", "02-40 resp / DFEF4C / DFEF4D / DFEE26 / 9F39 / DF30: PASS")
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + cmd + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
            time.sleep(0.5)
else:
    DL.SetWindowText("Red", "Please check first...")
    DL.SetWindowText("Red", "1) Is the reader GR or NEO2 platform?")
    DL.SetWindowText("Red", "2) Does reader has transact keys already?")
    DL.fails = DL.fails + 1
    fail_log.append("[Pre-condition] Reader has no transact keys (operator answered Cancel), test skipped")
    result = False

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
