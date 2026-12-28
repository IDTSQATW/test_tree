#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS005 - Blackboard ECP 2.0 reject card condition, plaintext data (converted from BTS005.pts)
# Commands are the TIDs in BTS005.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def reject_check(card, title, tid):
    # Tap the card, send one 02-40 command and check the reader rejects it:
    # status 57 or 0A, then Tag DFEE02 (NEO2) / Tag DF02 or FFEE1F (not NEO2)
    DL.ShowMessageBox("Card", "Click OK --> " + card, 0)
    section(title)
    start = time.time()
    sent = DL.SendCommand(tid)   # False = no reply
    data = " ".join(card_replies(start, 10000)) if sent else ""   # same as TIMEOUT: in the .txt
    failed = None
    if has(HDR + " 02 57", data) or has(HDR + " 02 0A", data):
        DL.SetWindowText("Green", "[02 57 / 02 0A] received")
        if isNEO2:
            if has("DF EE 02", data):
                DL.SetWindowText("Green", "[Tag DFEE02] received")
            else:
                DL.SetWindowText("Red", "[Tag DFEE02] not received")
                failed = "Tag DFEE02"
        else:
            if has("DF 02", data) or has("FF EE 1F", data):
                DL.SetWindowText("Green", "[Tag DF02 / FFEE1F] received")
            else:
                DL.SetWindowText("Red", "[Tag DF02 / FFEE1F] not received")
                failed = "Tag DF02 / FFEE1F"
    else:
        DL.SetWindowText("Red", "[02 57 / 02 0A] not received")
        failed = "02 57 / 02 0A resp"
    if failed:
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[" + card + " - " + title + "] " + failed + " FAIL")
        DL.fails = DL.fails + 1
    time.sleep(0.5)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS005")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition
if not isNEO2:
    section("Erase All Key")
    result = step("Erase All Key", "83 00 00 00")
    if not result:
        setup_fail("Erase All Key")

for title, tid, expect in [
        ("Data Encrypt Enable (ALL)", "Data Encrypt Enable (ALL)", "C7 00 00 00"),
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

# ---- Start test: delete the campus card key block and the Blackboard keys
# (Docklight does not check these responses)
if result:
    for tid in ["(C7-6D) Del Campus Card Key Block",
                "(C7-69) Del BlackBoard Private Key",
                "(C7-69) Del BlackBoard LTPK"]:
        section(tid)
        DL.SendCommand(tid)
        DL.SetWindowText("Black", "Sent (response not checked)")
        time.sleep(0.3)

# ---- Tap each card with Apple VAS and SmartTap 2: the reader must reject it and beep twice
if result:
    CARDS = [
        "Tap ApplePay w/ Blackboard card (AOU1264501 w/ Camden University card)",
        "Tap GooglePay w/ Blackboard card (SQA160906001 w/ IDTech1 Customer card)",
        "Tap Blackboard Mifare Classic card (226200599)",
        "Tap Blackboard DESFire EV2 card (9998881234567891)",
        "Tap SWARTHMORE card",
        "Tap UID1:04 96 1F 2A AB 1D 90 card",
    ]
    for i, card in enumerate(CARDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARDS), card))
        try:
            reject_check(card, "(02-40) Apple VAS", "(02-40) Apple VAS (NEO2)" if isNEO2 else "(02-40) Apple VAS")
            reject_check(card, "(02 40) SmartTap 2", "(02 40) SmartTap 2")
            # OK = Yes, Cancel = No
            if DL.ShowMessageBox("Buzzer", "Does reader has 2 beeps sound?", 0) != 1:
                DL.SetWindowText("Red", "** FAIL >>>>> Buzzer incorrect!")
                fail_log.append("[" + card + "] Buzzer incorrect FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "Buzzer: 2 beeps OK")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + card + "] Script error: " + str(e))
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
