#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR004 - Verify setting baud rate at 57600 (converted from BR004.pts)
# Commands are the TIDs in BR004.txt (NGAT adds the ViVOtech2 header, length and CRC).
# Flow (as Docklight): set reader to 57600 -> host COM port to 57600 -> Ping ->
# set reader back to the original baud -> host COM port back -> Ping.
import sys
import time
import re

NAME = "BR004"
TEST_BAUD = 57600
# NOTE: Docklight sets its COM port to 57400 here (typo for 57600); NGAT uses 57600.
ACCEPTED = "30 00 00 00 ?? ??"           # Docklight receive sequence "Baud Rate Accepted"
PING_OK = "18 00 00 00 FA 83"       # Docklight receive sequence "Ping Successful"
SUPPORTED = [9600, 19200, 38400, 57600, 115200]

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


def check(ok, item):
    # Count a failed check (Docklight PrintMyResult)
    if ok:
        DL.SetWindowText("Green", "Result = PASSED")
    else:
        DL.SetWindowText("Red", "Result = FAILED")
        DL.fails = DL.fails + 1
        fail_log.append(item + " FAIL")


def original_baud():
    # Docklight read the reader's normal baud from Regress.Config (115200 in the logs).
    # NGAT: use [COM] BaudRate from NGAT config.ini (the port NGAT is connected with); default 115200.
    try:
        import System
        p = System.IO.Path.Combine(System.AppDomain.CurrentDomain.BaseDirectory, "config.ini")
        sec = ""
        for line in open(p).read().splitlines():
            line = line.strip()
            if line.startswith("["):
                sec = line.upper()
            elif sec == "[COM]" and line.upper().startswith("BAUDRATE="):
                b = int(line.split("=", 1)[1].strip())
                if b in SUPPORTED:
                    return b
    except Exception:
        pass
    return 115200


def set_host_baud(baud):
    # Docklight: DL.SetChannelSettings(COM_Port & ":" & baud & ",NONE,8,1")
    # UNVERIFIED: DL.ChangeConfiguration() (public method of the NGAT RunIronPython object, found by
    # reflection over AutoTestPlatForm.exe) writes [COM] BaudRate=<baud> and [PORT] CurrentPort=COM to
    # NGAT config.ini, then disconnects and reconnects the reader. If it is not available, ask the operator.
    try:
        DL.ChangeConfiguration("BaudRate=" + str(baud))
        DL.SetWindowText("Black", "NGAT COM port set to " + str(baud) + " baud...")
    except Exception as e:
        DL.SetWindowText("Red", "DL.ChangeConfiguration not available: " + str(e))
        DL.ShowMessageBox("Baud Rate", "Set the NGAT COM port to " + str(baud) + " baud (NONE, 8, 1) and reconnect the reader, then click OK", 0)
        DL.SetWindowText("Black", "NGAT COM port set to " + str(baud) + " baud (operator)...")


def ping(baud):
    section("Ping OPEN COM PORT")
    DL.SetWindowText("Black", "Pinging open port...")
    ok = step("Ping", PING_OK, "Ping Successful")
    check(ok, "[Ping @ " + str(baud) + "] Ping Successful")
    DL.SetWindowText("Black", "COM port pinged...")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: " + NAME)
ORIG_BAUD = original_baud()
DL.SetWindowText("Black", "Original (Regress.Config) baud rate = " + str(ORIG_BAUD) + " (NGAT config.ini [COM] BaudRate)")
time.sleep(3)
DL.SetWindowText("Black", "---------- BEGIN TEST ----------")

# ---- Set reader baud, switch host port, ping
try:
    section("Testing " + str(TEST_BAUD) + " Baud")
    DL.SetWindowText("Black", "Set Reader Baud Rate...")
    tid = "Set Baud Rate - " + str(TEST_BAUD)
    check(step(tid, ACCEPTED, "Baud Rate Accepted"), "[" + tid + "] Baud Rate Accepted")
    DL.SetWindowText("Black", "Reader Baud Rate set to " + str(TEST_BAUD) + "...")
    time.sleep(1)

    section("Set NGAT COM PORT")
    set_host_baud(TEST_BAUD)
    time.sleep(1)
    ping(TEST_BAUD)
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[Testing " + str(TEST_BAUD) + " Baud] Script error: " + str(e))
    DL.fails = DL.fails + 1

# ---- Always set the reader and the host port back to the original baud
try:
    section("Set Reader back to Regress.Config baudrate of " + str(ORIG_BAUD))
    tid = "Set Baud Rate - " + str(ORIG_BAUD)
    if not step(tid, ACCEPTED, "Baud Rate Accepted"):
        # Docklight waits for this response but does not count it in the verdict
        DL.warnings = DL.warnings + 1
        fail_log.append("[" + tid + "] Baud Rate Accepted not received (warning, restore step)")

    section("Set NGAT COM PORT to default Settings")
    set_host_baud(ORIG_BAUD)
    time.sleep(1)
    ping(ORIG_BAUD)
except Exception as e:
    DL.SetWindowText("Red", "Script error: " + str(e))
    fail_log.append("[Restore " + str(ORIG_BAUD) + " Baud] Script error: " + str(e))
    DL.fails = DL.fails + 1

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0:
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
