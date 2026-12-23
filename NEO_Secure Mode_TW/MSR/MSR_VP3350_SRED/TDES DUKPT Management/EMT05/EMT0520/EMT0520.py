#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True
CardsChecked = []

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

# Check reader is VP3350 or not
lcdtype = DL.ShowMessageBox("", "Is this VP3350?", 0)
if lcdtype == 1:
	DL.SetWindowText("Green", "*** This is VP3350 ***")
	RetOfStep = DL.SendCommand('0105 do not use LCD')
	if (RetOfStep):
		Result = DL.Check_RXResponse("01 00 00 00")
	if not (RetOfStep and Result):
		Result = False
		DL.fails=DL.fails+1
		DL.SetWindowText("red", "0105 do not use LCD: FAIL (expected 01 00 00 00)")
else:
	DL.SetWindowText("Green", "*** non-VP3350 reader ***")

# Set DFec60, mask/ truncate mode selection = 3	
if (Result):
    RetOfStep = DL.SendCommand('Set DFec60, mask/ truncate mode selection = 3')
if (RetOfStep):
    Result = Result and DL.Check_RXResponse("C7 00")
if not (RetOfStep and Result):
    Result = False
    DL.fails=DL.fails+1
    DL.SetWindowText("red", "Set DFec60, mask/ truncate mode selection = 3: FAIL (expected C7 00)")

# Check data encryption TYPE is TDES	
if (Result):
	RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 06 00 00 00 00 00 00")
	if not (RetOfStep and Result):
		Result = False
		DL.fails=DL.fails+1
		DL.SetWindowText("red", "Get DUKPT DEK Attribution based on KeySlot (C7-A3): FAIL (expected C7 00 00 06 00 00 00 00 00 00), the reader has a different DUKPT key setting, set it first")
if (Result):
    RetOfStep = DL.SendCommand('DF7D = 02 (NEO2)')
    if (RetOfStep):
        Result = Result and DL.Check_RXResponse("04 00 00 00")
    if not (RetOfStep and Result):
        Result = False
        DL.fails=DL.fails+1
        DL.SetWindowText("red", "DF7D = 02 (NEO2): FAIL (expected 04 00 00 00)")
		
# DFEE1D--02 04 2A 0C 31
if (Result):
	RetOfStep = DL.SendCommand('DFEE1D--02 04 2A 0C 31')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 00")
	if not (RetOfStep and Result):
		Result = False
		DL.fails=DL.fails+1
		DL.SetWindowText("red", "DFEE1D--02 04 2A 0C 31: FAIL (expected C7 00 00 00)")
		
# Burst mode OFF		
if (Result):
	RetOfStep = DL.SendCommand('Burst mode Off')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")	
	if not (RetOfStep and Result):
		Result = False
		DL.fails=DL.fails+1
		DL.SetWindowText("red", "Burst mode Off: FAIL (expected 04 00 00 00)")

# cmd 02-40, swipe Discover card
if (Result):
	for j in range (1, 2):
		if j == 1:
			RetOfStep = DL.SendCommand('Poll on Demand')
			if (RetOfStep):
				Result = DL.Check_RXResponse("01 00 00 00")
			if not (RetOfStep and Result):
				Result = False
				DL.fails=DL.fails+1
				DL.SetWindowText("red", "Poll on Demand: FAIL (expected 01 00 00 00)")
		if j == 2:
			RetOfStep = DL.SendCommand('Auto Poll')
			if (RetOfStep):
				Result = DL.Check_RXResponse("01 00 00 00")		
			if not (RetOfStep and Result):
				Result = False
				DL.fails=DL.fails+1
				DL.SetWindowText("red", "Auto Poll: FAIL (expected 01 00 00 00)")
		if (Result):
			for i in range (2, 3):
				if j == 1:
					if i == 2:
						RetOfStep = DL.SendCommand('Activate Transaction -- Discover')
				if j == 2:
					if i == 2:
						RetOfStep = DL.SendCommand('Get Transaction Result -- Discover')
				if (RetOfStep):		
					if j == 1:
						if i == 2:
							Result = DL.Check_RXResponse("56 69 56 4F 74 65 63 68 32 00 02 00 ** E8 DF EE 25 02 00 11 DF EE 23 ** 02 ** 80 1F 44 28 00 A3 9B")
					if j == 2:
						Result = DL.Check_StringAB(DL.Get_RXResponse(1),"56 69 56 4F 74 65 63 68 32 00 03 00")
						if (Result):
							Result = DL.Check_StringAB(DL.Get_RXResponse(1),"E8 DF EE 25 02 00 11 DF EE 23")
							if (Result):
								if i == 2:
									Result = DL.Check_StringAB(DL.Get_RXResponse(1),"80 1F 44 28 00 A3 9B")
					if j == 1:
						sResult=DL.Get_RXResponse(0)
					if j == 2:
						sResult=DL.Get_RXResponse(1)
						
					if Result == True and sResult!=None and sResult!="":
						sResult=sResult.replace(" ","")
						CardData=DL.GetTLV(sResult,"DFEE23")
						bresult = False
						if CardData!=None and CardData!='':
							objectMSR = DL.ParseCardData(CardData, Key)
							EncryptType = DL.Get_EncryptionKeyType_CardData()
							EncryptMode = DL.Get_EncryptionMode_CardData()
							if objectMSR!=None:
								CardsChecked.append(str(i))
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
									TRK1DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK1)
								if len(TRK2)> 0:
									DL.SetWindowText("blue", "Track 2:")
									TRK2DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK2)
								if len(TRK3) > 0:
									DL.SetWindowText("blue", "Track 3:")
									TRK3DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK3)
							
								Tag9F39 = DL.GetTLV(sResult,"9F39")
								TagFFEE01 = DL.GetTLV(sResult,"FFEE01")
								TagDFEE26 = DL.GetTLV(sResult,"DFEE26")
								
								# Verify specific tags
								Result = DL.Check_StringAB(Tag9F39, '90')
								if Result != True:
									DL.SetWindowText("red", "Tag9F39: FAIL")
									DL.fails=DL.fails+1
								Result = DL.Check_StringAB(TagFFEE01, 'DFEE30010C')
								if Result != True:
									DL.SetWindowText("red", "TagFFEE01: FAIL")	
									DL.fails=DL.fails+1
								Result = DL.Check_StringAB(TagDFEE26, 'E800')
								if Result != True:
									DL.SetWindowText("red", "TagDFEE26: FAIL")	
									DL.fails=DL.fails+1
								
								# Discover	
								if i == 2:
									# Transaction result verification
									TR1maskdata = "%*65**********0026^CARD/IMAGE 03             ^1712****************?*"
									TR2maskdata = ";65**********0026=1712****************?*"
									TR1plaintextdata = "2542363531303030303030303030303032365E434152442F494D414745203033202020202020202020202020205E31373132323031313030303032313030303030303F25"
									TR2plaintextdata = "3B363531303030303030303030303032363D31373132323031313030303032313030303030303F3B"
									
									Result = DL.Check_StringAB(TR1maskdata, Track1_CardData)
									if Result != True:
										DL.SetWindowText("red", "TR1maskdata: FAIL")
										DL.fails=DL.fails+1

									Result = DL.Check_StringAB(TR2maskdata, Track2_CardData)
									if Result != True:
										DL.SetWindowText("red", "TR2maskdata: FAIL")
										DL.fails=DL.fails+1

									Result = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
									if Result != True:
										DL.SetWindowText("red", "TR1plaintextdata: FAIL")
										DL.fails=DL.fails+1
										
									Result = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
									if Result != True:
										DL.SetWindowText("red", "TR2plaintextdata: FAIL")
										DL.fails=DL.fails+1
					else:
						DL.fails=DL.fails+1
else:
	DL.fails=DL.fails+1
            
if lcdtype == 1:
	RetOfStep = DL.SendCommand('0105 default (VP3350)')
	if (RetOfStep):
		Result = DL.Check_RXResponse("01 00 00 00")
        
# Reset to default
RetOfStep = DL.SendCommand('Reset to default')
time.sleep(0.8)
if (RetOfStep):
    DL.Check_RXResponse("04 00 00 00")
        
# Set DFec60, mask/ truncate mode selection = default
RetOfStep = DL.SendCommand('Set DFec60, mask/ truncate mode selection = default')
if (RetOfStep):
    DL.Check_RXResponse("C7 00 00 00")
        
# Every card must be read and checked, or the test must not end as PASS
CardsExpected = 1
if len(CardsChecked) < CardsExpected:
	DL.fails=DL.fails+1
	DL.SetWindowText("red", "Only " + str(len(CardsChecked)) + " of " + str(CardsExpected) + " card test(s) checked: FAIL (cards checked: " + " ".join(CardsChecked) + ")")

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )