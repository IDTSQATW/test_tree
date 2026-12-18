#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LDIMG002 - load virtual walmart store png images and show them as a slide show (converted from LDIMG002.pts)
# Commands are the TIDs in LDIMG002.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
DL.SetWindowText("Blue", "TEST CASE: LDIMG002")
result = True

# Manual step: the images are downloaded to the reader by run.bat with download.exe
# (a separate tool, not a DL command). File names are relative to the test folder.
IMAGES = [
    'walmartLogo1.png',
    'walmartLogo.png',
    'walmartLady.png',
]
section("Download images (manual step)")
for f in IMAGES:
    DL.SetWindowText("Black", "download " + f + " " + f + " <COM port>")
if DL.ShowMessageBox("Download images", "Manual step: in the test folder run 'download <file> <file> <COM port>' for each image listed in the log (" + ", ".join(IMAGES) + "), as run.bat does. Click OK when the download is done, Cancel to stop the test.", 0) != 1:
    result = False
    setup_fail("Download images (manual step)")

# Show the virtual walmart store images as a slide show; the operator confirms them
GEN = "83 00"   # Docklight "generic 83-xx resp"
for tid in ["Enable Custom Display Mode", "stop slides show"]:
    if result:
        section(tid)
        result = run_step(tid, GEN, "generic 83-xx resp")
time.sleep(1)

if result:
    section("slides show walmart 1")
    result = run_step("slides show walmart 1", GEN, "generic 83-xx resp")

if result:
    result = ask("Do you see three walmart images (Two walmart logo images and one A lady with shopping cart image) showed up alteratively?")
    DL.SetWindowText("Black", "--- result is " + str(result))
    if not result:
        DL.fails = DL.fails + 1
        fail_log.append("[slides show walmart 1] FAIL (operator)")
        DL.SetWindowText("Red", "Slide show images not seen: FAIL")

if result:
    section("stop slides show")
    result = run_step("stop slides show", GEN, "generic 83-xx resp")
    DL.SetWindowText("Black", "--- result is " + str(result))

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
