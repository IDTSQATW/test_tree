#!/usr/bin/env python
# -*- coding: utf-8 -*-
# SECM001 - Key loading (KLK, master session key index 9), secure session with encrypted Beep, Display, Activate Transaction and PassThrough (ViVOwallet W001) (converted from SECM001.pts)
# Commands are the TIDs in SECM001.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Encrypted payloads are sent as stored in the Docklight project (no encryption/decryption in this script).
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


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def run_steps(i, n, title, steps, box=None):
    # One test round made of several steps, run in order; the first failing step ends the round
    # (as in Docklight, where every step is guarded by "If result <> 0").
    #   ("pause", seconds)
    #   ("box", title, text)   operator message box (OK only, as in Docklight)
    #   ("cmd", tid, checks)   checks = [(name, pattern), ...], or None = response not checked
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, title))
    ok = True
    try:
        if box:
            DL.ShowMessageBox(box[0], box[1], 0)
        for st in steps:
            if st[0] == "pause":
                time.sleep(st[1])
            elif st[0] == "box":
                DL.ShowMessageBox(st[1], st[2], 0)
            else:
                DL.SetWindowText("Black", "--- " + st[1])
                DL.SendCommand(st[1])
                if st[2] is None:
                    DL.SetWindowText("Black", "[" + st[1] + "] response not checked (as in Docklight)")
                else:
                    data = " ".join(responses())
                    missing = []
                    for name, pat in st[2]:
                        if has(pat, data):
                            DL.SetWindowText("Green", "[" + name + "] received")
                        else:
                            DL.SetWindowText("Red", "[" + name + "] not received")
                            missing.append(name)
                    if missing:
                        fail_log.append("[" + title + "] " + st[1] + ": " + ", ".join(missing) + " FAIL")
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SECM001")
result = True

# ---- Key loading (KLK, master session key index 9), secure session with encrypted Beep, Display, Activate Transaction and PassThrough (ViVOwallet W001)
# Every step runs only if the previous one passed (Docklight "If result <> 0" chain).
# All Docklight WaitForSequence timeouts are 10000 ms (TIMEOUT in SECM001.txt).
STEPS = [
    ("cmd", "Terminate secure session", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Delete Key", [("Load Key Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03")]),
    ("pause", 0.5),
    ("cmd", "Set Unecrypted KLK", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("pause", 0.5),
    ("cmd", "Set Unecrypted KLK 2", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("pause", 0.5),
    ("cmd", "Ecrypted KLK", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("pause", 0.5),
    ("cmd", "Master Session Index 9", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("pause", 0.5),
    ("cmd", "Load secure session key", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("pause", 0.5),
    ("cmd", "Start secure session", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Beep:", [("Beep Response", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53")]),
    ("cmd", "Display welcome in center (encrypted)", [("Display Welcome", "56 69 56 4F 74 65 63 68 32 00 83 00 00 08 ##")]),
    ("box", "Advanced PassThrough", "Place ViVOwallet W001 card on reader After pressing ok. When ready click on OK"),
    ("cmd", "Activate Transaction (Encrypted)", [("Transaction Response", "56 69 56 4F 74 65 63 68 32 00 02 00 00 70 06 8F 1A 32 A1 85 41 D6 C5 D4 66 C2 8A B0 80 75 04 62 18 E4 43 8D D6 1A 12 2D 4A E6 5E B7 17 57 B7 4B BF 7F D6 5E 02 20 A0 F5 94 5B C0 45 12 D6 89 97 5B A1 8D F0 58 BC 3F 82 7A A0 D4 66 B4 E2 A8 8A AB F4 EA EA A4 73 72 8A 7F 22 67 D9 21 9A B0 72 9B CC 08 86 C8 77 E5 92 00 B2 5C CC 45 11 BC E9 4C 0E C1 CB 40 1A 9F 72 67 6C DC 50 27 A9 F3 2E")]),
    ("pause", 1),
    ("cmd", "PassThourgh Start", [("PassThrough Response", "56 69 56 4F 74 65 63 68 32 00 2C 00 ##")]),
    ("box", "Advanced PassThrough", "Place ViVOwallet W001 card on reader After pressing ok. When ready click on OK"),
    ("cmd", "Poll for token", [("Poll For Token", "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 ED 30 51 70 5D CD A6 3A 8D E9")]),
    ("cmd", "PassThrough Stop", [("PassThrough Response", "56 69 56 4F 74 65 63 68 32 00 2C 00 ##")]),
    ("cmd", "Terminate secure session", [("Secure Mode Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
]
result = run_steps(1, 1, "SECM001", STEPS)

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
