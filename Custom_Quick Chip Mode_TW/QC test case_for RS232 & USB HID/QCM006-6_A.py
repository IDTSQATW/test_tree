#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = 'FEDCBA9876543210F1F1F1F1F1F1F1F1'

#Objective: Encryption OFF, CL test under Quick Chip Mode. (Discover/ VISA MSD/ VISA qVSDC (EMV)/ MasterCard (MSD)/ MChip (EMV)/ INTERAC)

#-----------------------------------------------------------------
# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(1)
    
# 18-01 to let NGAT to reconnect
if (Result):
	DL.SetWindowText("black", "*** Ping the reader")
	DL.SendIOCommand("IDG", "1801", 3000, 1) 
	Result = DL.Check_RXResponse("18 00 00 00")	
	time.sleep(0.2)
#-----------------------------------------------------------------
def cl_data_analysis(strCardData):
    global strKey
    dec57 = ""
    dec5A = ""
    strCardData = strCardData[:41] + " 00" + strCardData[41:]     #add fake attribution to meet NGAT parse rule. (AT mode had no attribution data)

    ksn = DL.GetTLV(strCardData,"DFEE12")	
    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
    if ksn and enc57:
        dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)	
    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
    if ksn and enc5A:
        dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)	
		    
    return dec57, dec5A
#-----------------------------------------------------------------
CARD_NAMES = ["Discover #84", "INTERAC", "VISA #97", "MasterCard MC21", "AMEX XP8 #86", "JCB #136", "CUP #69"]
current_card = ""
fail_log = []   # 收集有失敗的卡，最後在總結中顯示

if (Result):       
    DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, RS232 or USB")
    for i in range (1, 8):
        current_card = CARD_NAMES[i - 1]
        fails_before = DL.fails   # 用來計算這張卡失敗了幾項
        card_note = ""
        if i == 1:
            DL.ShowMessageBox("Notice", "Tap Discover #84 card --> Click OK")
        if i == 2:
            DL.ShowMessageBox("Notice", "Tap INTERAC card --> Click OK")
        if i == 3:
            DL.ShowMessageBox("Notice", "Tap VISA #97 card --> Click OK")
        if i == 4:
            DL.ShowMessageBox("Notice", "Tap MasterCard MC21 card --> Click OK")
        if i == 5:
            DL.ShowMessageBox("Notice", "Tap AMEX XP8 #86 card --> Click OK")
        if i == 6:
            DL.ShowMessageBox("Notice", "Tap JCB #136 card --> Click OK")
        if i == 7:
            DL.ShowMessageBox("Notice", "Tap CUP #69 card --> Click OK")
        # time.sleep(0.2)
        strCardData = ""
        try:
            strCardData = DL.GetResponse()
            if not strCardData:
                # 沒收到任何感應資料：不要繼續處理 (否則後面解析會出錯)
                DL.SetWindowText("red", "[" + current_card + "] 沒有收到感應資料，請確認：")
                DL.SetWindowText("red", "    1. 先把卡片靠近感應區，等感應完成 (讀卡機嗶聲) 後再按 OK")
                DL.SetWindowText("red", "    2. 讀卡機只保留一條連線 (RS232 或 USB 擇一)，另一條要拔掉")
                DL.SetWindowText("red", "    3. 讀卡機與 PC 的連線正常 (COM port / USB HID 有連上)")
                DL.fails += 1
                card_note = "沒有收到感應資料，請確認感應完成後才按 OK、只接一條連線 (RS232 或 USB)"
            else:
                DL.SetWindowText("blue", strCardData)
        
                # call function: cl_data_analysis(strCardData)
                dec57, dec5A = cl_data_analysis(strCardData)
        
                target_patterns = [
                    '56 69 56 4F 74 65 63 68 32 00 02',
                    '9F 39 01 07',
                    'FF EE 01 05 DF EE 30 01 00',
                    'DF EE 26 02 E5 01',
                    '9F 02 06 00 00 00 00 04 44',
                    '9A 03',
                    '9F 21 03',]
                if all(pattern in strCardData for pattern in target_patterns):
                    DL.SetWindowText("GREEN", "Format PASS")
                else:
                    DL.SetWindowText("red", "Format FAIL")
                    DL.fails=DL.fails+1
                if i == 1:#Discover #84----------------------------------------
                    target_patterns1 = [
                        'DF EF 5D 12 36 07 CC CC CC C0 00 1D 49 12 CC CC CC CC CC CC CC CC',
                        'DF EF 5B 08 36 07 CC CC CC C0 00 1F',
                        '84 07 A0 00 00 01 52 30 10',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57 12 36 07 05 00 00 00 00 1D 49 12 10 10 00 03 32 11 23 01"
                    expect5A_Pdata = "5A 08 36 07 05 00 00 00 00 1F"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
        
                if i == 2:#INTERAC----------------------------------------
                    target_patterns1 = [
                        'DF EF 5B 08 54 13 CC CC CC CC 15 13',
                        'DF EF 5D 11 54 13 CC CC CC CC 15 13 D0 51 2C CC CC CC CC CC CC',
                        '84 07 A0 00 00 02 77 10 10',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57115413339000001513D05122200123456789"
                    expect5A_Pdata = "5A085413339000001513"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
        
                if i == 3:#VISA #97----------------------------------------
                    target_patterns1 = [
                        'DF EF 5B 07 47 61 CC CC CC 01 00',
                        'DF EF 5D 12 47 61 CC CC CC 01 00 D2 01 2C CC CC CC CC CC CC CC CC',
                        '84 07 A0 00 00 00 03 10 10',]
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "571247617390010100D20121200012339900031F"
                    expect5A_Pdata = "5A0747617390010100"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
                
                if i == 4:#MasterCard MC21----------------------------------------
                    target_patterns1 = [
                        'DF EF 5B 08 54 13 CC CC CC CC 00 10',
                        'DF EF 5D 11 54 13 CC CC CC CC 00 10 D1 41 2C CC',
                        '84 07 A0 00 00 00 04 10 10',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57 11 54 13 33 00 89 60 00 10 D1 41 22 01"
                    expect5A_Pdata = "5A 08 54 13 33 00 89 60 00 10"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
                
                if i == 5:#AMEX XP8 #86----------------------------------------
                    target_patterns1 = [
                        'DF EF 5D 13 37 42 CC CC CC C0 00 1D 14 10 CC C',
                        'DF EF 5B 08 37 42 CC CC CC C0 00 1F',
                        '84',
                        'A0 00 00 00 25 01',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57 13 37 42 45 45 54 00 00 1D 14 10"
                    expect5A_Pdata = "5A 08 37 42 45 45 54 00 00 1F"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
                
                if i == 6:#JCB #136----------------------------------------
                    target_patterns1 = [
                        'DF EF 5B',
                        'DF EF 5D',
                        '84 07 A0 00 00 00 65 10 10',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57"
                    expect5A_Pdata = "5A 08"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
                
                if i == 7:#CUP #69----------------------------------------
                    target_patterns1 = [
                        'DF EF 5D 13 62 28 CC CC CC CC 11 17 D2 01 2C CC',
                        'DF EF 5B 08 62 28 CC CC CC CC 11 17',
                        '84 10 A0 00 00 03 33 01 01 01 01 01 01 01 01 01 01 01',
                        'DF EC 18',
                        'DF EF 57']
                    if all(pattern in strCardData for pattern in target_patterns1):
                        DL.SetWindowText("GREEN", "Mask tags PASS")
                    else:
                        DL.SetWindowText("red", "Mask tags FAIL")
                        DL.fails=DL.fails+1
                
                    expect57_Pdata = "57 13 62 28 00 01 00 00 11 17 D2 01 21 20"
                    expect5A_Pdata = "5A 08 62 28 00 01 00 00 11 17"
                    tracks = [
                        (expect57_Pdata, dec57, "Decrypt 57"),
                        (expect5A_Pdata, dec5A, "Decrypt 5A"),]
                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
        except Exception as e:
            # 找出出錯的行號 (例外在本腳本中最後經過的那一行)
            tb = sys.exc_info()[2]
            while tb.tb_next is not None:
                tb = tb.tb_next
            err_line = tb.tb_lineno
            card_len = len(strCardData) if strCardData else 0
            DL.SetWindowText("red", "[" + current_card + "] 處理卡片資料時出錯 (腳本第 " + str(err_line) + " 行)：" + str(e))
            DL.SetWindowText("red", "    可能是感應錯卡、感應不完整，或讀卡機設定和本測試不符，請重新感應一次確認")
            DL.SetWindowText("red", "    收到的資料長度：" + str(card_len) + "，內容：" + str(strCardData))
            DL.fails += 1
            card_note = "處理卡片資料時出錯 (第 " + str(err_line) + " 行：" + str(e) + ")，請確認感應對卡、感應完整、讀卡機設定正確"

        # 這張卡只要有任何一項失敗，就記進總結
        if DL.fails > fails_before:
            msg = "[" + current_card + "] FAIL " + str(DL.fails - fails_before) + " 項"
            if card_note:
                msg += "：" + card_note
            fail_log.append(msg)
else:
    DL.fails=DL.fails+1
    fail_log.append("[Setup] QuickChip mode / Ping reader FAIL")
#-----------------------------------------------------------------Change to default

#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	fail_detail = ""
	if fail_log:
		fail_detail = "\r\n Failed cards:\r\n  " + "\r\n  ".join(fail_log)
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails) + fail_detail)
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )