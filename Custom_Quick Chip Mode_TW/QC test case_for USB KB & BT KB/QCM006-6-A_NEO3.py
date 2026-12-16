#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey=''
PAN=''
strKey ='FEDCBA9876543210F1F1F1F1F1F1F1F1'

# Objective: Encryption ON, CL test under Quick Chip Mode. (Discover/ VISA MSD/ VISA qVSDC (EMV)/ MasterCard (MSD)/ MChip (EMV)/ INTERAC)

# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1) 
	Result = DL.Check_RXResponse("C7 00 00 06 01 02 00 00 00 00")
	time.sleep(0.5)
#-----------------------------------------------------------------
CARD_NAMES = ["Discover #84", "INTERAC", "VISA #97", "MasterCard MC21", "AMEX XP8 #86", "JCB EMV", "CUP #69"]
current_card = ""
fail_log = []   # 收集有失敗的卡，最後在總結中顯示

if (Result):       
    for i in range (1, 8):
        current_card = CARD_NAMES[i - 1]
        fails_before = DL.fails   # 用來計算這張卡失敗了幾項
        card_note = ""
        DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, USB or Bluetooth")
        if i == 1:
            DL.SetWindowText("black", "*** Tap Discover #84 card")
        if i == 2:
            DL.SetWindowText("black", "*** Tap INTERAC card")
        if i == 3:
            DL.SetWindowText("black", "*** Tap VISA #97 card")
        if i == 4:
            DL.SetWindowText("black", "*** Tap MasterCard MC21 card")
        if i == 5:
            DL.SetWindowText("black", "*** Tap AMEX XP8 #86 card")
        if i == 6:
            DL.SetWindowText("black", "*** Tap JCB EMV card")
        if i == 7:
            DL.SetWindowText("black", "*** Tap CUP #69 card")
            
        strCardData = ""
        try:
            strCardData = DL.ReadKeyBoardCardData(60000)
            if not strCardData:
                # 沒收到任何感應資料：不要繼續處理 (否則後面解析會出錯)
                DL.SetWindowText("red", "[" + current_card + "] 沒有收到感應資料 (60 秒內讀卡機沒有送出任何資料)，請確認：")
                DL.SetWindowText("red", "    1. 有在 60 秒內把卡片靠近感應區，並停留到感應完成")
                DL.SetWindowText("red", "    2. 讀卡機只保留一條連線 (USB 或藍牙擇一)，另一條要拔掉/斷開")
                DL.SetWindowText("red", "    3. 讀卡機是鍵盤輸出模式 (USB KB / BT KB)，且藍牙已配對連線")
                DL.SetWindowText("red", "    4. 感應時沒有切換到其他視窗")
                DL.fails += 1
                card_note = "沒有收到感應資料，請確認有感應卡片、只接一條連線 (USB 或藍牙)、讀卡機為鍵盤輸出模式"
            else:
                ksn = DL.GetTLV(strCardData, "DFEE12")
        
                if i == 1:#Discover #84--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B083607CCCCCCC0001F')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A08360705000000001F'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D123607CCCCCCC0001D4912CCCCCCCCCCCCCCCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '5712360705000000001D49121010000332112301'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
        
                if i == 2:#INTERAC--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B085413CCCCCCCC1513')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A085413339000001513'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D115413CCCCCCCC1513D0512CCCCCCCCCCCCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '57115413339000001513D05122200123456789'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
        
                if i == 3:#VISA #97 card--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B074761CCCCCC0100')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A0747617390010100'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D124761CCCCCC0100D2012CCCCCCCCCCCCCCCCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    Result = DL.Check_StringAB(dec57, '571247617390010100D20121200012339900031F')
                    if Result == True:
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
        
                if i == 4:#MasterCard MC21--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B085413CCCCCCCC0010')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A085413330089600010'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D115413CCCCCCCC0010D1412CCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '57115413330089600010D1412201'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
            
                if i == 5:#AMEX XP8#86--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B083742CCCCCCC0001F')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A08374245455400001F'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D133742CCCCCCC0001D1410CCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '5713374245455400001D1410'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
            
                if i == 6:#JCBO-48250--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B08')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A08'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D13')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '5713'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
            
                if i == 7:#CUP#69--------------------------------------------------------------
                    # Check mask 5A = DFEF5B
                    if(-1 != strCardData.find('DFEF5B086228CCCCCCCC1117')):
                        DL.SetWindowText("blue", "DFEF5B PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5B FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 5A
                    enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                    dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                    if DL.Check_StringAB(dec5A, '5A086228000100001117'):
                        DL.SetWindowText("blue", "5A PASS")
                    else:
                        DL.SetWindowText("red", "5A FAIL")
                        DL.fails=DL.fails+1
                    # Check mask 57 = DFEF5D
                    if(-1 != strCardData.find('DFEF5D136228CCCCCCCC1117D2012CCC')):
                        DL.SetWindowText("blue", "DFEF5D PASS")
                    else:
                        DL.SetWindowText("red", "DFEF5D FAIL")
                        DL.fails=DL.fails+1
                    # Check enc 57
                    enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                    dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                    if DL.Check_StringAB(dec57, '57136228000100001117D2012120'):
                        DL.SetWindowText("blue", "57 PASS")
                    else:
                        DL.SetWindowText("red", "57 FAIL")
                        DL.fails=DL.fails+1
            
                # Check 9F39
                if(-1 != strCardData.find('9F390107')):
                    DL.SetWindowText("blue", "9F39 PASS")
                else:
                    DL.SetWindowText("red", "9F39 FAIL")
                    DL.fails=DL.fails+1
                # Check DFEE26
                if(-1 != strCardData.find('DFEE2602E501')):
                    DL.SetWindowText("blue", "DFEE26 PASS")
                else:
                    DL.SetWindowText("red", "DFEE26 FAIL")
                    DL.fails=DL.fails+1

                # Check DFEF57/ DFEC18
                if i != 6:
                    if(-1 != strCardData.find('DFEC18')):
                        DL.SetWindowText("blue", "DFEC18 PASS")
                    else:
                        DL.SetWindowText("red", "DFEC18 FAIL")
                        DL.fails=DL.fails+1
                    if(-1 != strCardData.find('DFEF57')):
                        DL.SetWindowText("blue", "DFEF57 PASS")
                    else:
                        DL.SetWindowText("red", "DFEF57 FAIL")
                        DL.fails=DL.fails+1
        except Exception as e:
            # 找出出錯的行號 (例外在本腳本中最後經過的那一行)
            tb = sys.exc_info()[2]
            while tb.tb_next is not None:
                tb = tb.tb_next
            err_line = tb.tb_lineno
            card_len = len(strCardData) if strCardData else 0
            DL.SetWindowText("red", "[" + current_card + "] 處理卡片資料時出錯 (腳本第 " + str(err_line) + " 行)：" + str(e))
            DL.SetWindowText("red", "    可能是感應錯卡、感應不完整，或讀卡機的加密/遮罩設定和本測試不符，請重新感應一次確認")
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
    fail_log.append("[Setup] C7-A3 check FAIL")
    
DL.ShowMessageBox("Connection check", "Reader connect w/ PC via USB cable and then click OK", 0)
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	fail_detail = ""
	if fail_log:
		fail_detail = "\r\n Failed cards:\r\n  " + "\r\n  ".join(fail_log)
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails) + fail_detail)
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )