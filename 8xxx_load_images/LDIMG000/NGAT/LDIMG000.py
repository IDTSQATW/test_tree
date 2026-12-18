#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LDIMG000 - erase all virtual store png images (converted from LDIMG000.pts)
# Commands are the TIDs in LDIMG000.txt (NGAT adds the ViVOtech2 header, length and CRC).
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


def test_fail(item, what):
    # A test check failed: count it and list it in the summary
    DL.fails = DL.fails + 1
    fail_log.append("[" + item + "] " + what + " FAIL")
    DL.SetWindowText("Red", item + ": " + what + " FAIL")


def run_step(tid, expect, label):
    # One Docklight SendSequence + WaitForSequence pair; a failure stops the remaining steps
    try:
        if step(tid, expect, label):
            return True
        test_fail(tid, label + " not received")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[" + tid + "] Script error: " + str(e))
        DL.fails = DL.fails + 1
    return False


def ask(text, title=""):
    # Docklight vbYesNo / InputBox(Y/N): OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: LDIMG000")
result = True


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


# Erase the virtual store png images (each store only after the operator agrees).
# As in Docklight, the 83-xx replies are only logged: the verdict is the operator's
# final answer about the directory listing.
STORES = [
    ('Virtual Target Store', ['targetLogo1.png', 'targetNight.png', 'targetLady.png']),
    ('Virtual Walmart Store', ['walmartLogo.png', 'walmartLogo1.png', 'walmartLady.png', 'walmartNight.png']),
    ('Virtual HomeDepot Store', ['hdLogo.png', 'hdLogo1.png', 'hdDay.png', 'hdCoupon.png']),
    ('Virtual Subway Store', ['subwayLogo.png', 'subwayLogo2.png', 'subwayLogo3.png', 'swImg01.png', 'swImg02.png', 'swImg03.png', 'swImg04.png']),
]
for store, files in STORES:
    if not ask("It is about to erase " + store + " png images. Do you want to proceed?"):
        DL.SetWindowText("Black", store + ": skipped by operator")
        continue
    for f in files:
        section("del " + f)
        try:
            step("del " + f, "83", "generic 83-xx resp")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))

for tid in ["list all dir files", "check free space"]:
    section(tid)
    try:
        step(tid, "83", "generic 83-xx resp")
        for r in responses():
            DL.SetWindowText("Black", tid + ": " + ascii_of(r))
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))

if ask("Please check the NGAT log for the script log messages. Do you see any png images show up under the message 'list all dir files'?"):
    result = False
    DL.fails = DL.fails + 1
    fail_log.append("[list all dir files] png images still listed FAIL (operator)")
    DL.SetWindowText("Red", "png images still on the reader: FAIL")
else:
    DL.SetWindowText("Green", "No png images listed: PASS")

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
