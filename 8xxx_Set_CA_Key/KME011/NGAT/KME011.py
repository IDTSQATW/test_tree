#!/usr/bin/env python
# -*- coding: utf-8 -*-
# KME011 - Delete all CA public keys (D0-25), then load test CA public keys (D0-23) for RID A0 00 00 00 04 (12 indexes) and RID B0 12 34 56 78 (6 indexes) (converted from KME011.pts)
# Commands are the TIDs in KME011.txt (NGAT adds the ViVOtech2 header, length and CRC).
# The Docklight block guarded by "If 0 Then" (send sequences aa..24, max keys reached) never
# runs, so it is not converted.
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
    #   ("cmd", tid, checks[, label])   checks = [(name, pattern), ...], or None = response not checked
    #                                   label = Docklight comment logged before the command (default: tid)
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
                DL.SetWindowText("Black", "--- " + (st[3] if len(st) > 3 else st[1]))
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
DL.SetWindowText("Blue", "TEST CASE: KME011")
result = True

# ---- Delete all CA public keys (D0-25), then load test CA public keys (D0-23) for RID A0 00 00 00 04 (12 indexes) and RID B0 12 34 56 78 (6 indexes)
# Every step runs only if the previous one passed (Docklight "If result <> 0" chain).
# All Docklight WaitForSequence timeouts are 10000 ms (TIMEOUT in KME011.txt).
STEPS = [
    ("cmd", "DeleteAllKeys", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")], "Delete All CA Public Key"),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index 00", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index 02", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index 05", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index EF", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F1", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F3", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F5", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F6", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F7", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F8", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index F9", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key A0 00 00 00 04 - Index FA", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F3", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F5", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F6", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F7", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F8", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
    ("pause", 0.4),
    ("cmd", "Set Test Key B0 12 34 56 78 - Index F9", [("Successful Command", "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4")]),
]
result = run_steps(1, 1, "KME011", STEPS)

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
