#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR001-1 - Test cmd 30-02 under bootloader mode (NEO v1.00.107): every baud (converted from BR001-1.pts)
# Commands are the TIDs in BR001-1.txt. IDG TIDs: NGAT adds the header, length and CRC.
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
    'C7-41 - Enter Boot Loader': ('C7 41', 5000, False),
    'Set Baud Rate - 9600': ('30 02 01', 10000, False),
    'Set Baud Rate - 19200': ('30 02 02', 10000, False),
    'Set Baud Rate - 38400': ('30 02 03', 10000, False),
    'Set Baud Rate - 57600': ('30 02 04', 10000, False),
    'Set Baud Rate - 115200': ('30 02 05', 10000, False),
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR001-1")
ORIG_BAUD = original_baud()
DL.SetWindowText("Black", "Original (Regress.Config) baud rate = " + str(ORIG_BAUD) + " (NGAT config.ini [COM] BaudRate)")
result = True
try:
    for baud in SUPPORTED:
        code = "%02X" % (SUPPORTED.index(baud) + 1)
        tid = "Set Baud Rate - " + str(baud)
        if not result:
            break
        section("C7-41 - Enter Boot Loader")
        result = expect("C7-41 - Enter Boot Loader", HDR + " C7 00 00 00 ?? ??", "C7 00")
        time.sleep(2)
        if result:
            section("CASE: " + str(baud) + " Baud Rate (" + code + "h)")
            DL.SetWindowText("Black", "--- Testing " + str(baud) + " Baud (TEMP)")
            result = expect(tid, HDR + " " + ACCEPTED, "Baud Rate Accepted", 10000)
            time.sleep(1)
        if result:
            if baud == ORIG_BAUD:
                result = expect(tid, HDR + " " + ACCEPTED, "Baud Rate Accepted", 3000)
                time.sleep(1)
            else:
                # the reader now talks at the new baud: no answer at the old host baud
                result = expect_not(tid, HDR + " " + ACCEPTED, "Baud Rate Accepted at " + str(ORIG_BAUD) + " baud", 3000)
        if result:
            section("Set NGAT COM port settings : " + str(baud))
            set_host_baud(baud)
            result = expect(tid, HDR + " " + ACCEPTED, "Baud Rate Accepted at " + str(baud) + " baud", 3000)
        if result:
            reboot_prompt("Reboot reader by manual. Click OK if reader is ready")
            section("Set NGAT COM port to default (" + str(ORIG_BAUD) + ") Settings")
            set_host_baud(ORIG_BAUD)
            result = expect("Set Baud Rate - " + str(ORIG_BAUD), HDR + " " + ACCEPTED,
                            "Baud Rate Accepted at " + str(ORIG_BAUD) + " baud after reboot", 3000)
            time.sleep(1)
except Exception as e:
    fail("Script error: " + str(e))
finally:
    if not result:
        # leave the NGAT COM port at the original baud for the next test
        set_host_baud(ORIG_BAUD)
summary()
