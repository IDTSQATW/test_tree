#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BR106 - Verify COM port baudrate auto detection at 9600, 19200, 38400, 57600, 115200 w/ temp cmd 30-02
# (converted from BR106.pts)
# For each baud rate: the reader is set with 30-02 (temporary), then NGAT's COM port follows and pings.
# A failed step skips the remaining baud rates, like Docklight. At the end the reader is set back to
# the default baud rate with 30-01.
# Commands are the TIDs in BR106.txt (NGAT adds the ViVOtech2 header, length and CRC;
# "Set Baud Rate - 57600" is sent RAW because the Docklight frame has an extra FF byte after the CRC).
import sys
import time
import re
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
PING_OK = "18 00 00 00 FA 83"          # Docklight "Ping Successful"
BAUDS = ["9600", "19200", "38400", "57600", "115200"]
# True: change NGAT's COM baud rate from the script with DL.ChangeConfiguration("BaudRate=...")
#       (same as a .txt "CONFIG:BaudRate=" entry; UNVERIFIED on a real setup).
# False: ask the operator to change it by hand.
AUTO_BAUD = True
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


def read_ngat_config():
    # [PORT] CurrentPort and [COM] PortNum / BaudRate from NGAT's config.ini (empty if not readable)
    cfg = {}
    try:
        import System
        path = System.IO.Path.Combine(System.AppDomain.CurrentDomain.BaseDirectory, "config.ini")
        sec = ""
        for line in open(path).read().splitlines():
            line = line.strip()
            if line.startswith("["):
                sec = line.strip("[]").strip().upper()
            elif "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                if (sec == "PORT" and k == "CurrentPort") or (sec == "COM" and k in ("PortNum", "BaudRate")):
                    cfg[k] = v.strip()
    except Exception:
        pass
    return cfg


def check_com_port(cfg):
    # The baud rate only matters on the RS232 (COM) connection
    port = cfg.get("CurrentPort", "?")
    DL.SetWindowText("Black", "NGAT port = " + port + ", COM = " + cfg.get("PortNum", "?") + " @ " + cfg.get("BaudRate", "?") + " baud")
    if port.upper() == "COM":
        return True
    return DL.ShowMessageBox("", "This test needs NGAT connected to the reader through the RS232 (COM) port (current NGAT port: " + port + ").\r\nConnect NGAT via COM, then click OK (Cancel = stop the test)", 0) == 1


def ask_default_baud(cfg):
    # Docklight used POSBaudRate from Regress.Config: the default baud rate of the reader and the host
    b = cfg.get("BaudRate", "")
    if b in BAUDS and DL.ShowMessageBox("", "Default baud rate of the reader and NGAT = " + b + " (from NGAT config.ini). Correct?", 0) == 1:
        return b
    for b in ["115200", "9600", "19200", "38400", "57600"]:
        if DL.ShowMessageBox("", "Is the default baud rate of the reader and NGAT " + b + "?", 0) == 1:
            return b
    return None


def set_host_baud(baud):
    # Docklight DL.SetChannelSettings: change NGAT's own COM port baud rate
    DL.SetWindowText("Black", "*** Set NGAT COM PORT at " + baud + " ***")
    done = False
    if AUTO_BAUD:
        try:
            DL.ChangeConfiguration("BaudRate=" + baud)   # UNVERIFIED
            now = read_ngat_config().get("BaudRate", baud)
            done = (now == baud)
            if not done:
                DL.SetWindowText("Red", "NGAT config.ini still shows " + now + " baud")
        except Exception as e:
            DL.SetWindowText("Red", "DL.ChangeConfiguration failed: " + str(e))
    if not done:
        DL.ShowMessageBox("Baud rate", "Set the NGAT COM port baud rate to " + baud + " (8, N, 1) and reconnect, then click OK", 0)
    DL.SetWindowText("Black", "*** Set NGAT COM PORT *** - COMPLETE")
    time.sleep(1)


def ping(label, item):
    # Ping; a failure is recorded as "item Ping FAIL"
    if not step("Ping", PING_OK, label):
        DL.SetWindowText("Red", "** FAIL **")
        fail_log.append("[" + item + "] Ping FAIL")
        DL.fails = DL.fails + 1
        return False
    return True


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BR106")
DL.SetWindowText("Black", "Verify COM port baudrate auto detection at 9600, 19200, 38400, 57600, 115200 w/ temp cmd 30-02")
result = True
cfg = read_ngat_config()

# ---- Pre-condition
section("NGAT COM port")
if not check_com_port(cfg):
    setup_fail("NGAT COM port")
    result = False

default_baud = None
if result:
    default_baud = ask_default_baud(cfg)
    if default_baud is None:
        setup_fail("Default baud rate")
        result = False
    else:
        DL.SetWindowText("Black", "Default baud rate = " + default_baud)

# ---- Start test: Set Baud Rate temp (30-02) on the reader, then NGAT, then Ping
if result:
    go = True   # Docklight "If result <> 0": a failed step skips the remaining baud rates
    for i, baud in enumerate(BAUDS):
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [%d/%d] %s baud ====================" % (i + 1, len(BAUDS), baud))
        if not go:
            DL.SetWindowText("Red", "Skipped (previous step failed)")
            continue
        try:
            DL.SetWindowText("Black", "*** Setting " + baud + " Baud on Reader ***")
            if step("Set Baud Rate - " + baud + " temp", "30 00 00 00", "Baud Rate Accepted"):
                DL.SetWindowText("Black", "Setting " + baud + " Baud on Reader - COMPLETE")
                set_host_baud(baud)
                DL.SetWindowText("Black", "*** Ping OPEN COM PORT ***")
                go = ping("Ping Successful @ " + baud, baud + " baud")
                if go:
                    DL.SetWindowText("Green", baud + " baud: PASS")
            else:
                go = False
                DL.SetWindowText("Red", "Setting " + baud + " Baud on Reader - Failed")
                fail_log.append("[" + baud + " baud] Set Baud Rate - " + baud + " temp FAIL")
                DL.fails = DL.fails + 1
        except Exception as e:
            go = False
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + baud + " baud] Script error: " + str(e))
            DL.fails = DL.fails + 1
        time.sleep(1)

    # ---- Restore: reader back to the default baud rate (30-01), then NGAT, then Ping
    section("Set Reader back to default baudrate of " + default_baud)
    try:
        # Docklight does not check this response (only the Ping below decides)
        step("Set Baud Rate - " + default_baud, "30 00 00 00", "Baud Rate Accepted")
        section("Set POS COM PORT to default Settings (" + default_baud + " baud)")
        set_host_baud(default_baud)
        DL.SetWindowText("Black", "Pinging open port...")
        if ping("Ping Successful @ " + default_baud, "Default " + default_baud + " baud"):
            DL.SetWindowText("Green", "Ping OPEN COM PORT - COMPLETE")
    except Exception as e:
        DL.SetWindowText("Red", "Script error: " + str(e))
        fail_log.append("[Default " + default_baud + " baud] Script error: " + str(e))
        DL.fails = DL.fails + 1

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
