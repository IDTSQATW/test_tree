#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO009 - DESFire pass-through stress test (converted from Docklight LO009.pts / LO009.ptp)
# 1. PT OFF, Set Configuration Global On (DF7C / DFEE7C = 01)
# 2. 02-40 with DESFire EV1 2K card -> auto-switch to pass-through (check status + tag DFEC0F)
# 3. 1000 cycles of DESFire APDUs (2C-03): GetVersion x3, Select AID, Auth, Select APP, Create APP,
#    Select APP, Create file, Write, Read (check data)
# 4. PT OFF, remove card, Global Off
# Stops at the first failure.
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"


# Commands and timeouts (same as in LO009.txt), used if SendCommand fails
TID_COMMANDS = {
    "CLT 02-01": ("IDG", "02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 2000),
    "CLT 02-40": ("IDG", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 4000),
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": ("IDG", "2C 01 01", 2000),
    "Set Configuration Global On": ("IDG", "04 00 DF 7C 01 01", 2000),
    "Set Configuration Global Off": ("IDG", "04 00 DF 7C 01 00", 2000),
    "Set Configuration Global On (NEO2)": ("IDG", "04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("IDG", "04 00 DF EE 7C 01 00", 2000),
    "Step 2. Poll for token": ("IDG", "2C 02 00 C8", 2000),
    "Step 3. GetVersion 1": ("IDG", "2C 03 90 60 00 00 00", 2000),
    "Step 4. GetVersion 2": ("IDG", "2C 03 90 AF 00 00 00", 2000),
    "Step 5. GetVersion 3": ("IDG", "2C 03 90 AF 00 00 00", 2000),
    "Step 6. Select default AID": ("IDG", "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 2000),
    "Step 7. Auth 1 Get RandA": ("IDG", "2C 03 90 0A 00 00 01 00 00", 2000),
    "Step 8. Authenticate": ("IDG", "2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00", 2000),
    "Step 9. Select APP 000000": ("IDG", "2C 03 90 5A 00 00 03 00 00 00 00", 2000),
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": ("IDG", "2C 03 90 CA 00 00 05 00 01 11 0F 01 00", 2000),
    "*** Get List of APP": ("IDG", "2C 03 90 6A 00 00 00", 2000),
    "Step 11. Select APP 000111": ("IDG", "2C 03 90 5A 00 00 03 00 01 11 00", 2000),
    "Step 12. Create a Plain Text with ID 01, size 100000": ("IDG", "2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00", 2000),
    "*** Get File ID.": ("IDG", "2C 03 90 6F 00 00 00", 2000),
    "Step 13. Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": ("IDG", "2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00", 2000),
    "Step 14. Read file 01, no offset , no size": ("IDG", "2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00", 2000),
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": ("IDG", "2C 01 00", 10000),
}

def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


frames = []          # replies of the last command, without display messages
watch = Stopwatch.StartNew()


def add_frame(reply):
    # 61-01 (display message) and 02-63 (contact reader) come before the answer: skip them
    if reply[30:35] not in ("61 01", "02 63"):
        frames.append(reply)


def exchange(tid):
    # Send a TID and keep its reply. True = answered within its TIMEOUT
    del frames[:]
    drain()
    protocol, body, timeout_ms = TID_COMMANDS.get(tid, ("", "", 0))
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
        if ok:
            sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - DL.nSpentTime)
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if not ok:
        return False
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_frame(" ".join(reply.upper().split()))
    while not frames and not DL.bIsStopRun and watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms:
        reply = read_frame(100)
        if reply:
            add_frame(reply)
        else:
            time.sleep(0.01)
    return len(frames) > 0


def check_reply(expect, update=False):
    # True if the last command was answered with the expected bytes ("??" = any byte, "**" = any bytes)
    wild = {"??": "[0-9A-F]{2} ?", "**": "(?:[0-9A-F]{2} ?)*?", "##": "(?:[0-9A-F]{2} ?)?"}
    rx = "".join([wild.get(byte, byte + " ?") for byte in expect.split()])
    return len([1 for reply in frames if re.search(rx, reply + " ")]) > 0


def run(tid, expect=None, update=True):
    # send a TID defined in the .txt; if expect is given, check response 0 contains it
    ret = exchange(tid)
    if expect is None:
        return ret
    return ret and check_reply(expect, update)


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        DL.fails = 1
        DL.SetWindowText("Red", "***** FAIL ***** Stopped by the user")
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?\r\nNo = GR/NEO1", 0) == 1)
isNEO4 = False
if isNEO2:
    isNEO4 = (DL.ShowMessageBox("", "Is this NEO4 project?", 0) == 1)

if isNEO2:
    GLOBAL_ON = 'Set Configuration Global On (NEO2)'
    GLOBAL_OFF = 'Set Configuration Global Off (NEO2)'
else:
    GLOBAL_ON = 'Set Configuration Global On'
    GLOBAL_OFF = 'Set Configuration Global Off'

PT_OFF = '>>>>> Set PT mode OFF >>>>>>>>>>>>>>>'
RSP_PT = HDR + " 2C 00 00 00 1C 9B"
TAG_DFEC0F = "DF EC 0F ?? 01 44 03 20 07 04 9B 4C FA 22 2A 80 75 77 81 02 80"


def act_auto_switch():
    # 02-40 on a DESFire card: reader auto-switches to pass-through
    if not isNEO2:
        return run('CLT 02-40', HDR + " 02 50")
    if isNEO4:
        ok = run('CLT 02-40', HDR + " 02 50")                     # NEO3-18738
    else:
        ok = run('CLT 02-40', HDR + " 02 0A ?? ?? ?? ** DF EE 02 04 27 90 00 00")
    if ok:
        ok = check_reply(TAG_DFEC0F)
    return ok


# make sure pass-through mode is off before the test (response not checked)
run(PT_OFF)
time.sleep(0.5)
Result = run(GLOBAL_ON, HDR + " 04 00 00 00")
if not Result:
    fail(GLOBAL_ON)

CYCLES = 1000
RSP_2C_OK = HDR + " 2C 00"
DESFIRE_STEPS = [
    ('Step 3. GetVersion 1', RSP_2C_OK),
    ('Step 4. GetVersion 2', RSP_2C_OK),
    ('Step 5. GetVersion 3', RSP_2C_OK),
    ('Step 6. Select default AID', RSP_2C_OK),
    ('Step 7. Auth 1 Get RandA', RSP_2C_OK),
    ('Step 8. Authenticate', RSP_2C_OK),
    ('Step 9. Select APP 000000', RSP_2C_OK),
    ('Step 10. Create App 000111 with KeySetting 0F and 01 Key', RSP_2C_OK),
    ('Step 11. Select APP 000111', RSP_2C_OK),
    ('Step 12. Create a Plain Text with ID 01, size 100000', RSP_2C_OK),
    ('Step 13. Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD', HDR + " 2C 00 00 02 91 00 31 76"),
    ('Step 14. Read file 01, no offset , no size', HDR + " 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C"),
]

passCount = 0
if Result:
    DL.ShowMessageBox("", "Place Mifare DESFire EV1 2K card on reader and then click OK", 0)
    DL.SetWindowText("Black", "--- cmd 02-40")
    Result = act_auto_switch()
    if not Result:
        fail("02-40: no auto-switch response / tag DFEC0F")
    time.sleep(0.5)

    if Result:
        for i in range(1, CYCLES + 1):
            DL.SetWindowText("Black", "////////// Cycle: " + str(i) + " //////////")
            time.sleep(0.3)
            for tid, expect in DESFIRE_STEPS:
                if not run(tid, expect):
                    fail(tid + " at cycle " + str(i))
                    Result = False
                    break
                time.sleep(0.3)
            if not Result:
                break
            passCount = passCount + 1

    DL.SetWindowText("Black", "--- PassThrough Stop")
    if Result:
        if not run(PT_OFF, RSP_PT):
            fail("PT mode OFF")
    else:
        run(PT_OFF)
        time.sleep(1.0)
    DL.ShowMessageBox("", "Remove the card", 0)

# restore Global config (result ignored, same as Docklight)
run(GLOBAL_OFF)

DL.SetWindowText("Black", "DESFire test is completed: " + str(passCount) + " / " + str(CYCLES) + " cycles passed")
summary()
