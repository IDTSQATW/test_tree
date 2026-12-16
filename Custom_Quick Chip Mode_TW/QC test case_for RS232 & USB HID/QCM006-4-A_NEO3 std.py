#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result = True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = 'FEDCBA9876543210F1F1F1F1F1F1F1F1'

#Objective: Encryption OFF, MSR test under Quick Chip Mode. (IDT/ VISA MSD/ AAMVA/ JIS 2/ ISO4909 3T)
#std: IDT / AAMVA / JIS 2 are output in clear (not masked, not encrypted); JIS 1 / VISA MSD / ISO 4909 same as usat
#Expected data refer to QC test case_for USB KB & BT KB\QCM006-4-A_NEO3 std

#-----------------------------------------------------------------
# # Check output interface
# interfacecheck1 = DL.ShowMessageBox("", "Current output interface = USB-HID?", 0)
# if interfacecheck1 == 1:
    # DL.SetWindowText("Green", "*** output interface = USB-HID ***")
    # # Output = USB-HID, Data Case Sensitivity = Default (Original from Card, upper/lower mixed)
    # DL.SetWindowText("black", "*** Data Case Sensitivity = Default (Original from Card, upper/lower mixed)")
    # DL.SendIOCommand("IDG", "04 00 DFEC4F 08 05 00 00 00 00 00 00 00", 3000, 1) 
    # DL.Check_RXResponse("04 00 00 00")	
# else:
    # interfacecheck2 = DL.ShowMessageBox("", "Current output interface = RS232?", 0)
    # if interfacecheck2 == 1:
        # DL.SetWindowText("Green", "*** output interface = RS232 ***")
        # # Output = RS232, Data Case Sensitivity = Default (Original from Card, upper/lower mixed)
        # DL.SetWindowText("black", "*** Data Case Sensitivity = Default (Original from Card, upper/lower mixed)")
        # DL.SendIOCommand("IDG", "04 00 DFEC4F 08 03 00 00 00 00 00 00 00", 3000, 1) 
        # DL.Check_RXResponse("04 00 00 00")	
    # else:
        # DL.fails=DL.fails+1
        # Result = False
    
# Poll on demand
if (Result):
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(5)
        
# DF7D = 02 (NEO2)
if (Result):
	DL.SetWindowText("black", "*** DF7D = 02 (NEO2)")
	DL.SendIOCommand("IDG", "04 00 DF EE 7D 01 02 ", 3000, 1) 
	DL.Check_RXResponse("04 00 00 00")	
    
# enable MSR only
if (Result):
	DL.SetWindowText("black", "*** DFEF37 = 01 = enable MSR only")
	DL.SendIOCommand("IDG", "04 00 DF EF 37 01 01", 3000, 1) 
	DL.Check_RXResponse("04 00 00 00")	
    
# Get Data Encryption (C7-37) = encryption ON
if (Result):
	DL.SetWindowText("black", "*** Get Data Encryption (C7-37)")
	DL.SendIOCommand("IDG", "C7 37", 3000, 1) 
	DL.Check_RXResponse("C7 00 00 01 03")
	time.sleep(0.5)

# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
	DL.Check_RXResponse("01 00 00 00")	
	time.sleep(6)
    
# 18-01 to let NGAT to reconnect
if (Result):
	DL.SetWindowText("black", "*** Ping the reader")
	DL.SendIOCommand("IDG", "1801", 3000, 1) 
	DL.Check_RXResponse("18 00 00 00")	
	time.sleep(0.2)
    
# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1) 
	Result = DL.Check_RXResponse("C7 00 00 06 01 02 00 00 00 00")
	time.sleep(0.5)
#-----------------------------------------------------------------
def msr_data_analysis(strCardData):
	global Key
	Track1_CardData = ""
	Track2_CardData = ""
	Track3_CardData = ""
	TRK1DecryptData = ""
	TRK2DecryptData = ""
	TRK3DecryptData = ""
	strCardData = strCardData[:41] + " 00" + strCardData[41:]     #add fake attribution to meet NGAT parse rule. (AT mode had no attribution data)
    
	if strCardData!=None and strCardData!="":
		strCardData=strCardData.replace(" ","")
		CardData=DL.GetTLV(strCardData,"DFEE23")
		DL.SetWindowText("red", CardData)
		if CardData!=None and CardData!='':
			objectMSR = DL.ParseCardData(CardData, Key)
			EncryptType = DL.Get_EncryptionKeyType_CardData()
			EncryptMode = DL.Get_EncryptionMode_CardData()
			if objectMSR!=None:
				DL.SetWindowText("blue", "Track 1:")
				Track1_CardData = DL.Get_TrackN_CardData(1)
				DL.SetWindowText("blue", "Track 2:")
				Track2_CardData = DL.Get_TrackN_CardData(2)
				DL.SetWindowText("blue", "Track 3:")
				Track3_CardData = DL.Get_TrackN_CardData(3)
				DL.SetWindowText("blue", "Track 1_Enc:")
				TRK1 = DL.Get_EncryptTrackN_CardData(1)
				DL.SetWindowText("blue", "Track 2_Enc:")
				TRK2 = DL.Get_EncryptTrackN_CardData(2)
				DL.SetWindowText("blue", "Track 3_Enc:")
				TRK3 = DL.Get_EncryptTrackN_CardData(3)
				DL.SetWindowText("blue", "KSN:")
				KSN=DL.Get_KSN_CardData()
				if len(TRK1)> 0:
					DL.SetWindowText("blue", "Track 1:")
					TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
				if len(TRK2)> 0:
					DL.SetWindowText("blue", "Track 2:")
					TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
				if len(TRK3) > 0:
					DL.SetWindowText("blue", "Track 3:")
					TRK3DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK3)
	return Track1_CardData, Track2_CardData, Track3_CardData, TRK1DecryptData, TRK2DecryptData, TRK3DecryptData
#-----------------------------------------------------------------
CARD_NAMES = ["IDT", "VISA MSD", "AAMVA", "JIS 1", "JIS 2", "ISO 4909 (3T)"]
current_card = ""
fail_log = []   # 收集有失敗的卡，最後在總結中顯示

if (Result):       
    DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, RS232 or USB")
    for i in range (1, 7):
        current_card = CARD_NAMES[i - 1]
        fails_before = DL.fails   # 用來計算這張卡失敗了幾項
        card_note = ""
        if i == 1:
            DL.ShowMessageBox("Notice", "Swipe IDT test card --> Click OK")
        if i == 2:
            DL.ShowMessageBox("Notice", "Swipe VISA MSD card --> Click OK")
        if i == 3:
            DL.ShowMessageBox("Notice", "Swipe AAMVA card --> Click OK")
        if i == 4:
            DL.ShowMessageBox("Notice", "Swipe JIS 1 card --> Click OK")
        if i == 5:
            DL.ShowMessageBox("Notice", "Swipe JIS 2 card --> Click OK")
        if i == 6:
            DL.ShowMessageBox("Notice", "Swipe ISO 4909 (3T) card --> Click OK")
            
        strCardData = ""
        try:
            strCardData = DL.GetResponse()
            if not strCardData:
                # 沒收到任何刷卡資料：不要繼續處理 (否則後面解析會出錯)
                DL.SetWindowText("red", "[" + current_card + "] 沒有收到刷卡資料，請確認：")
                DL.SetWindowText("red", "    1. 先刷卡，等讀卡機嗶聲後再按 OK；刷卡速度、方向要正確")
                DL.SetWindowText("red", "    2. 讀卡機只保留一條連線 (RS232 或 USB 擇一)，另一條要拔掉")
                DL.SetWindowText("red", "    3. 讀卡機與 PC 的連線正常 (COM port / USB HID 有連上)")
                DL.fails += 1
                card_note = "沒有收到刷卡資料，請確認刷卡完成 (嗶聲) 後才按 OK、只接一條連線 (RS232 或 USB)"
            else:
                DL.SetWindowText("blue", strCardData)

                target_patterns = [
                    '56 69 56 4F 74 65 63 68 32 00 02 00',
                    'DF EE 25 02 00 11', 
                    'DF EE 23',
                    '9F 39 01 90',
                    'FF EE 01 05 DF EE 30 01 0C',
                    'DF EE 26 02 EC 01',
                    '9F 02 06 00 00 00 00 04 44',
                    '9A 03',
                    '9F 21 03',]
                if all(pattern in strCardData for pattern in target_patterns):
                    DL.SetWindowText("GREEN", "Format PASS")
                else:
                    DL.SetWindowText("red", "Format FAIL")
                    DL.fails=DL.fails+1
            
                # call function: msr_data_analysis(strCardData)
                Track1_CardData, Track2_CardData, Track3_CardData, TRK1DecryptData, TRK2DecryptData, TRK3DecryptData = msr_data_analysis(strCardData)
            
                if i == 1:#IDT-----------------------------------------------------------
                    # std: IDT test card is output in clear (masked status 87, encrypted status 00)
                    target_patterns = [
                        '83 7F 4F 28 6B 87 00 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1

                    TR1cleardata = "%TRACK17676760707077676760707077676760707077676760707077676760707077676760707?C"
                    TR2cleardata = ";2121212121767676070707767676762121212?0"
                    TR3cleardata = ";33333333337676760707077676763333333333767676070707767676333333333376767607070776767633333333337676760707?2"

                    tracks = [
                        (TR1cleardata, Track1_CardData, "TR1cleardata"),
                        (TR2cleardata, Track2_CardData, "TR2cleardata"),
                        (TR3cleardata, Track3_CardData, "TR3cleardata"),
                    ]

                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")

                if i == 2:#VISA MSD-----------------------------------------------------------
                    target_patterns = [
                        '80 57 00 28 00 82 92 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1
            
                    TR2maskdata = ";4761********0010=2012****************?"
                    TR2plaintextdata = "3B343736313733393030313031303031303D32303132313230303031323333393930303033313F"

                    tracks = [
                        (TR2maskdata, Track2_CardData, "TR2maskdata"),
                        (TR2plaintextdata, TRK2DecryptData, "TR2plaintextdata"),
                    ]

                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
        
                if i == 3:#AAMVA-----------------------------------------------------------
                    # std: AAMVA card is output in clear (masked status 87, encrypted status 00)
                    target_patterns = [
                        '81 7F 30 23 52 87 00 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1

                    TR1cleardata = "%NYNEW YORK^LEE$BRUCE$JR^655 N. BERRY ST., #K^?R"
                    TR2cleardata = ";3555551111111111111=000919770303??"
                    TR3cleardata = "%##92821-00440AABBBBBBBBBBTTTTF507125BRWBLK0123456789                CCCCCCSSSSS?%"

                    tracks = [
                        (TR1cleardata, Track1_CardData, "TR1cleardata"),
                        (TR2cleardata, Track2_CardData, "TR2cleardata"),
                        (TR3cleardata, Track3_CardData, "TR3cleardata"),
                    ]

                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")

                if i == 4:#JIS 1-----------------------------------------------------------
                    target_patterns = [
                        '80 5F 48 28 00 A3 9B 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1
            
                    TR1maskdata = "a900*************************************************************0000"
                    TR2maskdata = ";4322********2833=1108****************?*"
                    TR1plaintextdata = "7F6139303030303030303231313131313233343536373839303132323232323333333333343434343435353535353636363636373737373738383838383939393939303030307F15"
                    TR2plaintextdata = "3B343332323036313030303837323833333D31313038323031383836343038323531303030303F3B"

                    tracks = [
                        (TR1maskdata, Track1_CardData, "TR1maskdata"),
                        (TR2maskdata, Track2_CardData, "TR2maskdata"),
                        (TR1plaintextdata, TRK1DecryptData, "TR1plaintextdata"),
                        (TR2plaintextdata, TRK2DecryptData, "TR2plaintextdata"),
                    ]

                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")
                    
                if i == 5:#JIS 2-----------------------------------------------------------
                    # std: JIS 2 card is output in clear (masked status 82, encrypted status 00)
                    target_patterns = [
                        '85 57 00 48 00 82 00 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1

                    TR2cleardata = ";123456789012345678901234567890123456789012345678901234567890123456789?"

                    tracks = [
                        (TR2cleardata, Track2_CardData, "TR2cleardata"),
                    ]

                    for mask, card, label in tracks:
                        if not DL.Check_StringAB(mask, card):
                            DL.fails += 1
                            DL.SetWindowText("red", label + ": FAIL")

                if i == 6:#ISO 4909 (3T)-----------------------------------------------------------
                    target_patterns = [
                        '80 7F 4D 27 69 87 BF 02 16 00',]

                    if all(pattern in strCardData for pattern in target_patterns):
                        DL.SetWindowText("GREEN", "Format PASS")
                    else:
                        DL.SetWindowText("red", "Format FAIL")
                        DL.fails=DL.fails+1
            
                    TR1maskdata = "%*4547********0000^LLIBRE ROBERT-GUILLERMO ^1102***************************?*"
                    TR2maskdata = ";4547********0000=1102***************?*"
                    TR3maskdata = ";**4547********0000=***********************************************************************************?*"
                    TR1plaintextdata = "2542343534373537303030313037303030305E4C4C4942524520524F424552542D4755494C4C45524D4F205E313130323130313030303030303034303030303030303330363030303030303F2E"
                    TR2plaintextdata = "3B343534373537303030313037303030303D313130323130313030303030333036303030303F38"
                    TR3plaintextdata = "3B3031343534373537303030313037303030303D37393738303030303030303030303030303030333031393031383034303230303031313032343D33303235303030313134313430313035383539383D3D313D30303030303032363030303030303030303030303F35"

                    tracks = [
                        (TR1maskdata, Track1_CardData, "TR1maskdata"),
                        (TR2maskdata, Track2_CardData, "TR2maskdata"),
                        (TR3maskdata, Track3_CardData, "TR3maskdata"),
                        (TR1plaintextdata, TRK1DecryptData, "TR1plaintextdata"),
                        (TR2plaintextdata, TRK2DecryptData, "TR2plaintextdata"),
                        (TR3plaintextdata, TRK3DecryptData, "TR3plaintextdata"),
                    ]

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
            DL.SetWindowText("red", "    可能是刷錯卡、刷卡不完整，或讀卡機設定和本測試不符，請重刷一次確認")
            DL.SetWindowText("red", "    收到的資料長度：" + str(card_len) + "，內容：" + str(strCardData))
            DL.fails += 1
            card_note = "處理卡片資料時出錯 (第 " + str(err_line) + " 行：" + str(e) + ")，請確認刷對卡、刷卡完整、讀卡機設定正確"

        # 這張卡只要有任何一項失敗，就記進總結
        if DL.fails > fails_before:
            msg = "[" + current_card + "] FAIL " + str(DL.fails - fails_before) + " 項"
            if card_note:
                msg += "：" + card_note
            fail_log.append(msg)
else:
    DL.fails=DL.fails+1
    fail_log.append("[Setup] Poll on demand / C7-A3 check FAIL")
#-----------------------------------------------------------------Change to default
# Poll on demand
if (Result):
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(5)
    
# Enable 3 interfaces
if (Result):
	DL.SetWindowText("black", "*** Enable All interfaces")
	DL.SendIOCommand("IDG", "04 00 DF EF 37 01 03", 3000, 1)     #VP6328 only can enable CL +MSR
	time.sleep(0.2)    
	DL.SendIOCommand("IDG", "04 00 DF EF 37 01 07", 3000, 1)     #VP6328 can not accept this cmd 
	time.sleep(0.2) 
    
# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
	DL.Check_RXResponse("01 00 00 00")	
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	fail_detail = ""
	if fail_log:
		fail_detail = "\r\n Failed cards:\r\n  " + "\r\n  ".join(fail_log)
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails) + fail_detail)
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )