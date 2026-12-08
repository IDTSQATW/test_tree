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


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?\r\nOK = Yes, Cancel = No (GR/NEO1)", 0) == 1)
isNEO4 = False
if isNEO2:
    isNEO4 = (DL.ShowMessageBox("", "Is this NEO4 project?\r\nOK = Yes, Cancel = No", 0) == 1)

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
        ok = DL.Check_RXResponse(0, TAG_DFEC0F)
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
