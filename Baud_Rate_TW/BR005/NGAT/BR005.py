#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR005 - Issue FXT-431: 30-01 115200 must survive a power cycle (converted from BR005.pts)
# Commands are the TIDs in BR005.txt. IDG TIDs: NGAT adds the header, length and CRC.
# RAWIDG TIDs are sent byte for byte (bad length / bad CRC frames).
import sys
import time
import re

HDR = "56 69 56 4F 74 65 63 68 32 00"
ACCEPTED = "30 00 00 00 ?? ??"      # Docklight receive sequence "Baud Rate Accepted"
PING_OK = "18 00 00 00 FA 83"       # Docklight receive sequence "Ping Successful"
SUPPORTED = [9600, 19200, 38400, 57600, 115200]
fail_log = []   # failed items, shown in red in the final summary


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
    try:
        late = DL.GetResponse()
        if late is not None and str(late).strip() != "":
            out.append(" ".join(str(late).upper().split()))
    except Exception:
        pass
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def _reconnect():
    """Close and reopen the reader connection after a send error"""
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try: DL.CloseDevice()
    except Exception: pass
    time.sleep(3)
    try: DL.OpenDevice()
    except Exception as e: DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def send(tid, tmo=None):
    """Send one TID of the .txt and return all responses as one string.
    IDG commands go out with SendIOCommand (DL.SendCommand throws a NullReference after a
    reader reboot); RAWIDG frames (bad length / bad CRC) need DL.SendCommand(tid)."""
    body, t, raw = TIDS[tid]
    if tmo is None:
        tmo = t
    DL.SetWindowText("Black", "TX [" + tid + "]")
    for attempt in range(2):
        try:
            if raw:
                DL.SendCommand(tid)
            else:
                DL.SendIOCommand("IDG", body, tmo, 1)
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + tid + "]: " + str(e))
            if attempt == 0:
                _reconnect()
            else:
                DL.warnings = DL.warnings + 1
                fail_log.append("[" + tid + "] could not be sent after reconnecting")
    return " ".join(responses())


def expect(tid, pattern, label, tmo=None):
    # Send a TID; PASS when the response contains the pattern
    data = send(tid, tmo)
    ok = has(pattern, data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] received")
    else:
        fail("[" + tid + "] " + label + " not received", data)
    time.sleep(0.5)
    return ok


def expect_not(tid, pattern, label, tmo=None):
    # Send a TID; PASS when the response does NOT contain the pattern
    data = send(tid, tmo)
    ok = not has(pattern, data)
    if ok:
        DL.SetWindowText("Green", "[" + label + "] not received, as expected")
    else:
        fail("[" + tid + "] " + label + " received, but it must not be", data)
    time.sleep(0.5)
    return ok


def fail(item, data=None):
    DL.fails = DL.fails + 1
    fail_log.append(item)
    msg = "***** FAIL ***** " + item
    if data is not None:
        msg += "\r\n   RX: " + (data if data else "no response")
    DL.SetWindowText("Red", msg)


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def original_baud():
    # Docklight read the reader's normal baud from Regress.Config.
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
    # DL.ChangeConfiguration writes [COM] BaudRate=<baud> to NGAT config.ini and reconnects the reader.
    # If it is not available, ask the operator.
    try:
        DL.ChangeConfiguration("BaudRate=" + str(baud))
        DL.SetWindowText("Black", "NGAT COM port set to " + str(baud) + " baud")
    except Exception as e:
        DL.SetWindowText("Orange", "DL.ChangeConfiguration not available: " + str(e))
        DL.ShowMessageBox("Baud Rate", "Set the NGAT COM port to " + str(baud) + " baud (NONE, 8, 1) and reconnect the reader, then click OK", 0)
        DL.SetWindowText("Black", "NGAT COM port set to " + str(baud) + " baud (operator)")
    time.sleep(1)


def reboot_prompt(text):
    DL.ShowMessageBox("Test Step", text, 0)
    DL.SetWindowText("Black", "**** Reboot reader: DONE")


def summary():
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Black", "---------- END OF TEST ----------")
    if fail_log:
        DL.SetWindowText("Red", "========== FAIL items (" + str(len(fail_log)) + ") ==========")
        for it in fail_log:
            DL.SetWindowText("Red", "  - " + it)
    if DL.fails == 0:
        DL.SetWindowText("Green", "Result = PASSED")
    else:
        DL.SetWindowText("Red", "Result = FAILED")
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


TIDS = {
    'Set Baud Rate - 9600': ('30 01 01', 5000, False),
    'Set Baud Rate - 19200': ('30 01 02', 5000, False),
    'Set Baud Rate - 38400': ('30 01 03', 5000, False),
    'Set Baud Rate - 57600': ('30 01 04', 5000, False),
    'Set Baud Rate - 115200': ('30 01 05', 5000, False),
    'Ping': ('18 01', 3000, False),
}

# Objective: issue FXT-431 - 30-01 115200 must survive a power cycle

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR005")
ORIG_BAUD = original_baud()
DL.SetWindowText("Black", "Original (Regress.Config) baud rate = " + str(ORIG_BAUD) + " (NGAT config.ini [COM] BaudRate)")
result = True
try:
    section("Testing 115200 Baud")
    result = expect("Set Baud Rate - 115200", HDR + " " + ACCEPTED, "Baud Rate Accepted")
    time.sleep(1)
    if result:
        section("Set NGAT COM PORT >> 115200")
        set_host_baud(115200)
        section("Ping OPEN COM PORT")
        result = expect("Ping", HDR + " " + PING_OK, "Ping Successful at 115200 baud")
    if result:
        DL.ShowMessageBox("Test Step", "Power off/ on reader once --> Click OK if reader is ready on idle mode", 0)
        section("Power off/ on the reader... Ping OPEN COM PORT")
        result = expect("Ping", HDR + " " + PING_OK, "Ping Successful at 115200 baud after power cycle")
except Exception as e:
    fail("Script error: " + str(e))

# ---- Always set the reader and the NGAT COM port back to the original baud
try:
    section("Set Reader back to Regress.Config baudrate of " + str(ORIG_BAUD))
    data = send("Set Baud Rate - " + str(ORIG_BAUD))
    if not has(HDR + " " + ACCEPTED, data):
        # Docklight did not check this restore step: warning only
        DL.warnings = DL.warnings + 1
        fail_log.append("[Set Baud Rate - " + str(ORIG_BAUD) + "] Baud Rate Accepted not received (warning, restore step)")
        DL.SetWindowText("Orange", "Warning: restore to " + str(ORIG_BAUD) + " baud not confirmed, RX: " + (data if data else "no response"))
    time.sleep(1)
    set_host_baud(ORIG_BAUD)
except Exception as e:
    fail("Restore script error: " + str(e))
summary()
