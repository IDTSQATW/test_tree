#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECA13-2 - NEO Secure Mode, contactless: AES DUKPT key, data encryption (C7-36 = 02), VISA MSD auto poll, tap, then 03-00, check the masked and encrypted track data (converted from ECA13-2.pts)
# Commands are the TIDs in ECA13-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


# Commands and timeouts (same as in ECA13-2.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Data Encryption Enable (C7-36)": ("IDG", "C7 36 02", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "03-00": ("IDG", "03 40", 10000),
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
    # Erase all keys, set DUKPT key encryption type = AES and read it back
    section("Erase All Keys...")
    if not step("Erase All Keys", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01"):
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
DL.SetWindowText("Blue", "TEST CASE: ECA13-2")
result = True

# ---- 04-F0 (Docklight does not use this result: the pre-condition below runs anyway)
section("04-F0")
if not step("04-F0", "04 00 00 00"):
    DL.SetWindowText("Black", "04-F0 result not used (same as Docklight), test continues")
time.sleep(7)

# ---- Pre-condition: erase keys, set DUKPT key type, load the DUKPT key
result = precondition()
if result:
    result = loadkey_D()

for title, tid, expect in [
        ("Data Encryption: Enable", "Data Encryption Enable (C7-36)", "C7 00 00 00"),
        ("Auto Poll", "Auto Poll", "01 00 00 00"),
        ("Burst mode Off", "burst mode off", "04 00 00 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(title)

# ---- Start test: Tap VISA MSD
if result:
    CMD = "03-00"
    # Expected data in the response (Docklight receive sequences)
    MAIN = ("03-00 resp", HDR + " 03 23 ?? ?? 53 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 FF EE 13 A1")
    CHECKS = [
        ("Tag FFEE12",           "FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01"),
        ("Tag 50",               "50 0C 56 49 53 41 20 54 45 53 54 20 30 31"),
        ("Tag 84",               "84 07 A0 00 00 00 03 10 10"),
        ("Tag 9F06",             "9F 06 07 A0 00 00 00 03 10 10"),
        ("Tag 9F35",             "9F 35 01 ??"),
        ("Tag 9F39",             "9F 39 01 91"),
        ("Tag FFEE01",           "FF EE 01 08 DF 30 01 00 DF 5B 01 08"),
        ("Track 1 - Enc dukpt",  "FF EE 13 C1 50 47 CB A5 0E A0 98 80 00 82 F6 19 A9 20 8A CB D5 6C 55 CD CB F5 66 F6 6C E1 4F 7A A9 CE CA 6B 02 25 4C 95 63 4F 38 A5 99 5B A3 90 AD 18 16 B4 2F E4 E9 CB 55 6A 28 97 62 2E 4D ED 57 C2 43 42 E3 35 A4 34 7D BB E8 75 9F E9 FD 1C 3C ED F4 79 27 FF EE 14 A1"),
        ("Track 2 - Enc dukpt",  "FF EE 14 C1 30 50 CB 08 F1 98 81 46 E8 D0 07 F9 AA DF C1 D8 C3 4A CA 79 7E 73 69 01 8F 13 CF 71 93 E8 0A C2 EC 89 A9 D1 0E 1D 76 52 DA 3F 3E C6 11 F2 53 19 93"),
        ("Tag DFEE26",           "DF EE 26 01 53"),
        ("Track 1 - mask",       "FF EE 13 A1 4C 2A 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 5E 46 55 4C 4C 2F 46 55 4E 43 54 49 4F 4E 41 4C 5E 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1"),
        ("Track 2 - mask",       "FF EE 14 A1 25 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 3D 32 30 31 32 31 32 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1"),
    ]
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] 03-00 Get Transaction Result ====================")
    try:
        DL.ShowMessageBox("Card", "Click OK and then Tap VISA MSD", 0)
        time.sleep(5)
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
