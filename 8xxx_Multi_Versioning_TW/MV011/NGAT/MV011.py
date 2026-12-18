#!/usr/bin/env python
# -*- coding: utf-8 -*-
# MV011 - Get Product Full Information (29-01): CT module (only if CT supported) and CL module, expect status 00
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"


def run(tid, expect=None, update=True):
    # send a TID defined in the .txt; if expect is given, check response 0 contains it
    ret = DL.SendCommand(tid)
    if expect is None:
        return ret
    return ret and DL.Check_RXResponse(0, expect, update)


def _ascii_of(vals):
    # Value as text if it is all printable ASCII (CR/LF allowed, trailing CR/LF dropped), else ""
    if not vals or any(not (32 <= c < 127 or c in (0x0D, 0x0A)) for c in vals):
        return ""
    return "".join(chr(c) if 32 <= c < 127 else "." for c in vals).rstrip(".")


def show_rx_split():
    # Show response 0 split into header / tags (1-byte tag, 1-byte length) / CRC,
    # with the ASCII text of each tag (for "check ASCII screen")
    try:
        h = "".join(str(DL.Get_RXResponse(0)).split()).upper()
    except Exception:
        return
    b = [h[i:i + 2] for i in range(0, len(h), 2)]
    if len(b) < 14:
        return
    n = int(b[12], 16) * 256 + int(b[13], 16)
    DL.SetWindowText("Black", "RX header : " + " ".join(b[:14]) + "  (cmd " + b[10] + ", status " + b[11] + ", data length " + str(n) + ")")
    data = b[14:14 + n]
    i = 0
    while i < len(data):
        if i + 1 >= len(data):
            DL.SetWindowText("Black", "  Remaining : " + " ".join(data[i:]))
            break
        tag = data[i]
        ln = int(data[i + 1], 16)
        if i + 2 + ln > len(data):
            DL.SetWindowText("Black", "  Remaining : " + " ".join(data[i:]))
            break
        val = data[i + 2:i + 2 + ln]
        DL.SetWindowText("Black", "  Tag " + tag + " (len " + str(ln) + ") : " + (" ".join(val) if val else "(empty)"))
        txt = _ascii_of([int(x, 16) for x in val])
        if txt:
            DL.SetWindowText("Blue", "      ASCII : " + txt)
        i += 2 + ln
        # In 29-01 each value is followed by CR LF (0D 0A), not counted in the length
        if data[i:i + 2] == ["0D", "0A"]:
            i += 2
    crc = b[14 + n:]
    if crc:
        DL.SetWindowText("Black", "RX CRC    : " + " ".join(crc))


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + msg)


def notice(msg):
    DL.SetWindowText("Blue", "///// NOTICE ///////////////////////////////////////////////////////////")
    DL.SetWindowText("Blue", msg)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
supportCT = (DL.ShowMessageBox("", "Does the reader support CT?", 0) == 1)
steps = []
if supportCT:
    steps.append('29-01 Get Product, CT Card module information')
steps.append('29-01 Get Product, CL Card module information')

for tid in steps:
    DL.SetWindowText("Black", "--- " + tid)
    if not run(tid, HDR + " 29 00"):
        fail(tid)
        break
    show_rx_split()
    time.sleep(0.5)

notice("Please check ASCII screen, make sure reader return correct data that meet spec!!")
summary()
