#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR002 - UniPay 3 only: cmd 30-01 with 01h (0x55 preamble), 02h (no preamble) and errors (converted from BR002.pts)
# Commands are the TIDs in BR002.txt. IDG TIDs: NGAT adds the header, length and CRC.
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
    'Ping': ('18 01', 5000, False),
    '30-01 02': ('30 03 02', 10000, False),
    '30-01 01': ('30 03 01', 5000, False),
    '30-01 length error': ('56 69 56 4F 74 65 63 68 32 00 30 03 00 01 01 01 59 9F', 5000, True),
    '30-01 06': ('30 03 06', 5000, False),
    '30-01 crc error': ('56 69 56 4F 74 65 63 68 32 00 30 03 00 01 01 00 00', 5000, True),
}

# 30-01 (UniPay 3 only): 01h = 9600 baud, the reader sends 30 x 0x55 + 0x66 before every response
#                        02h = 9600 baud, no 0x55 preamble
# NOTE: the "+55" checks need the preamble bytes in the received data. If NGAT strips them,
# the RX line of the failed step shows what NGAT received.
PRE55 = "55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 66"

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR002")
DL.SetWindowText("Black", "UniPay 3 only: cmd 30-01 with 01h, 02h and out of range")
result = True
try:
    section("Ping")
    result = expect("Ping", PRE55 + " " + HDR + " " + PING_OK, "Ping Successful +55")
    if result:
        section("Set Baud Rate 30-01: length error")
        result = expect("30-01 length error", PRE55 + " " + HDR + " 30 04 00 00 94 CE", "30 04 +55")
        time.sleep(1)
    if result:
        section("Set Baud Rate 30-01: data error")
        result = expect("30-01 06", PRE55 + " " + HDR + " 30 05 00 00 A3 FE", "30 05 +55")
        time.sleep(1)
    if result:
        section("Set Baud Rate 30-01: crc error")
        result = expect("30-01 crc error", PRE55 + " " + HDR + " 30 04 00 00 94 CE", "30 04 +55")
        time.sleep(1)
    if result:
        section("Ping")
        result = expect("Ping", PRE55 + " " + HDR + " " + PING_OK, "Ping Successful +55")
    # -------------------------------------------------------------
    if result:
        section("Set Baud Rate 30-01: 02h (w/o data 0x55)")
        result = expect("30-01 02", PRE55 + " " + HDR + " 30 00 00 00 48 0E", "30 00 +55", 10000)
        time.sleep(1)
    if result:
        section("Ping")
        data = send("Ping", 3000)
        if has(PRE55 + " " + HDR + " " + PING_OK, data):
            result = False
            fail("[Ping] Ping Successful +55 received after 02h, but the 0x55 preamble must be gone", data)
        elif has(HDR + " " + PING_OK, data):
            DL.SetWindowText("Green", "[Ping Successful] received without 0x55")
        else:
            result = False
            fail("[Ping] Ping Successful not received", data)
    # -------------------------------------------------------------
    if result:
        section("Set Baud Rate 30-01: 01h (w/ data 0x55)")
        data = send("30-01 01", 3000)
        # the answer to 30-01 01 itself still comes without the preamble
        if has(PRE55 + " " + HDR + " 30 00 00 00 48 0E", data):
            result = False
            fail("[30-01 01] 30 00 +55 received, but the answer must come without 0x55", data)
        elif has(HDR + " 30 00 00 00 48 0E", data):
            DL.SetWindowText("Green", "[30 00] received")
        else:
            result = False
            fail("[30-01 01] 30 00 not received", data)
        time.sleep(1)
    if result:
        section("Ping")
        result = expect("Ping", PRE55 + " " + HDR + " " + PING_OK, "Ping Successful +55", 3000)
except Exception as e:
    fail("Script error: " + str(e))
summary()
