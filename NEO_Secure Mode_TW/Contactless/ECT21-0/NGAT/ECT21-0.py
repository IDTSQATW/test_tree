#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT21-0 - Secure mode, VISA qVSDC 02-01/02-40, TransArmor TDES key type, data encryption 00/02/03 (no key for 02/03) (converted from ECT21-0.pts)
# Commands are the TIDs in ECT21-0.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected data (Docklight receive sequences from ECT21-0.ptp, "??" = any byte)
P = {
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 2D",
    "02-40 resp de0": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 35 FF EE 13 2D",
    "02-40 resp de2": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 75 FF EE 13 2D",
    "02-40 resp de3": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? F5 FF EE 13 2D",
    "Tag DFEE26 de0": "DF EE 26 02 35 06",
    "Tag DFEE26 de2": "DF EE 26 02 75 06",
    "Tag DFEE26 de3": "DF EE 26 02 F5 06",
    "CR": "E1 ??",
    "Tag DFED29": "DF ED 29",
    "Track 1 - 0201": "2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25",
    "Track 2 - 0201": "25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1",
    "Track 1 - 0240": "FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E ?? 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25",
    "Track 2 - 0240": "FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D ?? 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 57": "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Tag 82": "82 02 ?? ??",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9C": "9C 01 00",
    "Tag 5F24": "5F 24 03 ?? ?? ??",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 04 65 73 65 6E",
    "Tag 5F34": "5F 34 01 01",
    "Tag 9F02": "9F 02 06 00 00 00 00 10 00",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F10": "9F 10 07 06 01 11 03 90 00 00",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F21": "9F 21 03 10 15 ??",
    "Tag 9F26": "9F 26 08 AA BB CC DD EE FF 11 22",
    "Tag 9F27": "9F 27 01 40",
    "Tag 9F35": "9F 35 01 ??",
    "Tag 9F36": "9F 36 02 00 03",
    "Tag 9F37": "9F 37 04 ?? ?? ?? ??",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F5D": "9F 5D 06 00 00 00 01 00 00",
    "Tag 9F66": "9F 66 04 80 00 40 00",
    "Tag 9F6C": "9F 6C 02 20 00",
    "Tag FFEE01": "FF EE 01 08 DF 30 01 00 DF 5B 01 08",
}


# Commands and timeouts (same as in ECT21-0.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "2-use TransArmor TDES to encrypt (C7-32)": ("IDG", "C7 32 02", 2000),
    "C7-36 00": ("IDG", "C7 36 00", 2000),
    "C7-36 02": ("IDG", "C7 36 02", 2000),
    "C7-36 03": ("IDG", "C7 36 03", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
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
            ("Set DUKPT Key Encryption Type", "2-use TransArmor TDES to encrypt (C7-32)", "C7 00 00 00"),
            ("Get DUKPT Key Encryption Type", "Get account DUKPT encryption type (C7-33)", "C7 00 00 01 02")]:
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
DL.SetWindowText("Blue", "TEST CASE: ECT21-0")
# Docklight asked "The reader support: 1) 02-01 ONLY 2) 02-40 ONLY 3) 02-01/ 02-40 BOTH"
do0201 = (DL.ShowMessageBox("", "Does the reader support 02-01?", 0) == 1)
do0240 = (DL.ShowMessageBox("", "Does the reader support 02-40?", 0) == 1)
DL.SetWindowText("Black", "02-01: " + ("yes" if do0201 else "no") + ", 02-40: " + ("yes" if do0240 else "no"))
N_ROUNDS = 3 * ((1 if do0201 else 0) + (1 if do0240 else 0))

TAGS = [("Clearing Record", "CR")] + [(t, t) for t in [
    "Tag 50",
    "Tag 57",
    "Tag 5A",
    "Tag 82",
    "Tag 84",
    "Tag 9A",
    "Tag 9C",
    "Tag 5F24",
    "Tag 5F2A",
    "Tag 5F2D",
    "Tag 5F34",
    "Tag 9F02",
    "Tag 9F03",
    "Tag 9F06",
    "Tag 9F09",
    "Tag 9F10",
    "Tag 9F1A",
    "Tag 9F21",
    "Tag 9F26",
    "Tag 9F27",
    "Tag 9F35",
    "Tag 9F36",
    "Tag 9F37",
    "Tag 9F39",
    "Tag 9F5D",
    "Tag 9F66",
    "Tag 9F6C",
    "Tag FFEE01",
]]


def at0201(de):
    checks = checks_of(TAGS + [("Track 1", "Track 1 - 0201"), ("Track 2", "Track 2 - 0201")])
    checks.append(("Tag DFEE26", P["Tag DFEE26 de%d" % de]))
    card_round("02-01, Data Encryption %02d" % de, "Click OK and then Tap VISA qVSDC", "02-01",
               "02-01 resp", checks)


def at0240(de):
    checks = checks_of(TAGS + [("Track 1", "Track 1 - 0240"), ("Track 2", "Track 2 - 0240")])
    checks.append(("Tag DFEE26", P["Tag DFEE26 de%d" % de]))
    # Tag DFED29 must NOT be in the 02-40 response
    card_round("02-40, Data Encryption %02d" % de, "Click OK and then Tap VISA qVSDC", "02-40",
               "02-40 resp de%d" % de, checks, absent=[("Tag DFED29", P["Tag DFED29"])])


def rounds(de):
    if do0201:
        at0201(de)
    if do0240:
        at0240(de)


# ---- Data encryption 00
setup("04-F0", "04-F0", "04 00 00 00", 7)
precondition()
loadkey_D()
setup("Data Encryption: Enable 00", "C7-36 00", "C7 00 00 00")
setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
setup("Burst mode Off", "burst mode off", "04 00 00 00")
rounds(0)

# ---- Data encryption 02 / 03 (key loaded then erased again)
for k in (2, 3):
    setup("04-F0", "04-F0", "04 00 00 00", 8)
    setup("Data Encryption: Enable %d" % k, "C7-36 0%d" % k, "C7 00 00 00")
    setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
    setup("Burst mode Off", "burst mode off", "04 00 00 00")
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
