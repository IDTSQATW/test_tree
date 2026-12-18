#!/usr/bin/env python
# -*- coding: utf-8 -*-
# KME037 - Load key B0/F5 on both interfaces, delete it on contactless (01): interface 02 still has key, hash, RID and key ID; interface 01 returns Key Not Found (converted from KME037.pts)
# Commands are the TIDs in KME037.txt (NGAT adds the ViVOtech2 header, length and CRC).
# CA public key data is sent exactly as stored in the Docklight project (interface byte 01 = contactless, 02 = contact, 03 = both).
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
DL.SetWindowText("Blue", "TEST CASE: KME037")
result = True

# ---- Load key B0/F5 on both interfaces, delete it on contactless (01): interface 02 still has key, hash, RID and key ID; interface 01 returns Key Not Found
# Every step runs only if the previous one passed (Docklight "If result <> 0" chain).
# All Docklight WaitForSequence timeouts are 10000 ms (TIMEOUT in KME037.txt).
STEPS = [
    ("pause", 0.4),
    ("cmd", "DeleteAllKeys", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Key F5 Contactless 01", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Key F5 Contact 02", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Delete B0 Key Contactless 01", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Get B0 Key Contactless 02", [("Get B0 Key", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 FC 01 01 F7 5E 88 02 85 5C 9B 14 02 7E 51 73 45 71 7E 5C 36 35 B9 1B 00 00 00 03 00 E0 A2 5A 6B D7 83 A5 EF 6B 8F B6 F8 30 55 C2 60 F5 F9 9E A1 66 78 F3 B9 05 3E 0F 64 98 E8 2C 3F 5D 1E 8C 38 F1 35 88 01 7E 2B 12 B3 D8 FF 6F 50 16 7F 46 44 29 10 72 9E 9E 4D 1B 37 39 E5 06 7C 0A C7 A1 F4 48 7E 35 F6 75 BC 16 E2 33 31 51 65 CB 14 2B FD B2 5E 30 1A 63 2A 54 A3 37 1E BA B6 57 2D EE BA F3 70 F3 37 F0 57 EE 73 B4 AE 46 D1 A8 BC 4D A8 53 EC 3C C1 2C 8C BC 2D A1 83 22 D6 85 30 C7 0B 22 BD AC 35 1D D3 60 68 AE 32 1E 11 AB F2 64 F4 D3 56 9B B7 12 14 54 50 05 55 8D E2 60 83 C7 35 DB 77 63 68 17 2F E8 C2 F5 C8 5E 8B 5B 89 0C C6 82 91 1D 2D E7 1F A6 26 B8 81 7F CC C0 89 22 B7 03 86 9F 3B AE AC 14 59 D7 7C D8 53 76 BC 36 18 2F 42 38 31 4D 6C 42 12 FB DD 7F 23 D3 77 6F")]),
    ("pause", 0.4),
    ("cmd", "Get B0 Hash Contactless 02", [("Get B0 Hash", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 16 01 01 F7 5E 88 02 85 5C 9B 14 02 7E 51 73 45 71 7E 5C 36 35 B9 1B 41 70")]),
    ("pause", 0.4),
    ("cmd", "CA GetRids Contact 02", [("Get BO Rids", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 05 B0 12 34 56 78 2F 9B")]),
    ("pause", 0.4),
    ("cmd", "Get Key IDs for B0 12 34 56 78 Contact 02", [("Get B0 Key ID", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 06 B0 12 34 56 78 F5 29 B5")]),
    ("pause", 0.4),
    ("cmd", "Get B0 Key Contactless 01", [("Key Not Found", "56 69 56 4F 74 65 63 68 32 00 D0 4B ##")]),
    ("pause", 0.4),
    ("cmd", "Get B0 Hash Contactless 01", [("Key Not Found", "56 69 56 4F 74 65 63 68 32 00 D0 4B ##")]),
    ("pause", 0.4),
    ("cmd", "CA GetRids Contactless 01", [("Key Not Found", "56 69 56 4F 74 65 63 68 32 00 D0 4B ##")]),
    ("pause", 0.4),
    ("cmd", "Get Key IDs for B0 12 34 56 78 Contactless 01", [("Key Not Found", "56 69 56 4F 74 65 63 68 32 00 D0 4B ##")]),
]
result = run_steps(1, 1, "KME037", STEPS)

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
