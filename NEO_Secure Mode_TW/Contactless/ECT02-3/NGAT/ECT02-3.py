#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT02-3 - NEO Secure Mode, contactless: TDES DUKPT key, data encryption (C7-36 = 03), ViVOtech test card tap with 02-40, check the masked and encrypted track data (converted from ECT02-3.pts)
# Commands are the TIDs in ECT02-3.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in ECT02-3.txt), used if SendCommand fails
TID_COMMANDS = {
    "Erase All Keys": ("IDG", "83 00", 2000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42", 2000),
    "Data Encryption Enable (C7-36)": ("IDG", "C7 36 03", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
}

def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


frames = []          # replies of the last command, without display messages
watch = Stopwatch.StartNew()


def add_frame(reply):
    # 61-01 (display message) and 02-63 (contact reader) come before the answer: skip them
    if reply[30:35] not in ("61 01", "02 63"):
        frames.append(reply)


def exchange(tid):
    # Send a TID and keep its reply. True = answered within its TIMEOUT
    del frames[:]
    drain()
    protocol, body, timeout_ms = TID_COMMANDS.get(tid, ("", "", 0))
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
        if ok:
            sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - DL.nSpentTime)
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if not ok:
        return False
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_frame(" ".join(reply.upper().split()))
    while not frames and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms:
        reply = read_frame(100)
        if reply:
            add_frame(reply)
        else:
            time.sleep(0.01)
    return len(frames) > 0


def responses():
    # All replies of the last command, as "XX XX ..." strings
    return list(frames)


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    exchange(tid)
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
    if not step("Erase All Keys", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("0-use TDES to encrypt (C7-32)", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00"),
            ("Load KPK", "80 00 00 00"),
            ("Load DUKPT key (key index 5)", "81 00 00 00")]:
        if not step(tid, expect):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECT02-3")
result = True

# ---- Pre-condition: erase keys, set DUKPT key type, load the DUKPT key
result = precondition()
if result:
    result = loadkey_D()

for title, tid, expect in [
        ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00"),
        ("Poll on Demand", "Poll On Demand", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: Tap ViVOtech test card
if result:
    CMD = "02-40"
    # Expected data in the response (Docklight receive sequences)
    MAIN = ("02-01 resp", HDR + " 02 00 ?? ?? C1 FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01 FF EE 13 A1")
    CHECKS = [
        ("Tag FFEE12",           "FF EE 12 0A FF FF 98 76 54 32 10 E0 00 01"),
        ("Tag 9F35",             "9F 35 01 ??"),
        ("Tag 9F39",             "9F 39 01 91"),
        ("Track 1 - Enc dukpt",  "FF EE 13 C1 40 52 6D 3A 9E 24 7A F1 F0 AF 9F E5 BB 4E CF C0 2A ED 56 DE 08 D2 93 57 89 99 44 7F 23 85 0E AB 70 6B 60 14 E9 1B 28 BA 41 4D D5 55 BD 67 4C 2D 9C A0 3B BA CD 45 C6 DD 45 70 40 7B 9F EC 61 51 D2 FF EE 14 A1"),
        ("Track 2 - Enc dukpt",  "FF EE 14 C1 30 C4 FB EB CE C9 85 42 26 33 94 51 B4 E3 C9 F2 3F C0 97 90 BA 22 A7 74 40 63 A2 80 D2 87 7B D0 35 80 FC 59 DF 7C ED 7A 06 AA E5 E5 53 9A CE 3C 9F 9F 35"),
        ("Tag FFEE01",           "FF EE 01 04 DF 30 01 00"),
        ("Tag DFEE26",           "DF EE 26 01 C1"),
        ("Track 1 - mask",       "FF EE 13 A1 39 2A 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1"),
        ("Track 2 - mask",       "FF EE 14 A1 25 36 32 37 39 2A 2A 2A 2A 2A 2A 2A 2A 32 33 34 33 3D 31 30 31 32 38 31 33 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1"),
    ]
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] 02-40 Activate Transaction ====================")
    try:
        DL.ShowMessageBox("Card", "Click OK and then Tap ViVOtech test card", 0)
        exchange(CMD)
        data = " ".join(responses())
        if not has(MAIN[1], data):
            DL.SetWindowText("Red", "[" + MAIN[0] + "] not received")
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + CMD + "] " + MAIN[0] + " not received")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "[" + MAIN[0] + "] received")
            missing = [name for name, pat in CHECKS if not has(pat, data)]
            for name in missing:
                DL.SetWindowText("Red", name + "...FAIL!")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + CMD + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", " / ".join([name for name, pat in CHECKS]) + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + CMD + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if DL.bIsStopRun and DL.fails == 0:
    DL.fails = 1
    DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
