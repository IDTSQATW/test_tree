#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMT3000 - Whitelist (VISA MSD card): MSR data is plaintext only while the card is whitelisted
# Converted from EMT3000.pts: the Docklight script has no automated steps, only the manual test
# procedure in comments (steps 1-7) and the sequences in EMT3000.ptp. This script guides the operator
# through those steps and checks the results the procedure describes.
# Pre-condition: the reader is data encryption ON status.
# Commands are the TIDs in EMT3000.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def record(title, missing, ok_text):
    # Log the result of one round and add failed checks to fail_log
    for name in missing:
        DL.SetWindowText("Red", name + ": FAIL")
    if missing:
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
        DL.fails = DL.fails + 1
    else:
        DL.SetWindowText("Green", ok_text + ": PASS")


# Expected data (Docklight receive sequences in EMT3000.ptp)
RSP_2C51 = "FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 31"
TRACK2 = "3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F"


def swipe(title, plaintext):
    # AT cmd + swipe VISA MSD card; plaintext=True: track 2 must be plaintext, else it must not be
    DL.ShowMessageBox("Card", "Click OK --> Swipe VISA MSD card", 0)
    section("AT cmd")
    DL.SendCommand("AT cmd")
    data = " ".join(responses())
    missing = []
    if not has(HDR + " 02 00", data):
        missing.append("02 00")
    if plaintext and not has(TRACK2, data):
        missing.append("VISA MSD track 2 data (plaintext) not found")
    if (not plaintext) and has(TRACK2, data):
        missing.append("VISA MSD track 2 data is plaintext (encrypted expected)")
    record(title, missing, "02 00 / track 2 " + ("plaintext" if plaintext else "encrypted"))


def get_whitelist(title, expect, label):
    # PT mode ON, 2C-51 Get Whitelist, PT mode OFF
    section("PT mode ON")
    DL.SendCommand("PT mode ON")
    time.sleep(0.5)
    section("2C-51 Get Whitelist")
    DL.SendCommand("2C-51 Get Whitelist")
    data = " ".join(responses())
    time.sleep(0.5)
    section("PT mode OFF")
    DL.SendCommand("PT mode OFF")
    missing = [] if has(expect, data) else [label]
    record(title, missing, label)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMT3000")
DL.ShowMessageBox("", "Pre-condition: the reader is data encryption ON status. Click OK to start.", 0)

ROUNDS = [
    "1) No whitelist: AT cmd, swipe VISA MSD card (encrypted data)",
    "2) Set Whitelist-Nonce with PKI-RKI tool",
    "3) Get Whitelist (2C-51 resp)",
    "4) Whitelisted: AT cmd, swipe VISA MSD card (plaintext data)",
    "5) Clear Whitelist 91-14 with PKI-RKI tool",
    "6) Get Whitelist (status 0A)",
    "7) Whitelist cleared: AT cmd, swipe VISA MSD card (encrypted data)",
]
for i, title in enumerate(ROUNDS):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), title))
    try:
        if i == 0 or i == 6:
            swipe(title, False)
        elif i == 3:
            swipe(title, True)
        elif i == 1:
            DL.ShowMessageBox("PKI-RKI tool", "Use PKI-RKI tool, \\SMFG\\Start PCI Secure CMD\\Set Whitelist-Nonce\\, select file \"Whitelist setting for VISA MSD card.txt\", reboot the reader --> Click OK", 0)
        elif i == 4:
            DL.ShowMessageBox("PKI-RKI tool", "Use PKI-RKI tool, \\SMFG\\Start PCI Secure CMD\\Clear Whitelist 91-14, reboot the reader --> Click OK", 0)
        elif i == 2:
            get_whitelist(title, RSP_2C51, "2C-51 resp")
        elif i == 5:
            get_whitelist(title, HDR + " 2C 0A", "2C 0A")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0:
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
