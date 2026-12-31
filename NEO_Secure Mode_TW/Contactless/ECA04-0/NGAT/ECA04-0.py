#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECA04-0 - Data encryption 00 / 02 / 03 (C7-36): 02-01 / 03-00 and 02-40 / 03-40 with VISA qVSDC, check tags, tracks and DFEE26 (converted from ECA04-0.pts)
# Commands are the TIDs in ECA04-0.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected response start per command and data encryption mode (Docklight receive sequences "0x-xx resp ...")
RESP_0201 = {"02-01": HDR + " 02 23 ?? ?? 2D", "03-00": HDR + " 03 23 ?? ?? 2D"}
DE_BYTE = {0: "13", 2: "53", 3: "D3"}     # DFEE26 / attribute byte per data encryption mode

# Expected data in the transaction response (Docklight receive sequences); tracks differ for 02-01 and 02-40
COMMON_CHECKS = [
    ("Clearing Record", "E1 ??"),
    ("Tag 50", "50 0C 56 49 53 41 20 54 45 53 54 20 30 31"),
    ("Tag 57", "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F"),
    ("Tag 5A", "5A 08 47 61 73 90 01 01 00 10"),
    ("Tag 82", "82 02 ?? ??"),
    ("Tag 84", "84 07 A0 00 00 00 03 10 10"),
    ("Tag 9A", "9A 03 ?? ?? ??"),
    ("Tag 9C", "9C 01 00"),
    ("Tag 5F24", "5F 24 03 ?? ?? ??"),
    ("Tag 5F2A", "5F 2A 02 08 40"),
    ("Tag 5F2D", "5F 2D 04 65 73 65 6E"),
    ("Tag 5F34", "5F 34 01 01"),
    ("Tag 9F02", "9F 02 06 ?? ?? ?? ?? ?? ??"),
    ("Tag 9F03", "9F 03 06 00 00 00 00 00 00"),
    ("Tag 9F06", "9F 06 07 A0 00 00 00 03 10 10"),
    ("Tag 9F09", "9F 09 02 00 02"),
    ("Tag 9F10", "9F 10 07 06 01 11 03 90 00 00"),
    ("Tag 9F1A", "9F 1A 02 08 40"),
    ("Tag 9F21", "9F 21 03 ?? ?? ??"),
    ("Tag 9F26", "9F 26 08 AA BB CC DD EE FF 11 22"),
    ("Tag 9F27", "9F 27 01 40"),
    ("Tag 9F35", "9F 35 01 ??"),
    ("Tag 9F36", "9F 36 02 00 03"),
    ("Tag 9F37", "9F 37 04 ?? ?? ?? ??"),
    ("Tag 9F39", "9F 39 01 91"),
    ("Tag 9F5D", "9F 5D 06 00 00 00 01 00 00"),
    ("Tag 9F66", "9F 66 04 80 00 40 00"),
    ("Tag 9F6C", "9F 6C 02 20 00"),
    ("Tag FFEE01", "FF EE 01 08 DF 30 01 00 DF 5B 01 08"),
]
TRACKS = {
    "0201": [("Track 1", "2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25"),
             ("Track 2", "25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1")],
    "0240": [("Track 1", "FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25"),
             ("Track 2", "FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1")],
}


# Commands and timeouts (same as in ECA04-0.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "C7-36 00": ("IDG", "C7 36 00", 2000),
    "C7-36 02": ("IDG", "C7 36 02", 2000),
    "C7-36 03": ("IDG", "C7 36 03", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "Auto Poll": ("IDG", "01 01 00", 2000),
    "02-01": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "03-00": ("IDG", "03 00", 10000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "03-40": ("IDG", "03 40", 10000),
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
    if not step("Erase All Keys", "83 00 00 00 22 03", "Erase All Keys"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("1-use AES to encrypt (C7-32)", "C7 00 00 00 86 6E", "Set DUKPT Key Encryption Type"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 01 BC 5E", "Get DUKPT Key Encryption Type"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT key: 2 plaintext KPK components, KPK, then the DUKPT key (key index 5)
    section("Loading DUKPT key...")
    for tid, expect in [
            ("Load Plaintext KPK Component (the 1st)", "80 00 00 00 B9 DF"),
            ("Load Plaintext KPK Component (the last)", "80 00 00 00 B9 DF"),
            ("Load KPK", "80 00 00 00 B9 DF"),
            ("Load DUKPT key (key index 5)", "81 00 00 00 CF 6B")]:
        if not step(tid, expect, tid):
            setup_fail(tid)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def setup_step(title, tid, expect, wait=0.0):
    # One setup command; FAIL stops the test (like Docklight)
    section(title)
    ok = step(tid, expect, title)
    if not ok:
        setup_fail(title)
    time.sleep(wait)
    return ok


def transaction(de, cmd, poll_on_demand):
    # One card transaction. Returns (failed check names, RX format OK)
    if poll_on_demand:
        DL.ShowMessageBox("Card", "Click OK and then Tap VISA qVSDC", 0)
    else:
        DL.ShowMessageBox("Card", "Tap VISA qVSDC then Click OK", 0)
    DL.SetWindowText("Black", "--- " + cmd)
    exchange(cmd)
    data = " ".join(responses())
    if cmd in RESP_0201:
        resp = RESP_0201[cmd]
        tracks = TRACKS["0201"]
    else:
        # Docklight receive sequence "0x-40 resp de<n>"
        resp = HDR + " " + cmd[:2] + " 23 ?? ?? " + DE_BYTE[de] + " FF EE 13 2D"
        tracks = TRACKS["0240"]
    if not has(resp, data):
        DL.SetWindowText("Red", "RX format...FAIL!")
        return ["RX format"], False
    checks = COMMON_CHECKS + tracks + [("Tag DFEE26", "DF EE 26 01 " + DE_BYTE[de])]
    missing = [name for name, pat in checks if not has(pat, data)]
    for name in missing:
        DL.SetWindowText("Red", name + "...FAIL!")
    return missing, True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ECA04-0")
# Replaces the Docklight input box "1) 02-01 ONLY  2) 02-40 ONLY  3) 02-01/ 02-40 BOTH" (OK = Yes, Cancel = No)
sup0201 = (DL.ShowMessageBox("", "Does the reader support 02-01?", 0) == 1)
sup0240 = (DL.ShowMessageBox("", "Does the reader support 02-40?", 0) == 1)
DL.SetWindowText("Black", "02-01 supported = " + ("Yes" if sup0201 else "No") + ", 02-40 supported = " + ("Yes" if sup0240 else "No"))
result = True

# Transactions per data encryption mode: (command, poll on demand?)
TX = []
if sup0201:
    TX += [("02-01", True), ("03-00", False)]
if sup0240:
    TX += [("02-40", True), ("03-40", False)]
TOTAL = 3 * len(TX)
n = 0

for de in [0, 2, 3]:
    if not result:
        break
    # ---- Pre-condition for this data encryption mode (Docklight order)
    if de == 0:
        result = setup_step("04-F0", "04-F0", "04 00 00 00 AE 16", 7)
        if result:
            result = precondition()
        if result:
            result = loadkey_D()
        if result:
            result = setup_step("Data Encryption: Enable 00", "C7-36 00", "C7 00 00 00 86 6E")
        if result:
            result = setup_step("Burst mode Off", "burst mode off", "04 00 00 00 AE 16")
    else:
        result = setup_step("04-F0", "04-F0", "04 00 00 00 AE 16", 8)
        if result:
            result = setup_step("Data Encryption: Enable %d" % de, "C7-36 0%d" % de, "C7 00 00 00 86 6E")
        if result:
            result = setup_step("Burst mode Off", "burst mode off", "04 00 00 00 AE 16")
        if result:
            result = precondition()
        if result:
            result = loadkey_D()
        if result:
            # Keys are erased again before the transactions (as in Docklight)
            result = setup_step("Erase All Keys...", "Erase All Keys", "83 00 00 00 22 03")
    if not result:
        break

    # ---- Start test: 02-01 / 03-00 and/or 02-40 / 03-40
    for cmd, pod in TX:
        if not result:
            break
        n += 1
        title = "Data Encryption %02d, %s (%s)" % (de, cmd, "Poll on Demand" if pod else "Auto Poll")
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (n, TOTAL, title))
        try:
            if pod:
                ok = step("Poll On Demand", "01 00 00 00 12 53", "Poll on Demand")
            else:
                ok = step("Auto Poll", "01 00 00 00 12 53", "Auto Poll")
            if not ok:
                fail_log.append("[" + title + "] " + ("Poll on Demand" if pod else "Auto Poll") + " FAIL, remaining tests skipped")
                DL.fails = DL.fails + 1
                result = False
                break
            missing, fmt_ok = transaction(de, cmd, pod)
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL" + ("" if fmt_ok else ", remaining tests skipped"))
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("Green", "RX format / tags / Track 1, 2 / DFEE26 " + DE_BYTE[de] + ": PASS")
            if not fmt_ok:
                result = False
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + title + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            result = False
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
