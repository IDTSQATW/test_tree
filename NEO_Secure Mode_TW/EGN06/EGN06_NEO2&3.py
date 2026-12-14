#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

# Objective: NEO 2 / NEO 3 - Get DRS Info (C7-3A) with data 01 (Register Value).
#            Every Source ID must be present and must be the "no tamper" value defined in
#            NEO 2 IDG Rev 136.3 and "NEO 2 Internal Commands updating C7-3A (2026-12-11)", For NEO 2 or NEO 3 Products.
# Source block format: <SourceID 1 byte><SourceLen 1 byte><SourceData>

# MODEL: "AUTO" = NEO 3 platform if the response has Source 17 (MFK situation), otherwise NEO 2
#        "NEO2" / "NEO3" = force the model
MODEL = "AUTO"

NAMES = {
    0x00: "K81 Self check Error", 0x01: "TM4 Check Value Error", 0x02: "2nd TM4 Check Value Error",
    0x10: "Battery", 0x11: "Tamper Switch", 0x12: "Temperature", 0x13: "Voltage", 0x14: "TM4 removal sensor",
    0x15: "K81 RTC TOF", 0x16: "K81 clock CTF", 0x17: "MFK situation",
    0x18: "DryIce SR register Value", 0x1A: "DryIce TER register Value", 0x1B: "DryIce IER register Value",
    0x1C: "DryIce CR register Value", 0x1D: "Tamper Option", 0x1E: "RTC CR register Value", 0x1F: "Other (Reserved2)",
    0x20: "DryIce TSR register Value", 0x21: "UTC of DryIce TSR register Value", 0x22: "System UTC",
    0x23: "RTC TTR register Value", 0x24: "SIM_UIDH register Value", 0x25: "SIM_UIDMH register Value",
    0x26: "SIM_UIDML register Value", 0x27: "SIM_UIDL register Value"
}

def meaning(sid, v):
    # value meaning from NEO 2 IDG Rev 136.3, Get DRS Info (C7-3A), For NEO 2 or NEO 3 Products
    if sid == 0x00:
        if v == 0x00: return "Normal"
        if v == 0xFE: return "Case tampered"
        m = []
        if v & 0x01: m.append("FWApp Self-Test Error")
        if v & 0x02: m.append("NEO 3 Secure DT Self-Test Error")
        if v & 0x04: m.append("NEO 3 Project DT Self-Test Error / Absent / updating not finished")
        return ", ".join(m) if m else "Unknown"
    if sid == 0x01:
        return {0x00: "Normal", 0x01: "Error", 0xFE: "Command not successful (TM4 not working, or tampering)"}.get(v, "Unknown")
    if sid == 0x02:
        return {0x00: "Normal", 0x01: "Error", 0xFF: "TM4 slave not present"}.get(v, "Unknown")
    if sid == 0x10:
        return {0x00: "Normal", 0x01: "Battery low error", 0xFF: "Not checked"}.get(v, "Unknown")
    if sid == 0x11:
        if v == 0x00: return "Normal"
        if v == 0xFE: return "Not checked"
        return "Error on " + ", ".join(["Tamper Switch %d" % b for b in range(8) if v & (1 << b)])
    if sid in (0x12, 0x13):
        nm = "Temperature" if sid == 0x12 else "Voltage"
        return {0x00: "Normal", 0x01: nm + " High or Low", 0xFE: "Not checked"}.get(v, "Unknown")
    if sid == 0x14:
        return {0x00: "Normal", 0x01: "TM4 sensor remove error", 0xFE: "Not checked"}.get(v, "Unknown")
    if sid == 0x15:
        return {0x00: "Normal", 0x01: "RTC time overflow error", 0xFE: "Not checked"}.get(v, "Unknown")
    if sid == 0x16:
        return {0x00: "Normal", 0x01: "Clock frequency out of range", 0xFE: "Not checked"}.get(v, "Unknown")
    if sid == 0x17:
        return {0x00: "Exist", 0x01: "Does not exist (erased by tamper, or tamper not enabled yet)"}.get(v, "Unknown")
    if sid == 0x1F:
        return {0xFF: "Not used"}.get(v, "Unknown")
    return ""

REQ_NEO2 = [0x00, 0x01, 0x02, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x1F]
REQ_NEO3 = REQ_NEO2 + [0x17, 0x18, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27]
REQ_NEO3.sort()
REG32 = [0x18, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x20, 0x23, 0x24, 0x25, 0x26, 0x27]   # 4-byte register values

# NGAT clears the log window when it holds more than 32 blocks, and every DL.SetWindowText call is one block.
# So consecutive lines of the same color are collected and written with a single DL.SetWindowText call.
_buf = []
_bufc = [None]

def flush():
    if _buf:
        DL.SetWindowText(_bufc[0], "\r\n".join(_buf))
        del _buf[:]
    _bufc[0] = None

def log(color, text):
    if _bufc[0] is not None and color.lower() != _bufc[0].lower():
        flush()
    _bufc[0] = color
    _buf.append(text)

def fail(msg):
    log("red", "*** FAIL: " + msg)
    DL.fails = DL.fails + 1

def warn(msg):
    log("blue", "*** WARNING: " + msg)
    DL.warnings = DL.warnings + 1

def ok(msg):
    log("Green", "OK  " + msg)

def hx(b):
    return " ".join(["%02X" % x for x in b])

def u32(b):
    return (b[0] << 24) | (b[1] << 16) | (b[2] << 8) | b[3]

def words(b):
    return [u32(b[i:i+4]) for i in range(0, len(b) - 3, 4)]

def utc(b):
    return "20%02X/%02X/%02X %02X:%02X:%02X" % (b[0], b[1], b[2], b[3], b[4], b[5])

def crc16(b):
    c = 0xFFFF
    for x in b:
        c ^= x << 8
        for i in range(8):
            if c & 0x8000:
                c = ((c << 1) ^ 0x1021) & 0xFFFF
            else:
                c = (c << 1) & 0xFFFF
    return c

def to_bytes(h):
    return [int(h[i:i+2], 16) for i in range(0, len(h) - 1, 2)]

def check_value(sid, val, expect):
    # expect: list of 32-bit words, or a single byte value
    name = "%02X %s" % (sid, NAMES.get(sid, ""))
    if isinstance(expect, list):
        exp = []
        for w in expect:
            exp += [(w >> 24) & 0xFF, (w >> 16) & 0xFF, (w >> 8) & 0xFF, w & 0xFF]
    else:
        exp = [expect]
    if val == exp:
        ok(name + " = " + hx(val))
        return True
    fail(name + " = " + hx(val) + " (expected " + hx(exp) + ")")
    return False

#-----------------------------------------------------------------
log("black", "*** Get DRS Info (C7-3A) w/ 01 - Register Value (NEO 2 / NEO 3)")
flush()
DL.SendIOCommand("IDG", "C7 3A 01", 3000, 1)
rsp = DL.Get_RXResponse(0)
if rsp == None:
    rsp = ""
h = str(rsp).replace(" ", "").upper()
log("black", "RX: " + str(rsp))

status = None
data = []
p = h.find("5669564F746563683200C7")
if p >= 0:
    frame = to_bytes(h[p:])
    if len(frame) >= 14:
        status = frame[11]
        dlen = (frame[12] << 8) | frame[13]
        data = frame[14:14 + dlen]
        if len(data) < dlen:
            fail("Data length is %d, but only %d bytes received" % (dlen, len(data)))
        crc = frame[14 + dlen:16 + dlen]
        if len(crc) == 2:
            c = crc16(frame[:14 + dlen])
            if crc != [c >> 8, c & 0xFF] and crc != [c & 0xFF, c >> 8]:
                fail("CRC error: received " + hx(crc) + ", calculated %04X" % c)
elif h.startswith("C7") and len(h) >= 8:
    frame = to_bytes(h)
    status = frame[1]
    dlen = (frame[2] << 8) | frame[3]
    data = frame[4:4 + dlen]

if status == None:
    fail("No C7 response")
    Result = False
elif status != 0x00:
    fail("C7 status code = %02X (expected 00)" % status)
    Result = False

#-----------------------------------------------------------------
# Parse <SourceID><SourceLen><SourceData>
blocks = {}
order = []
if (Result):
    i = 0
    while i + 1 < len(data):
        sid = data[i]
        sl = data[i + 1]
        if i + 2 + sl > len(data):
            fail("Source %02X: length %d exceeds the data" % (sid, sl))
            break
        if sid in blocks:
            fail("Source %02X appears twice" % sid)
        blocks[sid] = data[i + 2:i + 2 + sl]
        order.append(sid)
        i = i + 2 + sl
    # RX split by Source ID: <SourceID> <SourceLen> <SourceData>
    log("black", "------ C7-3A RX split by Source ID ------")
    if p >= 0:
        log("black", "Header      : " + hx(frame[0:10]))
        log("black", "Cmd/Status  : " + hx(frame[10:12]) + "    Data Length: " + hx(frame[12:14]) + " (%d)" % dlen)
    for sid in order:
        b = blocks[sid]
        nm = NAMES.get(sid, "(not defined)")
        if len(b) > 8 and len(b) % 4 == 0:
            # long blocks: one 32-bit register per line, like the spec examples
            log("black", "%02X %02X %-24s %s" % (sid, len(b), "", nm))
            for k in range(0, len(b), 4):
                log("black", "      %s" % hx(b[k:k+4]))
        else:
            log("black", "%02X %02X %-24s %s" % (sid, len(b), hx(b), nm))
    if p >= 0 and len(frame) >= 16 + dlen:
        log("black", "CRC         : " + hx(frame[14 + dlen:16 + dlen]))
    log("black", "-----------------------------------------")
    if MODEL == "NEO2" or MODEL == "NEO3":
        model = MODEL
    elif 0x17 in blocks:
        model = "NEO3"
    else:
        model = "NEO2"
    REQUIRED = REQ_NEO3 if model == "NEO3" else REQ_NEO2
    log("black", "Model: " + model + (" (auto: Source 17 %s)" % ("present" if 0x17 in blocks else "absent") if MODEL == "AUTO" else " (forced)"))
    for sid in REQUIRED:
        if sid not in blocks:
            fail("Source %02X %s is missing" % (sid, NAMES.get(sid, "")))
    for sid in order:
        if sid not in REQUIRED:
            warn("Source %02X is not defined for " + model + ": %s" % (sid, hx(blocks[sid])))

def need_len(sid, n):
    if sid not in blocks:
        return False
    if len(blocks[sid]) != n:
        fail("%02X %s: SourceLen = %d (expected %d)" % (sid, NAMES.get(sid, ""), len(blocks[sid]), n))
        return False
    return True

#-----------------------------------------------------------------
if (Result):
    log("black", "*** Check every Source ID (" + model + ")")

    def check_byte(sid, allowed):
        # allowed: list of acceptable values, the first one is the normal value
        if need_len(sid, 1):
            v = blocks[sid][0]
            txt = "%02X %s = %02X (%s)" % (sid, NAMES[sid], v, meaning(sid, v))
            if v in allowed:
                ok(txt)
            else:
                fail(txt + ", expected " + " or ".join(["%02X (%s)" % (a, meaning(sid, a)) for a in allowed]))

    check_byte(0x00, [0x00])          # K81 Self check: Normal
    check_byte(0x01, [0x00])          # TM4 Check Value: Normal
    check_byte(0x02, [0x00, 0xFF])    # 2nd TM4: Normal, or TM4 slave not present
    check_byte(0x10, [0x00])          # Battery
    # 11 Tamper Switch: NEO3 HW -> value of Switch 0 and 1 can be ignored
    if need_len(0x11, 1):
        v = blocks[0x11][0]
        txt = "11 Tamper Switch = %02X (%s)" % (v, meaning(0x11, v))
        if v == 0xFE:
            fail(txt + ", expected 00 (Normal)")
        elif model == "NEO3" and (v & 0xFC) == 0:
            ok(txt + ("" if v == 0 else " -> Switch 0/1 ignored on NEO3 HW"))
        elif v == 0x00:
            ok(txt)
        else:
            fail(txt + ", expected 00 (Normal)")
    for sid in [0x12, 0x13, 0x14, 0x15, 0x16]:
        check_byte(sid, [0x00])
    if model == "NEO3":
        check_byte(0x17, [0x00])      # MFK situation: Exist
    check_byte(0x1F, [0xFF])          # Other (Reserved2): Not used

    if model == "NEO3":
        for sid in REG32:
            need_len(sid, 4)

        # 18 DryIce SR: compared with the spec examples, a tamper sets bit0 and the tamper pin bits 16..23
        if 0x18 in blocks and len(blocks[0x18]) == 4:
            v = u32(blocks[0x18])
            bad = [b for b in [0] + list(range(16, 24)) if v & (1 << b)]
            if bad:
                fail("18 DryIce SR register Value = " + hx(blocks[0x18]) + " -> tamper bits set: " + ", ".join(["bit%d" % b for b in bad]))
            else:
                ok("18 DryIce SR register Value = " + hx(blocks[0x18]) + " (bit0 and bit16..23 = 0)")

        # 1D Tamper Option
        if 0x1D in blocks and len(blocks[0x1D]) == 4:
            v = u32(blocks[0x1D])
            opt = {0: "no option", 1: "VP3350 HW", 2: "NEO3 HW"}.get(v, "Unknown")
            if v in (1, 2):
                ok("1D Tamper Option = " + hx(blocks[0x1D]) + " (" + opt + ")")
            elif v == 0:
                warn("1D Tamper Option = " + hx(blocks[0x1D]) + " (no option)")
            else:
                fail("1D Tamper Option = " + hx(blocks[0x1D]) + " (Unknown, expected 01 VP3350 HW or 02 NEO3 HW)")

        # 20 DryIce TSR = 0 (no tamper), 21 length 0
        if 0x20 in blocks and len(blocks[0x20]) == 4:
            if u32(blocks[0x20]) == 0:
                ok("20 DryIce TSR register Value = " + hx(blocks[0x20]) + " (no tamper)")
            else:
                t = ""
                if 0x21 in blocks and len(blocks[0x21]) == 6:
                    t = ", tamper time " + utc(blocks[0x21])
                fail("20 DryIce TSR register Value = " + hx(blocks[0x20]) + " (expected 00 00 00 00)" + t)
        if 0x21 in blocks:
            if len(blocks[0x21]) == 0:
                ok("21 UTC of DryIce TSR register Value: length 0")
            else:
                fail("21 UTC of DryIce TSR register Value = " + hx(blocks[0x21]) + " (expected length 0)")

        # 22 System UTC: length 6
        if 0x22 in blocks:
            if len(blocks[0x22]) == 6:
                ok("22 System UTC = " + utc(blocks[0x22]))
            elif len(blocks[0x22]) == 0:
                warn("22 System UTC is not set (length 0)")
            else:
                fail("22 System UTC: SourceLen = %d (expected 0 or 6)" % len(blocks[0x22]))

        # Other registers: "Please refer to datasheet" in the spec -> length checked above, value shown only
        info = ["%02X %s = %s" % (sid, NAMES[sid], hx(blocks[sid])) for sid in [0x1A, 0x1B, 0x1C, 0x1E, 0x23, 0x24, 0x25, 0x26, 0x27]
                if sid in blocks and len(blocks[sid]) == 4]
        if info:
            log("black", "Registers shown only (spec: refer to datasheet):")
            for t in info:
                log("black", "    " + t)

#-----------------------------------------------------------------
flush()
if(0 < (DL.fails + DL.warnings)):
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
