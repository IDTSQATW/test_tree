#!/usr/bin/env python
# -*- coding: utf-8 -*-
# DIR003 - Check create dir and file transfer cmd avail (converted from DIR003.pts)
# Commands are the TIDs in DIR003.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
RetOfStep = True
Result= True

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


def ascii_of(resp):
    # Printable text of the data part of a response (file list / free space)
    out = ""
    for h in resp.split()[14:-2]:
        try:
            c = int(h, 16)
        except ValueError:
            continue
        out += chr(c) if 32 <= c < 127 else ("," if c == 0 else ".")
    return out


def run_step(i, n, label, tid, rname, pattern, pause, show):
    # One Docklight SendSequence + WaitForSequence pair; a failure stops the remaining steps
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (i, n, label))
    ok = False
    try:
        if pause:
            time.sleep(pause)
        DL.SendCommand(tid)
        rs = responses()
        if show:
            for r in rs:
                DL.SetWindowText("Black", "Data: " + ascii_of(r))
        ok = has(pattern, " ".join(rs))
        if ok:
            DL.SetWindowText("Green", "[" + rname + "] received")
        else:
            DL.SetWindowText("Red", "[" + rname + "] not received")
            DL.SetWindowText("Red", "** FAIL **")
            what = "[Step " + str(i) + " " + label + "] " + rname + " FAIL"
            if i < n:
                what += ", remaining steps skipped"
            fail_log.append(what)
            DL.fails = DL.fails + 1
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Step " + str(i) + " " + label + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
        ok = False
    time.sleep(0.5)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: DIR003")
result = True

# Each step: send the command and wait for the expected response, as the Docklight
# "If result <> 0 Then SendSequence / WaitForSequence" blocks do. A failed step skips the rest.
STEPS = [
    # (log label, TID, expected response name, expected pattern, pause before sending [s], log data as text)
    ("Create Directory 'apple' (83-25)", "Create Directory 'apple' (83-25)", 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('File Download - part 1 - testfile.x:20bytes', 'File Download - part 1 - testfile.x:20bytes', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('File Download - part 2 - testfile.x:20bytes', 'File Download - part 2 - testfile.x:20bytes', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('File Download - part 1 - apple/applefile.x:30bytes', 'File Download - part 1 - apple/applefile.x:30bytes', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('File Download - part 2 - apple/applefile.x:30bytes', 'File Download - part 2 - apple/applefile.x:30bytes', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('File Download - part 3 - apple/applefile.x:30bytes', 'File Download - part 3 - apple/applefile.x:30bytes', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('List root apple - recursive', 'List root apple - recursive', 'List root apple - recursive resp',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 15 61 70 70 6C 65 2F 61 70 70 6C 65 66 69 6C 65 2E 78 3A 33 30 00 03 30", 0, True),
    ('List testfile.x at root', 'List testfile.x at root', 'List testfile.x at root resp',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 0E 74 65 73 74 66 69 6C 65 2E 78 3A 32 30 00 90 D9", 0, True),
    ('Delete File - testfile.x in ROOT', 'Delete File - testfile.x in ROOT', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('Delete File - applefile.x in ROOT/apple', 'Delete File - applefile.x in ROOT/apple', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
    ('Delete Directory - apple', 'Delete Directory - apple', 'List Directory OK',
     "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03", 0, False),
]
N = len(STEPS)
for idx in range(N):
    label, tid, rname, pattern, pause, show = STEPS[idx]
    if not run_step(idx + 1, N, label, tid, rname, pattern, pause, show):
        result = False
        break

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
