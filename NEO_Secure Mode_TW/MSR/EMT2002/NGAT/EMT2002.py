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
strKey ='FEDCBA9876543210F1F1F1F1F1F1F1F1'

# Set the data encryption back to the default (AES DUKPT management, AES-128 data key)
def set_default_encryption():
	tid = 'C7-A2 AES DUKPT manage_AES-128, Data key both ways (default)'
	cmd = "C7 A2 01 00 01 02 00 00 00 00"
	try:
		if DL.SendCommand(tid) and DL.Check_RXResponse("C7 00 00 00"):
			time.sleep(1)
			return
	except Exception:
		pass
	# The reader may still be in a transaction: cancel it, then try once more
	try:
		DL.SendIOCommand("IDG", "05 01", 5000, 1)
		DL.SendIOCommand("IDG", cmd, 5000, 1)
		if DL.Check_RXResponse("C7 00 00 00"):
			time.sleep(1)
			return
	except Exception:
		pass
	DL.SetWindowText("red", "The reader is NOT back to the default encryption (AES DUKPT, AES-128), please send: " + cmd)

# The default encryption is always set at the end, also when the test fails or stops
try:
	# Encryption Type -- TransArmor AES
	if (Result):
		RetOfStep = DL.SendCommand('C7-A2 AES DUKPT manage_AES-128 with TransArmor AES, Data key both ways')
		time.sleep(1)
	
	# Check data encryption TYPE is AES	
	if (Result):
		RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("C7 00 00 06 01 05 00 00 00 00")
		if not (RetOfStep and Result):
			Result = False
			DL.fails=DL.fails+1
			DL.SetWindowText("red", "Get DUKPT DEK Attribution based on KeySlot (C7-A3): FAIL (expected C7 00 00 06 01 05 00 00 00 00), the reader has a different DUKPT key setting, set it first")
	if (Result):
	    RetOfStep = DL.SendCommand('DF7D = 02 (NEO2)')
	    if (RetOfStep):
	        Result = Result and DL.Check_RXResponse("04 00 00 00")
	    if not (RetOfStep and Result):
	        Result = False
	        DL.fails=DL.fails+1
	        DL.SetWindowText("red", "DF7D = 02 (NEO2): FAIL (expected 04 00 00 00)")

	# Check reader is VP3350 or not
	modeltype = DL.ShowMessageBox("", "Is this VP3350?", 0)
	if modeltype == 1:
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
		
	# Burst mode OFF		
	if (Result):
		RetOfStep = DL.SendCommand('Burst mode Off')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("04 00 00 00")	
		if not (RetOfStep and Result):
			Result = False
			DL.fails=DL.fails+1
			DL.SetWindowText("red", "Burst mode Off: FAIL (expected 04 00 00 00)")
		
	# Poll on Demand		
	if (Result):
		RetOfStep = DL.SendCommand('Poll on Demand')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("01 00")	
		if not (RetOfStep and Result):
			Result = False
			DL.fails=DL.fails+1
			DL.SetWindowText("red", "Poll on Demand: FAIL (expected 01 00)")

	# cmd 02-40, swipe Discover card
	if (Result):
		Result = DL.SendCommand('Activate Transaction')
		if (Result):
			Result = DL.Check_RXResponse("56 69 56 4F 74 65 63 68 32 00 02 00 ** EC DF EE 25 02 00 11 DF EE 23 ** 02 ** 80 4F 6A 00 00 A1 89 02 1A 00")
			sResult=DL.Get_RXResponse(0)
			if (Result):
				sResult=sResult.replace(" ","")
				CardData=DL.GetTLV(sResult,"DFEE23")
				if CardData!=None and CardData!='':
					objectMSR = DL.ParseCardData(CardData,Key)
					if objectMSR == True:     #Parse MSR data OK
						CardsChecked.append("1")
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
							TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
						if len(TRK2)> 0:
							TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
						if len(TRK3) > 0:
							TRK3DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK3)
								
						# Verify specific tags
						if DL.Check_RXResponse("9F39 01 90") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "Tag9F39: FAIL")	
						if DL.Check_RXResponse("FFEE01 ** DFEE30010C") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TagFFEE01: FAIL")	
						if DL.Check_RXResponse("DFEE26 02 EC07") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TagDFEE26: FAIL")	

						# Transaction result verification
						TR1maskdata = "%*6510********0026^CARD/IMAGE 03             ^1712****************?;6510********0026=1712****************?"
						TR1plaintextdata = "25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F"
									
						Result = DL.Check_StringAB(TR1maskdata, Track1_CardData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR1maskdata: FAIL")
						Result = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR1plaintextdata: FAIL")
			else:
				DL.fails=DL.fails+1

	if modeltype == 1:
		RetOfStep = DL.SendCommand('0105 default (VP3350)')
		if (RetOfStep):
			Result = DL.Check_RXResponse("01 00 00 00")
finally:
	set_default_encryption()

# Every card must be read and checked, or the test must not end as PASS
CardsExpected = 1
if len(CardsChecked) < CardsExpected:
	DL.fails=DL.fails+1
	DL.SetWindowText("red", "Only " + str(len(CardsChecked)) + " of " + str(CardsExpected) + " card test(s) checked: FAIL (cards checked: " + " ".join(CardsChecked) + ")")

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )