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

#Objective: Encryption OFF, MSR/ CT/ CL transaction are failed under Quick Chip Mode.

#-----------------------------------------------------------------
# Check HW function
hwcheck = DL.ShowMessageBox("", "Does the project support CT readr", 0)
if hwcheck == 1:
    n = 4
else:
    n = 3

# Get Data Encryption (C7-37) = encryption OFF
if (Result):
	DL.SetWindowText("black", "*** Get Data Encryption (C7-37)")
	DL.SendIOCommand("IDG", "C7 37", 3000, 1) 
	DL.Check_RXResponse("C7 00 00 01 00")
	time.sleep(0.5)
#-----------------------------------------------------------------
VIVO_HEADER = '56 69 56 4F 74 65 63 68 32 00'   # "ViVOtech2\0", the start of every packet

def split_packets(data):
    # Split the data into packets by header (RS232 may deliver several packets in one read)
    packets = []
    if not data:
        return packets
    pos = data.find(VIVO_HEADER)
    if pos == -1:
        return [data.strip()]
    if data[:pos].strip():
        packets.append(data[:pos].strip())   # keep any data before the first header
    while pos != -1:
        nxt = data.find(VIVO_HEADER, pos + len(VIVO_HEADER))
        end = nxt if nxt != -1 else len(data)
        packets.append(data[pos:end].strip())
        pos = nxt
    return packets

def show_response(data):
    # Show the data read; when one read holds several packets, show each on its own line
    packets = split_packets(data)
    if len(packets) <= 1:
        DL.SetWindowText("blue", data)
    else:
        DL.SetWindowText("black", "--- " + str(len(packets)) + " packets received in 1 read ---")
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
            # Collect all MSR responses first: keep reading until the DF EE 25 one arrives (max 5 reads, to avoid hanging)
            msr_responses = [strCardData]
            while ('DF EE 25' not in msr_responses[-1]) and (len(msr_responses) < 5):
                resp = DL.GetResponse()
                show_response(resp)
                if not resp:
                    break   # no more data
                msr_responses.append(resp)
            all_msr = " | ".join(msr_responses)

            # 1. Exactly 2 responses are expected (DFEF61 F2 20 + DFEE25); 3 or more is FAIL
            #    Count packet headers: USB delivers them in 2 reads, RS232 may deliver both in 1 read
            msr_count = all_msr.count(VIVO_HEADER)
            if msr_count == 2:
                DL.SetWindowText("GREEN", "MSR response count (2) PASS")
            else:
                DL.SetWindowText("red", "MSR response count FAIL: expect 2, got " + str(msr_count))
                DL.fails = DL.fails + 1

            # 2. DF EF 61 02 50 24 must not appear (NEO3-20650)
            if 'DF EF 61 02 50 24' in all_msr:
                DL.SetWindowText("red", "Tag DFEF61 (50 24) FAIL: should not appear (NEO3-20650)")
                DL.fails = DL.fails + 1
            else:
                DL.SetWindowText("GREEN", "Tag DFEF61 (50 24) not present PASS")

            # 3. DF EF 61 02 F2 20 must appear
            if 'DF EF 61 02 F2 20' in all_msr:
                DL.SetWindowText("GREEN", "Tag DFEF61 (F2 20) PASS")
            else:
                DL.SetWindowText("red", "Tag DFEF61 (F2 20) FAIL")
                DL.fails = DL.fails + 1

            # 4. DF EE 25 02 30 12 and DF EF 57 must appear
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