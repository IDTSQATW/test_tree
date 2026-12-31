#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

# Check project has LCD or not
lcdtype = DL.ShowMessageBox("", "Does the project has LCD?", 0)
if lcdtype == 1:
	DL.SetWindowText("Green", "*** The project has LCD ***")
else:
	DL.SetWindowText("Green", "*** The project has NO LCD ***")

def fail(text):
	DL.fails = DL.fails + 1
	DL.SetWindowText("red", text)

def same(expected, actual):
	# Empty data is a failure
	if actual == None or actual == "":
		return False
	return DL.Check_StringAB(expected, actual)

# Set the data encryption back to the default (TDES DUKPT management, TDES data key)
def set_default_encryption():
	tid = 'C7-A2 TDES DUKPT manage_TDES, data key (defautl)'
	cmd = "C7 A2 01 00 00 00 00 00 00 00"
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
	DL.SetWindowText("red", "The reader is NOT back to the default encryption (TDES), please send: " + cmd)

# The default encryption is always set at the end, also when the test fails or stops
try:
	# Encryption Type -- TransArmor TDES
	if (Result):
		RetOfStep = DL.SendCommand('C7-A2 TDES DUKPT manage_TransArmor TDES, data key')
		time.sleep(1)

	# Check data encryption TYPE is TDES
	if (Result):
		RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("C7 00 00 06 00 02 00 00 00 00")
		else:
			Result = False

	# Poll on demand
	if (Result):
		RetOfStep = DL.SendCommand('Poll on Demand')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("01 00 00 00")
		else:
			Result = False

	# Contact data: 60 60 = data not exist, then load it (60-10 itself would wait for a card)
	NoData = False
	if (Result):
		for tid in ['60-04 Contact Retrieve Terminal Data', '60-01 Contact Retrieve Application Data (VISA)']:
			if DL.SendCommand(tid) and "60600000" in str(DL.Get_RXResponse(0)).replace(" ", ""):
				NoData = True
	if (NoData):
		DL.SetWindowText("Blue", "*** The reader has no contact data, load it (LCD: 4C, no LCD: 2C) ***")
		if lcdtype == 1:
			ctData = ['60-16 Contact Set ICS Identification (04)', '60-06 Contact Set Terminal Data (4C)']
		else:
			ctData = ['60-16 Contact Set ICS Identification (02)', '60-06 Contact Set Terminal Data']
		for tid in ctData + ['60-03 Contact Set Application Data (VISA)', '60-0A Contact Set CA Public Key']:
			if (Result):
				Result = bool(DL.SendCommand(tid)) and DL.Check_RXResponse("60 00 00 00")
				if Result == False:
					DL.SetWindowText("red", tid + ": FAIL")

	# cmd 60-10, swipe card
	if (Result):
		if lcdtype == 1:
			RetOfStep = DL.SendCommand('Activate Transaction_w/ LCD')
		if lcdtype == 0:
			RetOfStep = DL.SendCommand('Activate Transaction_w/o LCD')
		if (RetOfStep):
			if DL.Check_RXResponse("60 63 00 00") == False:
				fail("60-10, first response 60 63: FAIL")
			if lcdtype == 1:
				rx = 1
			if lcdtype == 0:
				rx = 4
			alldata = DL.Get_RXResponse(rx)
			if alldata!=None and alldata!="":
				alldata=alldata.replace(" ","")
				CardData=DL.GetTLV(alldata,"DFEE23")
				if CardData!=None and CardData!='':
					objectMSR = DL.ParseCardData(CardData,Key)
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
						TRK1DecryptData = ""
						TRK2DecryptData = ""
						TRK3DecryptData = ""
						if len(TRK1)> 0:
							DL.SetWindowText("blue", "Track 1:")
							TRK1DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK1)
						if len(TRK2)> 0:
							DL.SetWindowText("blue", "Track 2:")
							TRK2DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK2)
						if len(TRK3) > 0:
							DL.SetWindowText("blue", "Track 3:")
							TRK3DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK3)

						# Track 1
						TR1maskdata = "%*4547********0000^LLIBRE ROBERT-GUILLERMO ^1102***************************?;4547********0000=1102***************?"
						TR1plaintextdata = "25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F"

						Result = same(TR1maskdata, Track1_CardData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR1maskdata: FAIL")
						Result = same(TR1plaintextdata, TRK1DecryptData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR1plaintextdata: FAIL")

						TR3maskdata = ";**4547********0000=***********************************************************************************?"
						TR3plaintextdata = "3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F"

						Result = same(TR3maskdata, Track3_CardData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR3maskdata: FAIL")
						Result = same(TR3plaintextdata, TRK3DecryptData)
						if Result != True:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "TR3plaintextdata: FAIL")
						# Tags DFEE25/ 9F39/ FFEE01/ DFEE26
						if DL.Check_RXResponse(rx, "DFEE25 02 0011") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag DFEE25: FAIL")

						if DL.Check_RXResponse(rx, "9F39 01 90") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag 9F39: FAIL")

						if DL.Check_RXResponse(rx, "FFEE01 ** DFEE30010C") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag FFEE01: FAIL")
						if DL.Check_RXResponse(rx, "DFEE26 02 EC06") == False:
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag DFEE26: FAIL")
					else:
						fail("Card data (DFEE23) can not be parsed: FAIL")
				else:
					fail("No card data (DFEE23) in the 60-10 reply: FAIL")
			else:
				fail("No card data reply for 60-10: FAIL")
		else:
			fail("60-10 Activate Transaction: FAIL")
	else:
		fail("Encryption type, Poll on Demand or contact data: FAIL")
except Exception as e:
	fail("Script error: " + str(e))
finally:
	set_default_encryption()

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )