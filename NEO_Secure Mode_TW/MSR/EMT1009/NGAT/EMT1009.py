#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EMT1009 - NEO3-13021: after loading the Discretionary Data Whitelist (91-19, with timestamp),
# the MSR swipe of a VISA MSD card must output Tag DFED51 (converted from EMT1009.pts)
# Commands are in COMMANDS and in EMT1009.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


# TID: (command, timeout in ms), the same as in EMT1009.txt.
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
        "91 19 00 0C 26 10 07 03 29 23 29 10 07 03 29 23 00 30 FF EE 0C 2C FF EE 0A 28 DF EF 21 10 34 37 "
        "36 31 37 33 39 30 30 31 30 31 30 30 31 30 DF EF 21 10 34 37 36 31 37 33 39 30 30 31 30 31 30 30 "
        "31 31 01 00 4B 9C C6 58 4F F0 69 E2 20 82 5C D7 28 C2 21 E6 64 56 AD 1F 57 47 29 57 25 0A 64 FD "
        "FE 3E 8A 62 3E 4F CB 02 53 D7 F1 1E FA 29 D3 DD 43 4C E4 F8 13 FA 3D C0 B6 F4 A1 AE FF 1E D6 DD "
        "A8 4F CF 75 7F E0 CC 6D 33 DB 8C 9C 3A C6 BB 61 B9 BD 0E 5D A7 65 20 87 23 7B 12 B3 3C AF 75 F1 "
        "B4 37 99 45 73 D7 CE AB BC 62 C2 D5 43 A1 A9 F0 74 7E 05 1A 91 D7 EE E0 08 2D DF 88 16 8D 6A 9D "
        "91 5D 9F AA C5 73 49 3B 39 62 16 46 04 F6 3E 49 6D 63 28 53 75 06 DF 20 5A A5 72 33 F6 E5 F1 D5 "
        "7C 3A 42 8B 94 3A 7E 44 3B 9F 0C E9 B5 12 BE 97 F3 BA F2 E5 0E 58 28 1F 37 C4 89 4A 21 61 B3 88 "
        "18 4C F3 B5 60 A2 15 E6 40 AE E7 3E D3 FF FF 1C DD F5 F0 C1 B5 E0 59 40 04 62 E5 0D F4 2C 07 4D "
        "BC B8 56 3F 1D 06 CA 2B 5E 02 4F F2 0C 55 62 27 20 8D 59 2D 00 F5 69 E2 1B 8B 00 4A F9 83 CC 0B "
        "49 B3 32 55", 5000),
    "77-05": (
        "77 05", 2000),
    "02-40 (enable MSR only)": (
        "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01", 3000),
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
DL.SetWindowText("Blue", "TEST CASE: EMT1009")
# Operator answer (OK = Yes, Cancel = No): selects the NEO4 or NEO3 91-19 whitelist frame
isNEO4 = (DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1)
DL.SetWindowText("Black", "Project = " + ("NEO4" if isNEO4 else "NEO3"))
result = True

# ---- Pre-condition: Start PCI Secure CMD, load the Discretionary Data Whitelist, 77-05
section("Start PCI Secure CMD")
drain()
start = time.time()
send("12-00")           # response not checked (as in Docklight)
wait_result(start, 2, "12")
time.sleep(0.5)
if isNEO4:
    wl = "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO4)"
else:
    wl = "91-19 SMFG Load Discretionary Data Whitelist with Timestamp (NEO3)"
result = step(wl, "91 00 00 00", "91 00")
if not result:
    setup_fail("91-19 SMFG Load Discretionary Data Whitelist with Timestamp")
else:
    drain()
    send("77-05")       # response not checked (as in Docklight)
    time.sleep(10)

# ---- Start test: swipe the VISA MSD card
if result:
    title = "02-40 (enable MSR only)"
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % title)
    try:
        DL.ShowMessageBox("Card", "Click OK --> Swipe VISA MSD card", 0)
        DL.SetWindowText("Blue", ">>>>>  SWIPE THE VISA MSD CARD NOW  <<<<<")
        drain()
        start = time.time()
        send(title)
        data = wait_result(start, 10, "02")     # 10 s as in Docklight
        CHECKS = [("02 00", HDR + " 02 00"),
                  ("Tag DFED51", "DF ED 51 10 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31")]
        missing = [name for name, pat in CHECKS if not has(pat, data)]
        for name in missing:
            DL.SetWindowText("Red", name + ": FAIL")
        if missing:
            result = False
            DL.SetWindowText("Red", "** FAIL **")
            fail_log.append("[" + title + "] " + ", ".join(missing) + " FAIL")
            DL.fails = DL.fails + 1
        else:
            DL.SetWindowText("Green", "02 00 / Tag DFED51: PASS")
    except Exception as e:
        result = False
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1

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
