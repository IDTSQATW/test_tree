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

# Objective: NEO 4 - Get DRS Info (C7-3A) with data 01 (Register Value).
#            Every Source ID must be present and must be the "no tamper / PCI activated" value
#            defined in "NEO 2 Internal Commands updating C7-3A (2026-12-11)", For NEO 4 Products.
# Source block format: <SourceID 1 byte><SourceLen 1 byte><SourceData>

THRESH_X = 2    # SEN_ANA0 temperature threshold: Config Value must be at least x below the Original Value

NAMES = {
    0x00: "MH1903 Self check Error", 0x10: "Battery", 0x11: "Tamper Switch", 0x12: "Temperature",
    0x13: "Voltage", 0x17: "MFK situation", 0x18: "Sensor SR register Value", 0x1A: "Sensor Config Value",
    0x1F: "Other (Reserved2)", 0x20: "RTC Attack Timer Value", 0x21: "UTC of RTC Attack Timer", 0x22: "System UTC",
    0x28: "External Sensor Detailed", 0x29: "Sensor Voltage", 0x2A: "Sensor Temperature", 0x2B: "Sensor Ext Config",
    0x2C: "Sensor ANA", 0x2D: "Sensor Voltage Glitch Detect", 0x2E: "Sensor Other"
}

def meaning(sid, v):
    # value meaning from NEO 2 IDG Rev 136.3, Get DRS Info (C7-3A), For NEO 4 Products
    if sid == 0x00:
        if v == 0x00: return "Normal"
        if v == 0xFE: return "Case tampered"
        m = []
        if v & 0x01: m.append("FWApp Self-Test Error")
        if v & 0x04: m.append("Project DT Self-Test Error")
        return ", ".join(m) if m else "Unknown"
    if sid == 0x10:
        return {0x00: "Normal", 0x01: "Battery low error", 0xFF: "Not checked"}.get(v, "Unknown")
    if sid == 0x11:
        if v == 0x00: return "Normal"
        if v == 0xFE: return "Not checked"
        return "Error on " + ", ".join(["Tamper Switch %d" % b for b in range(8) if v & (1 << b)])
    if sid in (0x12, 0x13):
        nm = "Temperature" if sid == 0x12 else "Voltage"
        return {0x00: "Normal", 0x01: nm + " High or Low", 0xFE: "Not checked"}.get(v, "Unknown")
    if sid == 0x17:
        return {0x00: "Exist", 0x01: "Does not exist (erased by tamper, or tamper not enabled yet)"}.get(v, "Unknown")
    if sid == 0x1F:
        return {0xFF: "Not used"}.get(v, "Unknown")
    return ""

REQUIRED = [0x00, 0x10, 0x11, 0x12, 0x13, 0x17, 0x18, 0x1A, 0x1F, 0x20, 0x21, 0x22,
            0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E]
SR_BITS = [(20, "SSC"), (19, "Software"), (18, "Mesh"), (17, "Xtal32k"), (16, "Voltage Glitch"),
           (15, "Low temperature"), (14, "High temperature"), (13, "Low voltage"), (12, "High voltage")]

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
log("black", "*** Get DRS Info (C7-3A) w/ 01 - Register Value")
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
        nm = NAMES.get(sid, "(not defined for NEO 4)")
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
    for sid in REQUIRED:
        if sid not in blocks:
            fail("Source %02X %s is missing" % (sid, NAMES.get(sid, "")))
    for sid in order:
        if sid not in REQUIRED:
            warn("Source %02X is not defined for NEO 4: %s" % (sid, hx(blocks[sid])))

def need_len(sid, n):
    if sid not in blocks:
        return False
    if len(blocks[sid]) != n:
        fail("%02X %s: SourceLen = %d (expected %d)" % (sid, NAMES.get(sid, ""), len(blocks[sid]), n))
        return False
    return True

#-----------------------------------------------------------------
if (Result):
    log("black", "*** Check every Source ID")

    # 00 / 10 / 11 / 12 / 13 / 17 : 00 = Normal, MFK Exist ; 1F = FF (Not used)
    def check_byte(sid):
        if need_len(sid, 1):
            v = blocks[sid][0]
            exp = 0xFF if sid == 0x1F else 0x00
            txt = "%02X %s = %02X (%s)" % (sid, NAMES[sid], v, meaning(sid, v))
            if v == exp:
                ok(txt)
            else:
                fail(txt + ", expected %02X (%s)" % (exp, meaning(sid, exp)))
    for sid in [0x00, 0x10, 0x11, 0x12, 0x13, 0x17]:
        check_byte(sid)

    # 18 Sensor SR register: no attack
    if need_len(0x18, 4):
        v = u32(blocks[0x18])
        if v == 0:
            ok("18 Sensor SR register Value = " + hx(blocks[0x18]) + " (no attack)")
        else:
            att = [n for (b, n) in SR_BITS if v & (1 << b)]
            att += ["Tamper Switch %d" % s for s in range(8) if v & (1 << s)]
            fail("18 Sensor SR register Value = " + hx(blocks[0x18]) + " -> attacked: " + ", ".join(att))

    # 1A Sensor Config Value: Vol Glitch / Low temperature / High temperature must be checked
    if need_len(0x1A, 4):
        v = u32(blocks[0x1A])
        miss = [n for (b, n) in [(18, "Vol Glitch"), (15, "Low temperature"), (14, "High temperature")] if not v & (1 << b)]
        if miss:
            fail("1A Sensor Config Value = " + hx(blocks[0x1A]) + " -> not checked: " + ", ".join(miss))
        else:
            ok("1A Sensor Config Value = " + hx(blocks[0x1A]))
        if v & 0xFF != 0xFF:
            warn("1A Tamper Switch config = %02X (not all 8 switches are checked)" % (v & 0xFF))

    # 1F Other (Reserved2) = FF
    check_byte(0x1F)

    # 20 RTC Attack Timer = 0, 21 length 0
    if need_len(0x20, 4):
        if u32(blocks[0x20]) == 0:
            ok("20 RTC Attack Timer Value = " + hx(blocks[0x20]) + " (no tamper)")
        else:
            t = ""
            if 0x21 in blocks and len(blocks[0x21]) == 6:
                t = ", attack time " + utc(blocks[0x21])
            fail("20 RTC Attack Timer Value = " + hx(blocks[0x20]) + " (expected 00 00 00 00)" + t)
    if 0x21 in blocks:
        if len(blocks[0x21]) == 0:
            ok("21 UTC of RTC Attack Timer: length 0")
        else:
            fail("21 UTC of RTC Attack Timer = " + hx(blocks[0x21]) + " (expected length 0)")

    # 22 System UTC: length 6
    if 0x22 in blocks:
        if len(blocks[0x22]) == 6:
            ok("22 System UTC = " + utc(blocks[0x22]))
        elif len(blocks[0x22]) == 0:
            warn("22 System UTC is not set (length 0)")
        else:
            fail("22 System UTC: SourceLen = %d (expected 0 or 6)" % len(blocks[0x22]))

    # 28 External Sensor: SEN_EXT0..7_EN = 000000AA, SEN_EXTS_START = 800000AA
    if need_len(0x28, 36):
        check_value(0x28, blocks[0x28], [0x000000AA] * 8 + [0x800000AA])

    # 29 Sensor Voltage: SEN_VH_EN / SEN_VL_EN = 00000055
    if need_len(0x29, 8):
        check_value(0x29, blocks[0x29], [0x00000055, 0x00000055])

    # 2A Sensor Temperature (PCI activated): SEN_TH_EN / SEN_TL_EN = 000000AA
    if need_len(0x2A, 8):
        check_value(0x2A, blocks[0x2A], [0x000000AA, 0x000000AA])

    # 2B Sensor Ext Config (PCI activated): bit13,12 = 11, bit23,22 = 01
    if need_len(0x2B, 4):
        v = u32(blocks[0x2B])
        b1312 = (v >> 12) & 3
        b2322 = (v >> 22) & 3
        if b1312 == 3 and b2322 == 1:
            ok("2B Sensor Ext Config = " + hx(blocks[0x2B]) + " (bit13,12=11, bit23,22=01)")
        else:
            fail("2B Sensor Ext Config = " + hx(blocks[0x2B]) + " -> bit13,12=%d%d (expected 11), bit23,22=%d%d (expected 01)"
                 % (b1312 >> 1, b1312 & 1, b2322 >> 1, b2322 & 1))

    # 2C Sensor ANA: SEN_ANA0, SEN_ANA1, SEN_ANA0_Original
    if need_len(0x2C, 12):
        ana0, ana1, orig = words(blocks[0x2C])
        log("black", "2C SEN_ANA0 = %08X, SEN_ANA1 = %08X, SEN_ANA0_Original = %08X" % (ana0, ana1, orig))
        if ana0 & (1 << 10):
            ok("2C SEN_ANA0 bit10 = 1")
        else:
            fail("2C SEN_ANA0 bit10 = 0 (expected 1)")
        if orig == 0xFFFFFFFF:
            warn("2C SEN_ANA0_Original = FFFFFFFF (not recorded, re-connect the Coin Battery once) -> temperature thresholds not compared")
        else:
            for (nm, sh, mk) in [("Low Temperature Threshold (bit9..6)", 6, 0xF), ("High Temperature Threshold (bit5..3)", 3, 0x7)]:
                cfg = (ana0 >> sh) & mk
                org = (orig >> sh) & mk
                if org >= THRESH_X:
                    good = cfg <= org - THRESH_X
                    rule = "<= %d" % (org - THRESH_X)
                else:
                    good = cfg == 0
                    rule = "= 0"
                txt = "2C %s: Config %d, Original %d (Config must be %s)" % (nm, cfg, org, rule)
                if good:
                    ok(txt)
                else:
                    fail(txt)

    # 2D Sensor Voltage Glitch Detect: bit2 = 0, bit1,0 = 11
    if need_len(0x2D, 4):
        v = u32(blocks[0x2D])
        if (v & 0x04) == 0 and (v & 0x03) == 3:
            ok("2D Sensor Voltage Glitch Detect = " + hx(blocks[0x2D]) + " (bit2=0, bit1,0=11)")
        else:
            fail("2D Sensor Voltage Glitch Detect = " + hx(blocks[0x2D]) + " -> bit2=%d (expected 0), bit1,0=%d%d (expected 11)"
                 % ((v >> 2) & 1, (v >> 1) & 1, v & 1))

    # 2E Sensor Other: SEN_XTAL32_EN = 00000055, SEN_MESH_EN = 80000055, SEN_VOLGLITCH_EN = 000000AA
    if need_len(0x2E, 12):
        check_value(0x2E, blocks[0x2E], [0x00000055, 0x80000055, 0x000000AA])

#-----------------------------------------------------------------
flush()
if(0 < (DL.fails + DL.warnings)):
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
