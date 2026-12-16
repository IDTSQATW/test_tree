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

#Objective: Encryption ON, MSR test under Quick Chip Mode. (IDT/ VISA MSD/ AAMVA/ JIS 2/ ISO4909 3T)

# Poll on demand
if (Result):
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(12)
    
# Set DF7D = 02 (NEO2)
if (Result):
	DL.SetWindowText("black", "*** Set DF7D = 02 (NEO2)")
	DL.SendIOCommand("IDG", "04 00 DF EE 7D 01 02", 3000, 1) 
	DL.Check_RXResponse("04 00 00 00")	

# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
	DL.Check_RXResponse("01 00 00 00")	
	time.sleep(10)
    
# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1) 
	Result = DL.Check_RXResponse("C7 00 00 06 01 02 00 00 00 00")
	time.sleep(0.5)
#-----------------------------------------------------------------
def format_msr_rawdata(card_data):
    # 1. 切除尾端韌體資訊 (DFEF57...)，只保留到結束符 '03'
    fw_tag_idx = card_data.find('DFEF57')
    clean_data = card_data[:fw_tag_idx] if fw_tag_idx != -1 else card_data

    # 2. 自動定位明文遮罩區段 (從第 26 碼到最後一個 '?*' 結尾)
    mask_start = 26
    mask_end = clean_data.rfind('?*') + 2

    # 3. 將明文區段由 ASCII 轉為 HEX，並轉大寫
    hex_tracks = DL.stringToHexString(clean_data[mask_start:mask_end])
    rawdata = (clean_data[:mask_start] + hex_tracks + clean_data[mask_end:]).upper()

    # 4. 安全計算長度並轉為 4 碼小端序 (Little-Endian) Hex
    payload_bytes = (len(rawdata) - 12) // 2
    hex_len = "{:04X}".format(payload_bytes)
    little_endian_len = hex_len[2:] + hex_len[:2]
    rawdata = rawdata[:2] + little_endian_len + rawdata[6:]

    # 5. 使用負數切片動態計算並回填 LRC 與 Checksum
    payload_body = rawdata[6:-6]
    lrc = DL.GetLRC(payload_body)
    checksum = DL.GetSUM(payload_body)
    
    return rawdata[:-6] + lrc + checksum + rawdata[-2:]
    
CARD_NAMES = ["IDT", "AAMVA", "JIS 1", "JIS 2", "VISA MSD", "ISO 4909 (3T)"]
current_card = ""
fail_log = []   # 收集所有失敗項目，最後在總結中顯示

def verify_data(source_data, expected_substring, label):
    if expected_substring and (expected_substring in source_data):
        DL.SetWindowText("blue", label + " PASS")
    else:
        DL.SetWindowText("red", label + " FAIL")
        DL.fails += 1
        fail_log.append("[" + current_card + "] " + label + " FAIL")

if (Result):       
    DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, USB or Bluetooth")
    for i in range (1, 7):
        current_card = CARD_NAMES[i - 1]
        if i == 1:
            DL.SetWindowText("black", "*** Swipe IDT test card")
        if i == 2:
            DL.SetWindowText("black", "*** Swipe AAMVA card")
        if i == 3:
            DL.SetWindowText("black", "*** Swipe JIS 1 card")
        if i == 4:
            DL.SetWindowText("black", "*** Swipe JIS 2 card")
        if i == 5:
            DL.SetWindowText("black", "*** Swipe VISA MSD card")
        if i == 6:
            DL.SetWindowText("black", "*** Swipe ISO 4909 (3T) card")
            
        strCardData = ""
        try:
            strCardData = DL.ReadKeyBoardCardData(60000)   #Catch output data

            # 沒收到任何刷卡資料：不要繼續處理 (否則會在 GetLRC 出現「索引在陣列的界限之外」)
            if not strCardData:
                DL.SetWindowText("red", "[" + current_card + "] 沒有收到刷卡資料 (60 秒內讀卡機沒有送出任何資料)，請確認：")
                DL.SetWindowText("red", "    1. 有在 60 秒內刷卡，且刷卡速度、方向正確")
                DL.SetWindowText("red", "    2. 讀卡機只保留一條連線 (USB 或藍牙擇一)，另一條要拔掉/斷開")
                DL.SetWindowText("red", "    3. 讀卡機是鍵盤輸出模式 (USB KB / BT KB)，且藍牙已配對連線")
                DL.SetWindowText("red", "    4. 刷卡時沒有切換到其他視窗")
                DL.fails += 1
                fail_log.append("[" + current_card + "] 沒有收到刷卡資料：請確認有刷卡、只接一條連線 (USB 或藍牙)、讀卡機為鍵盤輸出模式")
                continue

            rawdata = format_msr_rawdata(strCardData)   #data reorganization
        
            if i == 1:#IDT
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK1 = DL.Get_EncryptTrackN_CardData(1)
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK3 = DL.Get_EncryptTrackN_CardData(3)
                TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                TRK3DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK3)
                
                test_cases = [
                    (strCardData, '837F4F286B82BF021600', 'MSR format'),
                    (strCardData, ';2121*****************************1212?*', 'Mask2 data'),
                    ('25545241434B31373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373F4300', TRK1DecryptData, 'TRK1DecryptData'),
                    ('3B323132313231323132313736373637363037303730373736373637363736323132313231323F300000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                    ('3B33333333333333333333373637363736303730373037373637363736333333333333333333333736373637363037303730373736373637363333333333333333333337363736373630373037303737363736373633333333333333333333373637363736303730373F320000000000', TRK3DecryptData, 'TRK3DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
        
            if i == 2:#AAMVA
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK1 = DL.Get_EncryptTrackN_CardData(1)
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK3 = DL.Get_EncryptTrackN_CardData(3)
                TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                TRK3DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK3)
                
                test_cases = [
                    (strCardData, '817F30235282BF021600', 'MSR format'),
                    (strCardData, ';3555************************0303?*', 'Mask2 data'),
                    ('254E594E455720594F524B5E4C4545244252554345244A525E363535204E2E2042455252592053542E2C20234B5E3F52', TRK1DecryptData, 'TRK1DecryptData'),
                    ('3B333535353535313131313131313131313131313D3030303931393737303330333F3F00000000000000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                    ('25232339323832312D30303434304141424242424242424242425454545446353037313235425257424C4B303132333435363738392020202020202020202020202020202043434343434353535353533F250000000000000000000000000000', TRK3DecryptData, 'TRK3DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
        
            if i == 3:#JIS 1
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK1 = DL.Get_EncryptTrackN_CardData(1)
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
            
                test_cases = [
                    (strCardData, '805F482800A39B021600', 'MSR format'),
                    (strCardData, ';a900*************************************************************0000?', 'Mask1 data'),
                    (strCardData, ';4322********2833=1108****************?*', 'Mask2 data'),
                    ('7F6139303030303030303231313131313233343536373839303132323232323333333333343434343435353535353636363636373737373738383838383939393939303030307F150000000000000000', TRK1DecryptData, 'TRK1DecryptData'),
                    ('3B343332323036313030303837323833333D31313038323031383836343038323531303030303F3B0000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
        
            if i == 4:#JIS 2
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                
                test_cases = [
                    (strCardData, '85570048008292021600', 'MSR format'),
                    (strCardData, ';1234*************************************************************6789?*', 'Mask2 data'),
                    ('7F3132333435363738393031323334353637383930313233343536373839303132333435363738393031323334353637383930313233343536373839303132333435363738397F4E0000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
            
            if i == 5:#VISA MSD
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                
                test_cases = [
                    (strCardData, '80570028008292021600', 'MSR format'),
                    (strCardData, ';4761********0010=2012****************?', 'Mask2 data'),
                    ('3B343736313733393030313031303031303D32303132313230303031323333393930303033313F320000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
                
            if i == 6:#ISO 4909 (3T)
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK1 = DL.Get_EncryptTrackN_CardData(1)
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK3 = DL.Get_EncryptTrackN_CardData(3)
                TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                TRK3DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK3)
                           
                test_cases = [
                    (strCardData, '807F4D276987BF021600', 'MSR format'),
                    (strCardData, '%*4547********0000^LLIBRE ROBERT-GUILLERMO ^1102***************************?*', 'Mask1 data'),
                    (strCardData, ';4547********0000=1102***************?*', 'Mask2 data'),
                    (strCardData, ';**4547********0000=***********************************************************************************?*', 'Mask3 data'),
                    ('2542343534373537303030313037303030305E4C4C4942524520524F424552542D4755494C4C45524D4F205E313130323130313030303030303034303030303030303330363030303030303F2E000000', TRK1DecryptData, 'TRK1DecryptData'),
                    ('3B343534373537303030313037303030303D313130323130313030303030333036303030303F38000000000000000000', TRK2DecryptData, 'TRK2DecryptData'),
                    ('3B3031343534373537303030313037303030303D37393738303030303030303030303030303030333031393031383034303230303031313032343D33303235303030313134313430313035383539383D3D313D30303030303032363030303030303030303030303F3500000000000000', TRK3DecryptData, 'TRK3DecryptData'),
                ]
                for target_data, expected_val, test_name in test_cases:
                    verify_data(target_data, expected_val, test_name)
        except Exception as e:
            # 讀卡逾時、資料格式錯誤等例外：記成這張卡失敗，繼續測下一張
            # 找出出錯的行號 (例外在本腳本中最後經過的那一行)
            tb = sys.exc_info()[2]
            while tb.tb_next is not None:
                tb = tb.tb_next
            err_line = tb.tb_lineno
            card_len = len(strCardData) if strCardData else 0
            DL.SetWindowText("red", "[" + current_card + "] 處理卡片資料時出錯 (腳本第 " + str(err_line) + " 行)：" + str(e))
            DL.SetWindowText("red", "    可能是刷錯卡、刷卡不完整，或讀卡機的加密/遮罩設定和本測試不符，請重刷一次確認")
            DL.SetWindowText("red", "    收到的資料長度：" + str(card_len) + "，內容：" + str(strCardData))
            DL.fails += 1
            fail_log.append("[" + current_card + "] 處理卡片資料時出錯 (第 " + str(err_line) + " 行：" + str(e) + ")，資料長度 " + str(card_len) + "：請確認刷對卡、刷卡完整、讀卡機設定正確")
else:
    DL.fails=DL.fails+1
    fail_log.append("[Setup] Poll on demand / C7-A3 check FAIL")

DL.ShowMessageBox("Connection check", "Reader connect w/ PC via USB cable and then click OK", 0)
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	fail_detail = ""
	if fail_log:
		fail_detail = "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails) + fail_detail)
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )