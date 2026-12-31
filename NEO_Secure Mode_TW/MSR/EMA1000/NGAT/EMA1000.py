#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMA1000 - JIRA BTM-122: [VP3300 Bluetooth][v1.01.079][MSR] Encryption ON, cmd 02-40 RX,
#           MSR transaction result had incorrect encryption track data (converted from EMA1000.pts)
# Commands are the TIDs in EMA1000.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# Commands and timeouts (same as in EMA1000.txt), used if SendCommand fails
TID_COMMANDS = {
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2  (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 5000),
    "Enable Data Encryption  (C7-36)": ("IDG", "C7 36 03", 5000),
    "04-00-----Burst OFF": ("IDG", "04 00 FF F7 01 00", 5000),
    "01-01-----Poll on Demand": ("IDG", "01 01 01", 5000),
    "DF7D = 00": ("IDG", "04 00 DF 7D 01 00", 5000),
    "Activate Transaction": ("IDG", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 11000),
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
    time.sleep(0.3)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA1000")
result = True

# ---- Erase all keys, load KPK and the DUKPT key
SETUP = [
    ("Erase All Key (83-00)", "Erase All Key (83-00)", "83 00 00 00"),
    ("Load KPK", "Load Plaintext Key - command 1 (80-00)", "80 00 00 00"),
    (None, "Load Plaintext Key - command 2  (80-00)", "80 00 00 00"),
    (None, "Load Encrypted KPK (80-01)", "80 00 00 00"),
    ("Load DUKPT key", "Enter DUKPT Key (81-00)", "81 00 00 00"),
    # Data encryption: AES, enabled
    ("1-use AES to encrypt (C7-32)", "1-use AES to encrypt (C7-32)", "C7 00 00 00"),
    ("Enable Data Encryption  (C7-36)", "Enable Data Encryption  (C7-36)", "C7 00 00 00"),
    # Burst off, poll on demand, DF7D = 00
    ("Burst: OFF", "04-00-----Burst OFF", "04 00 00 00"),
    ("Poll on Demand", "01-01-----Poll on Demand", "01 00 00 00"),
    ("DF7D = 00", "DF7D = 00", "04 00 00 00"),
]
for title, tid, expect in SETUP:
    if not result:
        break
    if title:
        section(title)
    result = step(tid, expect)
    if not result:
        setup_fail(tid)

# ---- Start test: swipe the Discover card with 02-40, data encryption ON
if result:
    # Expected encrypted card data (Docklight receive sequence "Discover card resp")
    CHECKS = [
        ("Discover card resp",
         "DF EE 23 82 01 2F 02 29 01 80 1F 41 25 00 B3 9B 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A "
         "4A 61 A8 ED 3F 5D 69 92 B3 0C 62 3E 3F 4F A7 79 93 C4 79 E8 27 61 39 90 E7 A6 87 D0 73 43 BA 90 C6 9D 1B 7C 8D 95 71 DC 56 71 64 40 25 D0 DB 63 98 04 B9 65 58 4D 48 74 81 3F DB 0B C0 0C EA 97 DF 9D 11 52 53 77 52 ED 2C 3A 4C 99 CE 9C 45 A5 A5 5D EF CE 74 5C A2 9B E5 8D 67 7B C4 07 5C FD 7C 5A DA E7 A3 3A 4D 7C 5C 40 C2 54 39 69 34 6A 65 09 AF 5C E8 E8 67 42 3B 64 A5 C3 41 BF 62 EC 96 FA 0D 5F 1A A5 DB F5 48 FF E2 E5 56 78 AA 0B A6 F7 2A 4F AD 47 38 39 15 06 52 B2 97 6E 45 5A E4 C6 7E 53 CE 95 6F AC "
         "?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03"),
    ]
    CARD_CMDS = ["Activate Transaction"]
    for i, cmd in enumerate(CARD_CMDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(CARD_CMDS), cmd))
        try:
            DL.ShowMessageBox("Card", "Click OK --> Swipe Discover card (PAN=xxxx....0026)", 0)
            exchange(cmd)
            data = " ".join(responses())
            missing = [name for name, pat in CHECKS if not has(pat, data)]
            for name in missing:
                DL.SetWindowText("Red", name + ": FAIL")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "Discover card resp: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + "] Script error: " + str(e))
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
