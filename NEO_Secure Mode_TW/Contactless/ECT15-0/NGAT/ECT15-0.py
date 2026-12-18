#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ECT15-0 - Secure mode, VISA qVSDC 02-01/03-00/02-40/03-40, TTQ 20 00 40 00, data encryption 00/02/03 (no key for 02/03) (converted from ECT15-0.pts)
# Commands are the TIDs in ECT15-0.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected data (Docklight receive sequences from ECT15-0.ptp, "??" = any byte)
P = {
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 00 00 01 E1",
    "03-00 resp": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 00 00 01 E1",
    "02-40 resp de0": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 01 E1",
    "02-40 resp de2": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 41 E1",
    "02-40 resp de3": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? C1 E1",
    "03-40 resp de0": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 01 E1",
    "03-40 resp de2": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? 41 E1",
    "03-40 resp de3": "56 69 56 4F 74 65 63 68 32 00 03 23 ?? ?? C1 E1",
    "Tag DFEE26 de0": "DF EE 26 01 01",
    "Tag DFEE26 de2": "DF EE 26 01 41",
    "Tag DFEE26 de3": "DF EE 26 01 C1",
    "CR": "E1 ??",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 57": "57 13 47 61 73 90 01 01 00 10 ?? 01 21 20 00 12 33 99 00 03 1F",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Tag 82": "82 02 ?? ??",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03 ?? ?? ??",
    "Tag 9C": "9C 01 00",
    "Tag 5F24": "5F 24 03 ?? ?? ??",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 04 65 73 65 6E",
    "Tag 5F34": "5F 34 01 01",
    "Tag 9F02": "9F 02 06 ?? ?? ?? ?? ?? ??",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F10": "9F 10 07 06 01 11 03 90 00 00",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F21": "9F 21 03 ?? ?? ??",
    "Tag 9F26": "9F 26 08 AA BB CC DD EE FF 11 22",
    "Tag 9F27": "9F 27 01 40",
    "Tag 9F35": "9F 35 01 ??",
    "Tag 9F36": "9F 36 02 00 03",
    "Tag 9F37": "9F 37 04 ?? ?? ?? ??",
    "Tag 9F39": "9F 39 01 07",
    "Tag 9F5D": "9F 5D 06 00 00 00 01 00 00",
    "Tag 9F66": "9F 66 04 20 00 40 00",
    "Tag 9F6C": "9F 6C 02 20 00",
    "Tag FFEE01": "EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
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
DL.SetWindowText("Blue", "TEST CASE: ECT15-0")
# Docklight asked "The reader support: 1) 02-01 ONLY 2) 02-40 ONLY 3) 02-01/ 02-40 BOTH"
do0201 = (DL.ShowMessageBox("", "Does the reader support 02-01?", 0) == 1)
do0240 = (DL.ShowMessageBox("", "Does the reader support 02-40?", 0) == 1)
DL.SetWindowText("Black", "02-01: " + ("yes" if do0201 else "no") + ", 02-40: " + ("yes" if do0240 else "no"))
# Docklight asked this Yes/No box before every TTQ setting; asked once here (OK = Yes)
isVP3300 = (DL.ShowMessageBox("", "This is VP3300 & F/W ver. greater than v1.10?", 0) == 1)
TTQ_TID = "TTQ 20 00 40 00 (VP3300)" if isVP3300 else "TTQ 20 00 40 00"
N_ROUNDS = 3 * 2 * ((1 if do0201 else 0) + (1 if do0240 else 0))

TAGS = [("Clearing Record", "CR")] + [(t, t) for t in [
    "Tag 50",
    "Tag 57",
    "Tag 5A",
    "Tag 82",
    "Tag 84",
    "Tag 95",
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


def tag_checks(de):
    return checks_of(TAGS) + [("Tag DFEE26", P["Tag DFEE26 de%d" % de])]


def burstoff():
    setup("Burst mode Off", "burst mode off", "04 00 00 00")


def ttq():
    setup("Set TTQ (9F66) = 20 00 40 00", TTQ_TID, "04 00 00 00")


def rounds(de):
    if do0201:
        setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
        card_round("02-01, Data Encryption %02d" % de, "Click OK and then Tap VISA qVSDC", "02-01",
                   "02-01 resp", tag_checks(de))
        setup("Auto poll", "Auto poll", "01 00 00 00")
        card_round("03-00, Data Encryption %02d" % de, "Tap VISA qVSDC then click OK", "03-00",
                   "03-00 resp", tag_checks(de))
    if do0240:
        setup("Poll on Demand", "Poll On Demand", "01 00 00 00")
        card_round("02-40, Data Encryption %02d" % de, "Click OK and then Tap VISA qVSDC", "02-40",
                   "02-40 resp de%d" % de, tag_checks(de))
        setup("Auto poll", "Auto poll", "01 00 00 00")
        card_round("03-40, Data Encryption %02d" % de, "Tap VISA qVSDC and then Click OK", "03-40",
                   "03-40 resp de%d" % de, tag_checks(de))


# ---- Data encryption 00
setup("04-F0", "04-F0", "04 00 00 00", 7)
burstoff()
ttq()
precondition()
loadkey_D()
setup("Data Encryption: Enable 00", "C7-36 00", "C7 00 00 00")
rounds(0)

# ---- Data encryption 02 / 03 (key loaded then erased again)
for k in (2, 3):
    burstoff()
    ttq()
    setup("Data Encryption: Enable %d" % k, "C7-36 0%d" % k, "C7 00 00 00")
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

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
