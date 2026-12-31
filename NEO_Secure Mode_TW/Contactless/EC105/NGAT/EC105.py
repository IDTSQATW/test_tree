#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EC105 - SMFG discretionary data whitelist (91-19), then 02-40 (CL only) must return DFED51 (converted from EC105.pts)
# Commands are in COMMANDS and in EC105.txt (NGAT adds the ViVOtech2 header, length and CRC).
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

# Expected DFED51 (Docklight receive sequence "DFED51")
DFED51 = "DF ED 51 10 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31"


# TID: (command, timeout in ms), the same as in EC105.txt.
# Sent with SendIOCommand: SendCommand can crash (NullReference) after GetResponse was used.
COMMANDS = {
    "12-00": (
        "12 00 00", 2000),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)": (
        "91 19 00 0C 25 03 13 05 53 12 28 03 13 05 53 12 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 "
        "36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 "
        "31 31 01 00 75 95 FA 5A 90 9B 1C A2 89 C5 64 C3 04 01 0D 4A 44 22 F0 67 D3 F1 B2 EF 10 D6 46 5F "
        "16 22 88 C6 67 87 A8 3A 45 FC 38 80 7C 6E 61 A7 26 9D DB 6C 48 5E 9F 5F 61 93 8A BA 34 1D 03 09 "
        "A0 E1 49 6B 0E 91 22 F8 97 36 B8 E3 D7 63 7D C1 4D 4B AF 57 6B CF 6F DE 74 97 CB 08 7A C3 2F EB "
        "AB 93 40 20 EA B8 4D 2E 6B 6C 17 F5 39 CC 5F 9C EF 01 59 12 F8 4E C7 81 8A BF 00 FD 65 FE E3 01 "
        "F7 D0 04 35 E4 AD B9 5A 94 B0 D9 91 8B A0 C1 D6 A4 B8 48 B1 B3 4A 61 87 16 58 FD A9 67 FE C1 E8 "
        "69 BE BC C4 AB BE 5B 3C 5D 71 0C 27 ED F1 BC 60 75 54 A9 67 DC F7 BF AF CC E7 E9 21 59 80 1E 76 "
        "AF 14 D5 15 BD D2 6E 79 C0 96 66 CB 0D FA CF F8 FC 1A 1B 8A 83 6E 8C 28 78 1F EC 94 C3 C1 B9 5E "
        "80 BF A4 BD 6D D7 8A 6D 99 F6 43 75 27 22 82 17 3C 42 61 6C 15 B8 07 0F 99 A9 6C 0E BD E3 AF E9 "
        "9A 8E DA 40", 5000),
    "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)": (
        "91 19 00 0C 25 03 13 05 53 12 28 03 13 05 53 12 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 "
        "36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 "
        "31 31 01 00 9C F7 E3 AE D3 E7 26 E3 74 CB F5 D2 C5 8F AB 9F 66 73 AC 8C E6 56 CA 08 A4 CB D7 91 "
        "FF DD 4C 7A EB 64 9A C7 B2 EE ED 9D C5 98 FD 44 EB 7C 3E 6F 49 DE E0 55 24 90 F1 E3 08 F0 36 DA "
        "BB 47 EE 71 2C 48 FB DC CB C5 BE 5E 10 93 0D 1E 7E F8 37 3C 1F 1F DC 32 83 61 0F 61 42 28 50 7A "
        "F4 7E D5 D5 77 88 CB C4 F5 E4 BE 97 E6 8F EF D5 27 9E F0 B9 DA B1 79 0A 84 58 4E 91 46 3E A5 AF "
        "F9 F1 76 6E 54 03 3E 7F 07 F5 86 37 83 11 24 6B FE 66 8F DB 0C 6E 95 5E B5 3F B2 5D 4E F6 30 F4 "
        "62 B5 C0 CE D6 04 8E 23 02 1E E7 C6 D0 11 A3 DB 26 FC 5F BD C8 B8 D6 C2 16 C3 E1 56 99 1E 01 19 "
        "1B 76 CC 11 8A 2C B8 1B 0B EF 55 28 39 6B 6D F7 86 2C 47 03 52 38 4B CB 22 95 CE 85 CF 06 51 E3 "
        "36 97 08 18 DC 9D 72 F8 1E 17 A0 8D C1 24 60 45 37 5E 03 24 B7 1C 3D 9F F9 D2 6A 9B C6 AD 0A 03 "
        "5B AD AC B9", 5000),
    "77-05": (
        "77 05", 2000),
    "02-40 (enable CL only)": (
        "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02", 3000),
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


def poll(ms):
    # Read one frame that arrives without a new command, "" = nothing
    try:
        r = DL.GetResponse(ms)
    except Exception:
        r = ""
    r = " ".join(re.findall("..", "".join(str(r or "").upper().split())))
    if r:
        DL.SetWindowText("Black", "RX: " + r)
    return r


def drain():
    # Late frames must not be taken as the reply of the next command
    for i in range(20):
        if not poll(50):
            break


def wait_result(start, limit, cls):
    # Replies of a command up to its result (command byte cls), at most limit seconds after start.
    # A reader without LCD sends 61-01 display messages to the host first;
    # these and the first response 63 are not the result.
    out = responses()
    while not [r for r in out if has(HDR + " " + cls, r) and not has(HDR + " " + cls + " 63", r)]:
        if time.time() - start >= limit:
            break
        r = poll(100)
        if r:
            out.append(r)
        else:
            time.sleep(0.01)
    return " ".join(out)


def send(tid):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Black", tid)
    body, timeout = COMMANDS[tid]
    DL.SendIOCommand("IDG", body, timeout, 1)


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    drain()
    start = time.time()
    send(tid)
    ok = has(HDR + " " + expect, wait_result(start, 5, expect[:2]))     # 5 s as in Docklight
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EC105")
# OK = Yes (NEO4), Cancel = No (NEO3)
isNEO4 = (DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1)
DL.SetWindowText("Black", "Project = " + ("NEO4" if isNEO4 else "NEO3"))
result = True

# ---- Pre-condition
section("Start PCI Secure CMD")
drain()
start = time.time()
send("12-00")    # Docklight does not check this response
wait_result(start, 2, "12")
time.sleep(0.5)
wl = "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (" + ("NEO4" if isNEO4 else "NEO3") + ")"
result = step(wl, "91 00 00 00", "91-19 SMFG Load Discretionary Data Whitelist")
if result:
    drain()
    send("77-05")    # Docklight does not check this response
else:
    setup_fail("91-19 SMFG Load Discretionary Data Whitelist")
time.sleep(10)

# ---- Start test: tap VISA qVSDC card with 02-40 (enable CL only)
ROUNDS = ["02-40 (enable CL only)"]
for i, cmd in enumerate(ROUNDS):
    if not result:
        break
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i + 1, len(ROUNDS), cmd))
    try:
        DL.ShowMessageBox("Card", "Click OK --> Tap VISA qVSDC card", 0)
        DL.SetWindowText("Blue", ">>>>>  TAP THE VISA qVSDC CARD NOW  <<<<<")
        drain()
        start = time.time()
        send(cmd)
        data = wait_result(start, 10, "02")     # 10 s as in Docklight
        missing = []
        if not has(HDR + " 02 23", data):
            missing.append("02-40 resp (02 23)")
        elif not has(DFED51, data):
            missing.append("Tag DFED51")
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
            result = False
        else:
            DL.SetWindowText("Green", "02-40 resp / DFED51: PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + cmd + "] Script error: " + str(e))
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
DL.SetWindowText("Black", "")
DL.SetWindowText("Blue", "Pls master reset the reader once after finishing this test.")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
