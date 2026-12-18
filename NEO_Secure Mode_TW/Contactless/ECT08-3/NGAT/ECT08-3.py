#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT08-3 - Secure mode, ViVOtech test card in auto poll (03-00), data encryption C7-36 = 03: masked + encrypted tracks (converted from ECT08-3.pts)
# Commands are the TIDs in ECT08-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
result = True   # False after a failed setup step / missing response: the rest is skipped (as in Docklight)
round_no = 0

# Expected data (Docklight receive sequences from ECT08-3.ptp, "??" = any byte)
P = {
    "Tag FFEE12": "FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01",
    "Tag 9F35": "9F 35 01 ??",
    "Tag 9F39": "9F 39 01 91",
    "Track 1 - Enc dukpt": "FF EE 13 C1 40 52 6D 3A 9E 24 7A F1 F0 AF 9F E5 BB 4E CF C0 2A ED 56 DE 08 D2 93 57 89 99 44 7F 23 85 0E AB 70 6B 60 14 E9 1B 28 BA 41 4D D5 55 BD 67 4C 2D 9C A0 3B BA CD 45 C6 DD 45 70 40 7B 9F EC 61 51 D2 FF EE 14 A1",
    "Track 2 - Enc dukpt": "FF EE 14 C1 30 C4 FB EB CE C9 85 42 26 33 94 51 B4 E3 C9 F2 3F C0 97 90 BA 22 A7 74 40 63 A2 80 D2 87 7B D0 35 80 FC 59 DF 7C ED 7A 06 AA E5 E5 53 9A CE 3C 9F 9F 35",
    "Tag FFEE01": "FF EE 01 04 DF 30 01 00",
    "Tag DFEE26": "DF EE 26 01 C1",
    "Track 1 - mask": "FF EE 13 A1 39 2A 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1",
    "Track 2 - mask": "FF EE 14 A1 25 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 3D 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C1 FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01 FF EE 13 A1",
}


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


def setup(title, tid, expect, wait=0):
    # Setup step: skipped after an earlier failure; a failure skips the rest of the test
    global result
    if not result:
        return
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)
    elif wait:
        time.sleep(wait)


def precondition():
    # Erase all keys, set the DUKPT key encryption type and read it back
    global result
    for title, tid, expect in [
            ("Erase All Keys", "Erase All Keys", "83 00 00 00"),
            ("Set DUKPT Key Encryption Type", "0-use TDES to encrypt (C7-32)", "C7 00 00 00"),
            ("Get DUKPT Key Encryption Type", "Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00")]:
        if not result:
            return
        section(title + "...")
        result = step(tid, expect)
        if not result:
            setup_fail(title)
            return
    DL.SetWindowText("Black", "OK!")


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    global result
    if not result:
        return
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00"),
            ("Load KPK", "80 00 00 00"),
            ("Load DUKPT key (key index 5)", "81 00 00 00")]:
        result = step(tid, expect)
        if not result:
            setup_fail(tid)
            return
    DL.SetWindowText("Black", "OK!")


def card_round(title, msg, tid, resp_name, checks, absent=None, wait=0):
    # One card tap: send the command, check the response format, then every expected item
    global result, round_no
    if not result:
        return
    round_no += 1
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (round_no, N_ROUNDS, title))
    try:
        DL.ShowMessageBox("Card", msg, 0)
        if wait:
            time.sleep(wait)
        DL.SendCommand(tid)
        data = " ".join(responses())
        if not has(P[resp_name], data):
            DL.SetWindowText("Red", "[" + resp_name + "] not received")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + resp_name + " not received, remaining tests skipped")
            DL.fails = DL.fails + 1
            result = False
            return
        DL.SetWindowText("Green", "[" + resp_name + "] received")
        missing = [name for name, pat in checks if not has(pat, data)]
        for name, pat in (absent or []):
            if has(pat, data):
                missing.append(name + " (must be absent)")
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            names = [n for n, p in checks] + [n + " absent" for n, p in (absent or [])]
            DL.SetWindowText("Green", " / ".join(names) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)


def checks_of(items):
    # [(label, Docklight receive sequence name)] -> [(label, pattern)]
    return [(label, P[seq]) for label, seq in items]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECT08-3")
N_ROUNDS = 1

# ---- Pre-condition
precondition()
loadkey_D()
setup("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00")
setup("Auto Poll", "Auto Poll", "01 00 00 00")
setup("Burst mode Off", "burst mode off", "04 00 00 00")

# ---- Start test: tap the card, then check every expected item in the 03-00 response
CHECKS = checks_of([
    ("Tag FFEE12", "Tag FFEE12"),
    ("Tag 9F35", "Tag 9F35"),
    ("Tag 9F39", "Tag 9F39"),
    ("Track 1 - Enc dukpt", "Track 1 - Enc dukpt"),
    ("Track 2 - Enc dukpt", "Track 2 - Enc dukpt"),
    ("Tag FFEE01", "Tag FFEE01"),
    ("Tag DFEE26", "Tag DFEE26"),
    ("Track 1 - mask", "Track 1 - mask"),
    ("Track 2 - mask", "Track 2 - mask"),
])
card_round("03-00 Get Transaction Result", "Click OK and then Tap ViVOtech test card", "03-00", "03-00 resp", CHECKS, wait=5)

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
