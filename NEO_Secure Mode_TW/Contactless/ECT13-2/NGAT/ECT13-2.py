#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT13-2 - Secure mode, VISA MSD in auto poll (03-00), data encryption C7-36 = 02 (TDES DUKPT): masked + encrypted tracks (converted from ECT13-2.pts)
# Commands are the TIDs in ECT13-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected data (Docklight receive sequences from ECT13-2.ptp, "??" = any byte)
P = {
    "Tag FFEE12": "FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F35": "9F 35 01 ??",
    "Tag 9F39": "9F 39 01 91",
    "Tag FFEE01": "FF EE 01 08 DF 30 01 00 DF 5B 01 08",
    "Track 1 - Enc dukpt": "FF EE 13 C1 50 6B C3 42 CC 96 27 3A B8 F2 80 FF 7B 96 31 3A B7 05 41 04 1E 4B 12 1A 75 DF B6 B7 6C 02 91 FA C0 20 7F 24 29 BD DC B8 0B F6 3C 9B DB 96 7E 80 41 F0 86 6D FD 23 47 55 5A C7 96 3E 69 33 3F 34 68 59 95 8E 14 59 17 ED 97 C8 97 52 A3 0F 6C B8 B0 FF EE 14 A1",
    "Track 2 - Enc dukpt": "FF EE 14 C1 30 3E 91 98 61 BC E4 10 3F 69 82 BA 5D E7 4E 55 B7 3A 61 76 9E 97 58 43 5C 40 A5 39 62 78 CE 60 91 E6 C7 90 21 63 DF BD 41 71 A2 4A 05 A5 43 43 6A",
    "Tag DFEE26": "DF EE 26 01 51",
    "Track 1 - mask": "FF EE 13 A1 4C 2A 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1",
    "Track 2 - mask": "FF EE 14 A1 25 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 3D 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 51 FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01 FF EE 13 A1",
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
DL.SetWindowText("Blue", "TEST CASE: ECT13-2")
N_ROUNDS = 1

# ---- Pre-condition
setup("04-F0", "04-F0", "04 00 00 00", 7)
precondition()
loadkey_D()
setup("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00")
setup("Auto Poll", "Auto Poll", "01 00 00 00")
setup("Burst mode Off", "burst mode off", "04 00 00 00")

# ---- Start test: tap the card, then check every expected item in the 03-00 response
CHECKS = checks_of([
    ("Tag FFEE12", "Tag FFEE12"),
    ("Tag 50", "Tag 50"),
    ("Tag 84", "Tag 84"),
    ("Tag 9F06", "Tag 9F06"),
    ("Tag 9F35", "Tag 9F35"),
    ("Tag 9F39", "Tag 9F39"),
    ("Tag FFEE01", "Tag FFEE01"),
    ("Track 1 - Enc dukpt", "Track 1 - Enc dukpt"),
    ("Track 2 - Enc dukpt", "Track 2 - Enc dukpt"),
    ("Tag DFEE26", "Tag DFEE26"),
    ("Track 1 - mask", "Track 1 - mask"),
    ("Track 2 - mask", "Track 2 - mask"),
])
card_round("03-00 Get Transaction Result", "Click OK and then Tap VISA MSD", "03-00", "03-00 resp", CHECKS, wait=5)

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
