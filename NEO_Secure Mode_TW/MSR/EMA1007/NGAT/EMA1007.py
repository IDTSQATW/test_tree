#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1007 - For Vendi design: swipe a MagStripe card and check LED/ LCD/ Buzzer behavior
#           under 3 UI schemes (modified from AC011-1) (converted from EMA1007.pts)
# Commands are the TIDs in EMA1007.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA1007")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2 (GR/ NEO1/ USAT)"))
result = True
sfx = " (NEO2)" if isNEO2 else ""

if DL.ShowMessageBox("", "Does reader support LCD?", 0) == 1:
    # ---- Poll on demand, burst off, DF7D
    for title, tid, expect, label in [
            ("Poll on Demand", "Poll on Demand", "01 00 00 00", "Poll Response"),
            ("Burst mode: OFF", "burst off" + sfx, "04 00 00 00", "burst ok resp"),
            ("DF7D = 01", "DF7D = 01" + sfx, "04 00 00 00", "04 00")]:
        if not result:
            break
        section(title)
        result = step(tid, expect, label)
        if not result:
            setup_fail(title)

    # ---- Start test: 3 UI schemes, swipe the IDT test card and check Buzzer/ LED/ LCD
    #      (a failed scheme does not stop the next one, as in Docklight)
    if result:
        ROUNDS = [
            ("ViVOpay", "vivopay ui" + sfx,
             "Click OK and then swipe IDT test card; check Buzzer/ LED behavior",
             "Does reader has correct behavior (Beep 200ms/ all LED flash 200ms)?"),
            ("VISA Wave", "visawave ui" + sfx,
             "Click OK and then swipe IDT test card; check Buzzer/ LED behavior",
             "Does reader has correct behavior (No Beep/ No LED response)?"),
            ("EMEA", "emea ui" + sfx,
             "Click OK and then swipe IDT test card; check Buzzer/ LED/ LCD",
             "Does reader has correct behavior (Beep 400ms/ all LED flash 500ms)?"),
        ]
        cmd = "Activate Transaction (02-40)"
        # Expected card data (Docklight receive sequence "idt resp_2T")
        IDT_RESP_2T = "02 00 ?? ?? ?? DF EE 25 02 00 11 DF EE 23"
        for i, (scheme, uitid, prompt, question) in enumerate(ROUNDS):
            DL.SetWindowText("Black", "")
            DL.SetWindowText("Blue", "==================== [%d/%d] UI scheme: %s ====================" % (i + 1, len(ROUNDS), scheme))
            try:
                missing = []
                if not step(uitid, "04 00 00 00", "ui ok resp"):
                    missing.append("UI scheme command (" + uitid + ")")
                else:
                    DL.ShowMessageBox("Card", prompt, 0)
                    DL.SetWindowText("Blue", "--- " + cmd)
                    if not step(cmd, IDT_RESP_2T, "idt resp_2T"):
                        missing.append("idt resp_2T")
                    elif DL.ShowMessageBox("UI", question, 0) != 1:
                        missing.append("Buzzer/ LED/ LCD behavior (operator answered No)")
                for name in missing:
                    DL.SetWindowText("Red", name + ": FAIL")
                if missing:
                    DL.SetWindowText("Red", "** FAIL **")
                    fail_log.append("[UI scheme " + scheme + "] " + ", ".join(missing) + " FAIL")
                    DL.fails = DL.fails + 1
                else:
                    DL.SetWindowText("Green", "ui ok resp / idt resp_2T / behavior: PASS")
            except Exception as e:
                DL.SetWindowText("Red", "Script error: " + str(e))
                fail_log.append("[UI scheme " + scheme + "] Script error: " + str(e))
                DL.fails = DL.fails + 1
            time.sleep(0.5)
else:
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "The reader does NOT support LCD. SKIP this case.")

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
