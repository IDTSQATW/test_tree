#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS005 - Blackboard: no transact keys -> VAS/SmartTap read of Blackboard credentials must fail (converted from BTS005.pts)
# Commands are the TIDs in BTS005.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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


def send_only(tid):
    # Docklight sends this command without waiting for a specific response
    DL.SendCommand(tid)
    DL.SetWindowText("Black", "[" + tid + "] sent (response not checked)")
    time.sleep(0.3)


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def vas_read(tid, label):
    # Send a 02-40 command; status must be 02 57 or 02 0A, then a "no data" tag must be present
    start = time.time()
    sent = DL.SendCommand(tid)   # False = no reply
    data = " ".join(card_replies(start, 10000)) if sent else ""   # same as TIMEOUT: in the .txt
    missing = []
    if has(HDR + " 02 57", data) or has(HDR + " 02 0A", data):
        DL.SetWindowText("Green", "[02 57 / 02 0A] received")
        if isNEO2:
            if has("DF EE 02", data):
                DL.SetWindowText("Green", "[Tag DFEE02] received")
            else:
                missing.append("Tag DFEE02")
        else:
            if has("DF 02", data) or has("FF EE 1F", data):
                DL.SetWindowText("Green", "[Tag DF02 / FFEE1F] received")
            else:
                missing.append("Tag DF02 / FFEE1F")
    else:
        missing.append("Status 02 57 / 02 0A")
    for name in missing:
        DL.SetWindowText("Red", name + ": FAIL")
    if missing:
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[" + label + "] " + ", ".join(missing) + " FAIL")
        DL.fails = DL.fails + 1
    else:
        DL.SetWindowText("Green", label + ": PASS")
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS005")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition: on NEO2 the operator confirms the reader has no key (OK = Yes, Cancel = No)
readercheck = True
if isNEO2:
    readercheck = (DL.ShowMessageBox("", "Did reader has no any key (ex. Data key, transact keys..., etc)?", 0) == 1)

if not readercheck:
    DL.SetWindowText("Red", "Please reset first...")
    DL.SetWindowText("Red", "1) Erase all keys")
    setup_fail("Reader has no key (operator answered No)")
    result = False

if result:
    if not isNEO2:
        section("Erase All Key")
        result = step("Erase All Key", "83 00 00 00")
        if not result:
            setup_fail("Erase All Key")

if result:
    # Docklight sends these without checking the response
    for tid in ["(C7-6D) Del Key Block", "(C7-69) Del BlackBoard Private Key", "(C7-69) Del BlackBoard LTPK"]:
        section(tid)
        send_only(tid)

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

# ---- Transact key commands: without keys C7-6B must return C7 90 and C7-6C must return C7 4B
if result:
    for tid, expect in [
            ("(C7-6B) Get the next DEK KSN", "C7 90 00 00"),
            ("(C7-6C) Set KTK Private Key KSN 01h", "C7 4B 00 00"),
            ("(C7-67) Set Card Key - Take about 15 seconds", None)]:
        if not result:
            break
        section(tid)
        if expect is None:
            send_only(tid)
        else:
            result = step(tid, expect)
            if not result:
                setup_fail(tid)

# ---- Start test: tap 4 Blackboard credentials, each with Apple VAS and SmartTap 2
if result:
    CARDS = [
        "Tap ApplePay w/ Blackboard card (AOU1264501 w/ Camden University card)",
        "Tap GooglePay w/ Blackboard card (SQA160906001 w/ IDTech1 Customer card)",
        "Tap Blackboard Mifare Classic card (226200599)",
        "Tap Blackboard DESFire EV2 card (9998881234567891)",
    ]
    vas_tid = "(02-40) Apple VAS (NEO2)" if isNEO2 else "(02-40) Apple VAS"
    for i, card in enumerate(CARDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARDS), card))
        for tid, name in [(vas_tid, "(02-40) Apple VAS"), ("(02 40) SmartTap 2", "(02 40) SmartTap 2")]:
            label = name + " / card " + str(i + 1)
            try:
                DL.ShowMessageBox("Card", "Click OK --> " + card, 0)
                section(name)
                vas_read(tid, label)
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[" + label + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
            time.sleep(0.5)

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
