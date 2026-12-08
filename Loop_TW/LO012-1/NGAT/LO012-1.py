#!/usr/bin/env python
# -*- coding: utf-8 -*-
# LO012-1 - CT card (ICC slot) pass-through stress test, based on LO012 (SAM version)
# PT START, then 1000 cycles of the ICC slot (interface 20h):
#   Get ATR (2C-12) -> Exchange APDU SELECT 1PAY.SYS.DDF01 (2C-13) -> Contact Power Off (2C-18)
#   The card response (SW1 SW2 of the R-APDU) must be 90 00 or 6A 82 in every cycle.
#   If the card returns 61 XX (T=0, XX bytes available), GET RESPONSE (00 C0 00 00 XX) is sent first.
# then PT STOP. Stops at the first failure.
# Timeout of each step is 2000 ms (LO012-1.txt). LO012 uses 200 ms for SAM (NEO3-19954);
# a CT card needs power-up and ATR, so 2000 ms is used here.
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


VALID_SW = ["9000", "6A82"]     # 90 00 = OK, 6A 82 = no PSE on card (also valid)


def card_sw():
    # return SW1 SW2 of the R-APDU in response 0 (data field of the 2C-13 response), "" if none
    b = str(DL.Get_RXResponse(0)).split()
    if len(b) < 16:
        return ""
    n = int(b[12] + b[13], 16)
    data = b[14:14 + n]
    if len(data) < 2:
        return ""
    return (data[-2] + data[-1]).upper()


def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- TEST BEGINS ----------------
CYCLES = 1000
RSP_2C_OK = HDR + " 2C 00"
RSP_2C18_OK = HDR + " 2C 00 00 00 1C 9B"

APDU_TID = '*** Step 4 - Exchange APDU Data -- 1 PAY (ICC)'
GET_RSP_TID = '*** Step 4-1 - GET RESPONSE (ICC)'

STEPS = [
    ('*** Step 3 - Get ATR (ICC)', RSP_2C_OK),
    (APDU_TID, RSP_2C_OK),
    ('*** Step 5 - Contact Power Off (ICC)', RSP_2C18_OK),
]

passCount = 0
if DL.ShowMessageBox("", "Does reader support CT card & CT card (EMV test card) was inserted?\r\nOK = Yes, Cancel = No", 0) == 1:
    DL.SetWindowText("Black", "--- PassThrough: START")
    Result = run('*** Step 2 - PassThrough-----START', RSP_2C_OK)
    if not Result:
        fail("PassThrough START")

# 第 j 輪
 # ├─ Get ATR       → 2C 狀態 00？        否 → FAIL，停止
 # ├─ APDU SELECT   → 2C 狀態 00？        否 → FAIL，停止
 # │    └─ SW 是 61 XX？ → 送 GET RESPONSE → 失敗 → FAIL，停止
 # │    └─ 最後的 SW 是 9000 或 6A82？    否 → FAIL，停止
 # ├─ Power Off     → 2C 00 00 00？       否 → FAIL，停止
 # └─ 通過輪數 +1，進入第 j+1 輪

    if Result:
        for j in range(1, CYCLES + 1):
            DL.SetWindowText("Black", "Test cycle: " + str(j))
            for tid, expect in STEPS:
                if not run(tid, expect):
                    fail(tid + " at cycle " + str(j) + " => check RX or RX respond time...")
                    Result = False
                    break
                if tid == APDU_TID:
                    # make sure the card really answered: R-APDU must end with 90 00 or 6A 82
                    sw = card_sw()
                    if len(sw) == 4 and sw[:2] == "61":
                        # T=0: 61 XX = XX bytes still available -> GET RESPONSE with Le = XX
                        DL.SetWindowText("Black", "SW 61 " + sw[2:] + " -> GET RESPONSE (Le = " + sw[2:] + ")")
                        if not (DL.SendCommand_ReplaceQustionMark(GET_RSP_TID, sw[2:]) and DL.Check_RXResponse(0, RSP_2C_OK)):
                            fail(GET_RSP_TID + " at cycle " + str(j) + " => check RX or RX respond time...")
                            Result = False
                            break
                        sw = card_sw()
                    if sw not in VALID_SW:
                        fail(tid + " at cycle " + str(j) + " => card SW = [" + sw + "], expect 9000 or 6A82")
                        Result = False
                        break
            if not Result:
                break
            passCount = passCount + 1

    DL.SetWindowText("Black", "--- PassThrough: STOP")
    run('*** Step 6 - PassThrough-----STOP')
    time.sleep(0.5)
else:
    fail("Reader does not support CT card or CT card is not inserted")

DL.SetWindowText("Black", "CT card test is completed: " + str(passCount) + " / " + str(CYCLES) + " cycles passed")
summary()
