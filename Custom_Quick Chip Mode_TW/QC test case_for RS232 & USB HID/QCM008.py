#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey ='FEDCBA9876543210F1F1F1F1F1F1F1F1'

#Objective: Encryption ON, MSR/ CT/ CL transaction are failed under Quick Chip Mode.

#-----------------------------------------------------------------
# Check HW function
hwcheck = DL.ShowMessageBox("", "Does the project support CT readr", 0)
if hwcheck == 1:
    n = 4
else:
    n = 3

# Get Data Encryption (C7-37) = encryption ON
if (Result):
	DL.SetWindowText("black", "*** Get Data Encryption (C7-37)")
	DL.SendIOCommand("IDG", "C7 37", 3000, 1) 
	DL.Check_RXResponse("C7 00 00 01 03")
	time.sleep(0.5)
#-----------------------------------------------------------------
VIVO_HEADER = '56 69 56 4F 74 65 63 68 32 00'   # "ViVOtech2\0"，每筆封包的開頭

def split_packets(data):
    # 依封包標頭把資料切成一筆一筆 (RS232 可能一次讀到多筆黏在一起)
    packets = []
    if not data:
        return packets
    pos = data.find(VIVO_HEADER)
    if pos == -1:
        return [data.strip()]
    if data[:pos].strip():
        packets.append(data[:pos].strip())   # 標頭前若有其他資料，也保留顯示
    while pos != -1:
        nxt = data.find(VIVO_HEADER, pos + len(VIVO_HEADER))
        end = nxt if nxt != -1 else len(data)
        packets.append(data[pos:end].strip())
        pos = nxt
    return packets

def show_response(data):
    # 顯示讀到的資料；一次讀到多筆時，每筆分行並加上編號
    packets = split_packets(data)
    if len(packets) <= 1:
        DL.SetWindowText("blue", data)
    else:
        DL.SetWindowText("black", "--- 1 次讀取收到 " + str(len(packets)) + " 筆封包 ---")
        for idx, packet in enumerate(packets):
            DL.SetWindowText("blue", "[Packet " + str(idx + 1) + "] " + packet)
#-----------------------------------------------------------------
if (Result):
    DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, RS232 or USB")
    for i in range (1, n):
        if i == 1:
            DL.ShowMessageBox("Notice", "swipe card w/ abnormal method (transaction is failed) --> Click OK")
        if i == 2:
            DL.ShowMessageBox("Notice", "tap T=0 card --> Click OK")
        if i == 3:
            DL.ShowMessageBox("Notice", "insert card P/N: 80005206-002 (until reader beep, remove card) --> Click OK")
        strCardData = DL.GetResponse()
        show_response(strCardData)
        target_patterns = [
            '56 69 56 4F 74 65 63 68 32 00 02',]
        if all(pattern in strCardData for pattern in target_patterns):
            DL.SetWindowText("GREEN", "Format PASS")
        else:
            DL.SetWindowText("red", "Format FAIL")
            DL.fails=DL.fails+1
        if i == 1:#MSR----------------------------
            # 先收齊 MSR 的所有回應：一直讀到收到 DF EE 25 那筆為止 (最多讀 5 筆，避免卡住)
            msr_responses = [strCardData]
            while ('DF EE 25' not in msr_responses[-1]) and (len(msr_responses) < 5):
                resp = DL.GetResponse()
                show_response(resp)
                if not resp:
                    break   # 沒有再收到資料
                msr_responses.append(resp)
            all_msr = " | ".join(msr_responses)

            # 1. 正常應固定 2 筆回應 (DFEF61 F2 20 + DFEE25)，3 筆以上就是 FAIL
            #    用封包標頭 "ViVOtech2\0" 計算筆數：USB 會分 2 次讀到，RS232 可能 1 次讀到 2 筆黏在一起
            msr_count = all_msr.count('56 69 56 4F 74 65 63 68 32 00')
            if msr_count == 2:
                DL.SetWindowText("GREEN", "MSR response count (2) PASS")
            else:
                DL.SetWindowText("red", "MSR response count FAIL: expect 2, got " + str(msr_count))
                DL.fails = DL.fails + 1

            # 2. 不應出現 DF EF 61 02 50 24 (NEO3-20650)
            if 'DF EF 61 02 50 24' in all_msr:
                DL.SetWindowText("red", "Tag DFEF61 (50 24) FAIL: should not appear (NEO3-20650)")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("GREEN", "Tag DFEF61 (50 24) not present PASS")

            # 3. 應出現 DF EF 61 02 F2 20
            if 'DF EF 61 02 F2 20' in all_msr:
                DL.SetWindowText("GREEN", "Tag DFEF61 (F2 20) PASS")
            else:
                DL.SetWindowText("red", "Tag DFEF61 (F2 20) FAIL")
                DL.fails = DL.fails + 1

            # 4. 應出現 DF EE 25 02 30 12 與 DF EF 57
            target_patterns1 = [
                'DF EE 25 02 30 12',
                'DF EF 57',
                ]
            if all(pattern in all_msr for pattern in target_patterns1):
                DL.SetWindowText("GREEN", "MSR PASS")
            else:
                DL.SetWindowText("red", "MSR FAIL")
                DL.fails = DL.fails + 1
        
        if i == 2:#CL----------------------------
            target_patterns1 = [
                'DF EE 02 04',]
            if all(pattern in strCardData for pattern in target_patterns1):
                DL.SetWindowText("GREEN", "CL PASS")
            else:
                DL.SetWindowText("red", "CL FAIL")
                DL.fails=DL.fails+1
        
        if i == 3:#CT----------------------------
            target_patterns1 = [
                'DF EE 25 02 50',]
            if all(pattern in strCardData for pattern in target_patterns1):
                DL.SetWindowText("GREEN", "CT PASS")
            else:
                DL.SetWindowText("red", "CT FAIL")
                DL.fails=DL.fails+1
else:
    DL.fails=DL.fails+1
#-----------------------------------------------------------------Change to 
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )