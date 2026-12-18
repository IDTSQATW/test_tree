#!/usr/bin/env python
# -*- coding: utf-8 -*-
# EVT009 - Tamper enable / tamper check under UMFG secure task, then C7-3A security status (converted from EVT009.pts)
# Commands are the TIDs in EVT009.txt (NGAT adds the ViVOtech2 header, length and CRC).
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
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def step(tid, pattern, label):
    # Send a TID and check the response contains the Docklight receive sequence
    DL.SendCommand(tid)
    ok = has(pattern, " ".join(responses()))
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        DL.SetWindowText("Red", "[" + label + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def item_fail(item):
    # Docklight: fcount = fcount + 1 / "** FAIL **"
    DL.fails = DL.fails + 1
    fail_log.append(item + " FAIL")
    DL.SetWindowText("Red", "** FAIL **")


# Docklight receive sequences
RX_9000 = HDR + " 90 00 ?? ??"                                                     # 90 00
RX_TAMPER = HDR + " 90 00 ?? ?? 00 01 ?? 10 01 00 11 01 00 12 01 00 13 01 00"      # 90 00 tamper status
RX_C700 = HDR + " C7 00 00 15 00 01 ?? 10 01 00 11 01 00 12 01 00 13 01 00 17 01 ?? 1F 01 FF"   # C7 00
RX_C73A_01 = [   # C7-3A w/ 01: any one of these is accepted (checked in this order)
    ("C7 00-12", "2B 04 00 44 B0 00 2C 0C ?? ?? 05 53 00 00 00 24 ?? ?? ?? ?? 2D 04 00 00 00 02"),
    ("C7 00-13", "2B 04 00 44 B0 00 2C 0C ?? ?? 05 53 00 00 00 24 ?? ?? ?? ?? 2D 04 00 00 00 02"),
    ("C7 00-93", "2B 04 00 44 B0 00 2C 0C ?? ?? 05 93 00 00 00 24 ?? ?? 06 23 2D 04 00 00 00 02"),
    ("C7 00-C2", "2B 04 00 44 B0 00 2C 0C ?? ?? 04 C2 00 00 00 24 ?? ?? 05 52 2D 04 00 00 00 02"),
    ("ID 2E check", "2E 0C 00 00 00 55 80 00 00 55 00 00 00 AA"),
]

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EVT009")
result = True
result_item = ""     # check that set "result" last (Docklight overwrites result at each step)

try:
    # ---- Pre-condition: master reset (OK = Yes, Cancel = No)
    reset_done = (DL.ShowMessageBox("", "If Reader already do master reset?", 0) == 1)
    if not reset_done:
        result = False
        result_item = "[Master reset] not done"
        DL.SetWindowText("Red", "Please do master reset first.....")

    # ---- Tamper test under UMFG secure task
    if result:
        section("90-07_UMFG Start Secure Task")
        result = step("UMFG Start Secure Task Control", RX_9000, "90 00")
        result_item = "[UMFG Start Secure Task Control] 90 00"
        if result:
            section("Tamper Enable")
            if not step("Tamper Enable", RX_9000, "90 00"):
                item_fail("[Tamper Enable] 90 00")
            section("Tamper Check")
            if not step("Tamper Check", RX_TAMPER, "90 00 tamper status"):
                item_fail("[Tamper Check] 90 00 tamper status")

    if reset_done:
        section("90-07_UMFG Start Secure Task (disable)")
        step("UMFG Start Secure Task Disable", RX_9000, "90 00")    # result ignored, as in Docklight

    # ---- C7-3A (always run, as in Docklight)
    section("C7-3A")
    result = step("C7-3A", RX_C700, "C7 00")
    result_item = "[C7-3A] C7 00"
    if not result:
        item_fail("[C7-3A] C7 00")

    section("C7-3A w/ 01")
    DL.SendCommand("C7-3A w/ 01")
    data = " ".join(responses())
    hit = [name for name, pat in RX_C73A_01 if has(pat, data)]
    result = len(hit) > 0
    result_item = "[C7-3A w/ 01] C7 00-12/-13/-93/-C2/ID 2E check"
    if result:
        DL.SetWindowText("Green", "[" + hit[0] + "] received")
    else:
        DL.SetWindowText("Red", "[C7 00-12 / C7 00-13 / C7 00-93 / C7 00-C2 / ID 2E check] not received")
        item_fail("[C7-3A w/ 01] C7 00-12, C7 00-13, C7 00-93, C7 00-C2, ID 2E check")
except Exception as e:
    result = False
    result_item = ""
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
    DL.fails = DL.fails + 1

if DL.fails != 0:
    result = False
elif not result and result_item:
    # Docklight final result is the last check (not counted as an fcount item)
    DL.fails = DL.fails + 1
    fail_log.append(result_item + " FAIL")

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
