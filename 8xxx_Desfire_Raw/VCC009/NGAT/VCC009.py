#!/usr/bin/env python
# -*- coding: utf-8 -*-
# VCC009 - ViVOcomm / DESFire raw data test (converted from VCC009.pts)
# Write 1008 bytes to a ViVOcomm card and read them back, 16 times
# Commands are the TIDs in VCC009.txt (NGAT adds the ViVOtech2 header, length and CRC;
# PROTOCOL:RAWIDG entries are sent byte-for-byte).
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
SEEN = []       # every response received so far (Docklight never resets its receive counter for a polled response)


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
    # True if the pattern is in the data ("??" = any byte, "##" = optional byte, as in Docklight)
    rx = ""
    opt = 0
    for tk in pattern.upper().split() + [""]:
        if tk == "##":
            opt += 1
            continue
        if opt:
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % opt
            opt = 0
        if tk == "":
            break
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def send(tid):
    # Send a TID and return its responses joined as one string
    DL.SendCommand(tid)
    rsp = responses()
    SEEN.extend(rsp)
    return " ".join(rsp)


def poll(pattern, tmo_ms):
    # Data that arrives without a new command: poll DL.GetResponse() until the pattern is seen
    # or the Docklight WaitForSequence timeout expires
    data = " ".join(SEEN)
    t_end = time.time() + tmo_ms / 1000.0
    ok = has(pattern, data)
    while not ok and time.time() <= t_end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            r = " ".join(str(r).upper().split())
            DL.SetWindowText("Black", "RX: " + r)
            SEEN.append(r)
            data = data + " " + r
            ok = has(pattern, data)
            if ok:
                break
        time.sleep(0.2)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def run_setup(ops):
    # Setup commands before the test round; the first failing command skips the rest of the test.
    #   ("pause", seconds)
    #   ("cmd", tid, expected response name in RX, or None = response not checked)
    try:
        for st in ops:
            if st[0] == "pause":
                time.sleep(st[1])
                continue
            section(st[1])
            data = send(st[1])
            if st[2] is None:
                DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
            elif has(RX[st[2]], data):
                DL.SetWindowText("Green", "[" + st[2] + "] received")
            else:
                DL.SetWindowText("Red", "[" + st[2] + "] not received")
                setup_fail(st[1])
                return False
            time.sleep(0.1)
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Setup] Script error: " + str(e))
        DL.fails = DL.fails + 1
        return False
    return True


def run_steps(i, n, title, steps):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("box", title, text)     operator message box (OK only)
    #   ("cmd", tid, expected response name in RX, or None = response not checked)
    #   ("poll", expected response name in RX, timeout ms)   response that comes without a command
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
                continue
            if st[0] == "box":
                DL.ShowMessageBox(st[1], st[2], 0)
                continue
            if st[0] == "poll":
                DL.SetWindowText("Black", "--- Wait for " + st[1] + " (no command sent)")
                if poll(RX[st[1]], st[2]):
                    DL.SetWindowText("Green", "[" + st[1] + "] received")
                else:
                    DL.SetWindowText("Red", "[" + st[1] + "] not received")
                    fail_log.append("[" + title + "] " + st[1] + " FAIL")
                    ok = False
            else:
                DL.SetWindowText("Black", "--- " + st[1])
                data = send(st[1])
                if st[2] is None:
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                elif has(RX[st[2]], data):
                    DL.SetWindowText("Green", "[" + st[2] + "] received")
                else:
                    DL.SetWindowText("Red", "[" + st[2] + "] not received")
                    fail_log.append("[" + title + "] " + st[1] + ": " + st[2] + " FAIL")
                    ok = False
                time.sleep(0.1)
            if not ok:
                DL.SetWindowText("Red", "** FAIL ** (remaining steps skipped, as in Docklight)")
                DL.fails = DL.fails + 1
                break
        if ok:
            DL.SetWindowText("Green", title + ": PASS")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + title + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok

# Expected responses (Docklight receive sequences from VCC009.ptp)
RX = {
    "Raw Date Write Response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 00 89 8F",
    "Read Response 1008 Bytes": "56 69 56 4F 74 65 63 68 32 00 02 25 03 E3 00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 20 21 22 23 24 25 26 27 28 29 2A 2B 2C 2D 2E 2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 40 41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 51 52 53 54 55 56 57 58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 7B 7C 7D 7E 7F 80 81 82 83 84 85 86 87 88 89 8A 8B 8C 8D 8E 8F 90 91 92 93 94 95 96 97 98 99 9A 9B 9C 9D 9E 9F A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 AA AB AC AD AE AF B0 B1 B2 B3 B4 B5 B6 B7 B8 B9 BA BB BC BD BE BF C0 C1 C2 C3 C4 C5 C6 C7 C8 C9 CA CB CC CD CE CF D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 DA DB DC DD DE DF E0 E1 E2 E3 E4 E5 E6 E7 E8 E9 EA EB EC ED EE EF F0 F1 F2 F3 F4 F5 F6 F7 F8 F9 FA FB FC FD FE FF 11 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 20 21 22 23 24 25 26 27 28 29 2A 2B 2C 2D 2E 2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 40 41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 51 52 53 54 55 56 57 58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 7B 7C 7D 7E 7F 80 81 82 83 84 85 86 87 88 89 8A 8B 8C 8D 8E 8F 90 91 92 93 94 95 96 97 98 99 9A 9B 9C 9D 9E 9F A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 AA AB AC AD AE AF B0 B1 B2 B3 B4 B5 B6 B7 B8 B9 BA BB BC BD BE BF C0 C1 C2 C3 C4 C5 C6 C7 C8 C9 CA CB CC CD CE CF D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 DA DB DC DD DE DF E0 E1 E2 E3 E4 E5 E6 E7 E8 E9 EA EB EC ED EE EF F0 F1 F2 F3 F4 F5 F6 F7 F8 F9 FA FB FC FD FE FF 22 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 20 21 22 23 24 25 26 27 28 29 2A 2B 2C 2D 2E 2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 40 41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 51 52 53 54 55 56 57 58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 7B 7C 7D 7E 7F 80 81 82 83 84 85 86 87 88 89 8A 8B 8C 8D 8E 8F 90 91 92 93 94 95 96 97 98 99 9A 9B 9C 9D 9E 9F A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 AA AB AC AD AE AF B0 B1 B2 B3 B4 B5 B6 B7 B8 B9 BA BB BC BD BE BF C0 C1 C2 C3 C4 C5 C6 C7 C8 C9 CA CB CC CD CE CF D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 DA DB DC DD DE DF E0 E1 E2 E3 E4 E5 E6 E7 E8 E9 EA EB EC ED EE EF F0 F1 F2 F3 F4 F5 F6 F7 F8 F9 FA FB FC FD FE FF 33 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 20 21 22 23 24 25 26 27 28 29 2A 2B 2C 2D 2E 2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 40 41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 51 52 53 54 55 56 57 58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 65 66 67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 7B 7C 7D 7E 7F 80 81 82 83 84 85 86 87 88 89 8A 8B 8C 8D 8E 8F 90 91 92 93 94 95 96 97 98 99 9A 9B 9C 9D 9E 9F A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 AA AB AC AD AE AF B0 B1 B2 B3 B4 B5 B6 B7 B8 B9 BA BB BC BD BE BF C0 C1 C2 C3 C4 C5 C6 C7 C8 C9 CA CB CC CD CE CF D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 DA DB DC DD DE DF E0 E1 E2 AA C7",
}


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VCC009")
result = True

# ---- Raw Data Write 1008 / Activate transaction x16
STEPS = [
    ("box", "PAL Tests", "Place ViVOcomm Card. After first beep, lift card outside RF field and present same card again"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
    ("pause", 0.4),
    ("cmd", "Raw Data Write 1008", "Raw Date Write Response"),
    ("pause", 0.4),
    ("cmd", "Activate transaction", "Read Response 1008 Bytes"),
]
result = run_steps(1, 1, "Raw Data Write 1008 / Activate transaction x16", STEPS)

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
