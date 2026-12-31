#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT04-0 - Secure mode, VISA qVSDC 02-01/02-40 with data encryption C7-36 = 00/02/03 (no key loaded for 02/03) (converted from ECT04-0.pts)
# Commands are the TIDs in ECT04-0.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
result = True   # False after a failed setup step / missing response: the rest is skipped (as in Docklight)
round_no = 0

# Expected data (Docklight receive sequences from ECT04-0.ptp, "??" = any byte)
P = {
    "Tag 57": "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Track 1 - 0201": "2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25",
    "Track 2 - 0201": "25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1",
    "Track 1 - 0240": "FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25",
    "Track 2 - 0240": "FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 2D",
    "02-01 resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 00 00",
    "02-40 resp de0": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 2D",
    "02-40 resp de0 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 21",
    "02-40 resp de2": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 51 FF EE 13 2D",
    "02-40 resp de2 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 61",
    "02-40 resp de3": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D1 FF EE 13 2D",
    "02-40 resp de3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? E1",
    "Tag DFEE26 de0": "DF EE 26 01 11",
    "Tag DFEE26 de0 (NEO2)": "DF EE 26 02 21 00",
    "Tag DFEE26 de2": "DF EE 26 01 51",
    "Tag DFEE26 de2 (NEO2)": "DF EE 26 02 61 00",
    "Tag DFEE26 de3": "DF EE 26 01 D1",
    "Tag DFEE26 de3 (NEO2)": "DF EE 26 02 E1 00",
}


# Commands and timeouts (same as in ECT04-0.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 43 46 35 35 34 43 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 32 41 38 34 46 44 44 36 33 39 31 35 44 43 41 45 42 46 38 37 37 35 34 33 32 32 44 32 36 37 42 41 33 34 34 31 38 33 41 42 39 41 32 35 36 37 39 30 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 35 43 44 42 38 31 32 46 30 45 45 41 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 32 36 39 41 34 33 36 39 42 36 43 37 45 33 42 35 36 37 32 39 38 33 41 36 36 32 46 36 31 30 33 32 35 37 32 39 32 33 36 33 37 38 33 30 33 33 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 42 39 34 38 46 37 42 33 34 43 41 44 37 32 36 42 41 37 37 43 39 43 34 41 38 30 37 37 39 42 42 38 36 42 42 43 33 37 34 30 31 31 42 42 45 33 39 45 30 36 46 34 46 36 41 37 44 44 36 46 37 32 30 45 37 31 33 44 45 39 34 41", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 46 46 46 46 39 38 37 36 35 34 33 32 31 30 45 30 30 30 30 30 37 43 45 37 34 45 39 30 30 35 33 43 41 38 45 45 42 43 33 37 42 35 37 30 36 38 31 45 35 42 32 37 36 31 34 38 43 33 45 37 34 34 41 42 43 44 36 44 34 43 35 33 36 43 37 46 34 46 36 37 44 37 46 32 32 44 33 39 34 45 44 42", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 2000),
    "C7-36 00": ("IDG", "C7 36 00", 2000),
    "C7-36 02": ("IDG", "C7 36 02", 2000),
    "C7-36 03": ("IDG", "C7 36 03", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "02-01": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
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
        exchange(tid)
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
DL.SetWindowText("Blue", "TEST CASE: ECT04-0")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
# Docklight asked "The reader support: 1) 02-01 ONLY 2) 02-40 ONLY 3) 02-01/ 02-40 BOTH"
do0201 = (DL.ShowMessageBox("", "Does the reader support 02-01?", 0) == 1)
do0240 = (DL.ShowMessageBox("", "Does the reader support 02-40?", 0) == 1)
DL.SetWindowText("Black", "02-01: " + ("yes" if do0201 else "no") + ", 02-40: " + ("yes" if do0240 else "no"))
N_ROUNDS = 3 * ((1 if do0201 else 0) + (1 if do0240 else 0))
sfx = " (NEO2)" if isNEO2 else ""
BURST_TID = "burst mode off (NEO2)" if isNEO2 else "burst mode off"


def at0201(de):
    checks = checks_of([("Tag 57", "Tag 57"), ("Tag 5A", "Tag 5A")])
    if not isNEO2:   # Docklight ignores the track checks on NEO2
        checks += checks_of([("Track 1", "Track 1 - 0201"), ("Track 2", "Track 2 - 0201")])
    checks.append(("Tag DFEE26", P["Tag DFEE26 de%d%s" % (de, sfx)]))
    card_round("02-01, Data Encryption %02d" % de, "Click OK and then Tap VISA qVSDC", "02-01",
               "02-01 resp" + sfx, checks)


def at0240(de):
    checks = checks_of([("Tag 57", "Tag 57"), ("Tag 5A", "Tag 5A")])
    if not isNEO2:   # Docklight ignores the track checks on NEO2
        checks += checks_of([("Track 1", "Track 1 - 0240"), ("Track 2", "Track 2 - 0240")])
    checks.append(("Tag DFEE26", P["Tag DFEE26 de%d%s" % (de, sfx)]))
    card_round("02-40, Data Encryption %02d" % de, "Click OK --> Tap VISA qVSDC", "02-40",
               "02-40 resp de%d%s" % (de, sfx), checks)


def rounds(de):
    if do0201:
        at0201(de)
    if do0240:
        at0240(de)


# ---- Data encryption 00
if not isNEO2:
    setup("04-F0", "04-F0", "04 00 00 00", 7)
    precondition()
    loadkey_D()
setup("Data Encryption: Enable 00", "C7-36 00", "C7 00 00 00")
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
setup("Burst mode Off *****" + ("NEO2" if isNEO2 else "not NEO2"), BURST_TID, "04 00 00 00")
rounds(0)

# ---- Data encryption 02 / 03 (key loaded then erased again on non-NEO2)
for k in (2, 3):
    if not isNEO2:
        setup("04-F0", "04-F0", "04 00 00 00", 8)
    setup("Data Encryption: Enable %d" % k, "C7-36 0%d" % k, "C7 00 00 00")
    setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
    setup("Burst mode Off *****" + ("NEO2" if isNEO2 else "not NEO2"), BURST_TID, "04 00 00 00")
    if not isNEO2:
        precondition()
        loadkey_D()
        setup("Erase All Keys...", "Erase All Keys", "83 00 00 00")
    rounds(k)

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
