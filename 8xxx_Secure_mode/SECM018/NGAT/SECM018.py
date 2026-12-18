#!/usr/bin/env python
# -*- coding: utf-8 -*-
# SECM018 - Verify running secure session w/ loading master data encryption keys on slot 5-9 and selecting the one on slot 8 (converted from SECM018.pts)
# Commands are the TIDs in SECM018.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: SECM018")
result = True

# ---- Verify running secure session w/ loading master data encryption keys on slot 5-9 and selecting the one on slot 8
# Every step runs only if the previous one passed (Docklight "If result <> 0" chain).
# All Docklight WaitForSequence timeouts are 10000 ms (TIMEOUT in SECM018.txt).
STEPS = [
    ("cmd", "Stop secure session", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Delete all Keys", [("Delete Response", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03")]),
    ("cmd", "Set Unecrypted KLK 0", [("Set KLK Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Set Unecrypted KLK 1", [("Set KLK Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Ecrypted KLK", [("Set KLK Response", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Load Master Session Key (Slot 5)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Load Master Session Key (Slot 6)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Load Master Session Key (Slot 7)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Load Master Session Key (Slot 8)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Load Master Session Key (Slot 9)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Select master data encryption key (Slot 8)", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Return master data encryption key in use", [("master ecryption key in use (Slot 8)", "56 69 56 4F 74 65 63 68 32 00 80 00 00 01 08 ?? ??")]),
    ("cmd", "Load secure session key", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Start secure session", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Beep (encrypted)", [("Beep Response", "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53")]),
    ("cmd", "Stop secure session", [("MS 80-xx generic resp", "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF")]),
    ("cmd", "Beep (encrypted)", [("Beep Error Code", "56 69 56 4F 74 65 63 68 32 00 01 05 00 00 F9 A3")]),
]
result = run_steps(1, 1, "SECM018", STEPS)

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
