#!/usr/bin/env python
# -*- coding: utf-8 -*-
# AR_LCD003 - LCD control (83-2D/83-2F), operator check (converted from AR_LCD003.pts)
# Commands are the TIDs in AR_LCD003.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
CARD_WAIT_MS = 10000   # time allowed for the operator to present the card
_late = [False]        # True after a card transaction: unsolicited frames may still be queued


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


def drain_rx():
    # Discard frames left over from the last card transaction (e.g. 61-01 LCD messages),
    # so they are not taken as the response of the next command
    if not _late[0]:
        return
    _late[0] = False
    for k in range(5):
        try:
            r = DL.GetResponse()
        except Exception:
            return
        if r is None or str(r).strip() == "":
            return


def report(ok, label):
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")


def step(tid, pattern, label):
    # Send a TID and check the responses contain the expected pattern
    drain_rx()
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    report(ok, label)
    time.sleep(0.5)
    return ok


def card_step(tid, pattern, label, tmo_ms=CARD_WAIT_MS):
    # Card transaction command. The reader can send other frames first (e.g. unsolicited
    # 61-01 LCD messages) and NGAT returns at the first frame, so keep reading with
    # DL.GetResponse() until the expected frame shows up or the time runs out.
    drain_rx()
    _late[0] = True
    t0 = time.time()
    DL.SendCommand(tid)
    data = " ".join(responses())
    while not has(pattern, data) and (time.time() - t0) * 1000.0 < tmo_ms:
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            chunk = " ".join(str(r).upper().split())
            DL.SetWindowText("Blue", "RX (late): " + chunk)
            data = data + " " + chunk
        else:
            time.sleep(0.3)
    ok = has(pattern, data)
    report(ok, label)
    time.sleep(0.5)
    return ok


def ask(title, text):
    # Docklight vbYesNo box: OK = Yes, Cancel = No
    return DL.ShowMessageBox(title, text, 0) == 1


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def fail_item(item):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    DL.SetWindowText("Red", item)


def note(item):
    # A failed check that Docklight does not count: the operator answer asked later decides
    DL.SetWindowText("Orange", item + " (not part of the verdict: the operator answer decides, as in Docklight)")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AR_LCD003")
result = True

try:
    isReader = ask("Test Step", "Are you testing a Vend3 type reader?")
    if isReader:
        if result:
            section("Set display contrast Mid (20)")
            result = step("Set display contrast Mid (20)", "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 ?? ??", "83-xx generial positive resp")
            if not result:
                fail_item("[Set display contrast Mid (20)] 83-xx generial positive resp FAIL")
        if result:
            yes = ask("Test Step", "Do you see the LCD display goes back to normal?")
            result = yes
            if result:
                DL.SetWindowText("Green", "[Do you see the LCD display goes back to normal?] " + ("Yes" if yes else "No") + ": PASS (operator)")
            else:
                fail_item("[Do you see the LCD display goes back to normal?] " + ("Yes" if yes else "No") + ": FAIL (operator)")
    else:
        DL.SetWindowText("Black", "User selected 'No'. It is not a Vend3 type reader.")
        result = False
        fail_item("[Are you testing a Vend3 type reader?] No: User selected 'No'. It is not a Vend3 type reader.")
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
    DL.fails = DL.fails + 1
    result = False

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
