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

# Items of the summary at the end, in test order. An item without a result was not run
ITEMS = [
	"Get DUKPT DEK Attribution based on KeySlot (C7-A3)",
	"Set MSR Secure Parameters (C7-38)",
	"First Response Control (0x63) = enable",
	"Poll on Demand",
	"60-16 Contact Set ICS Identification (02)",
	"60-03 Contact Set Application Data (VISA)",
	"60-06 Contact Set Terminal Data",
	"60-0A Contact Set CA Public Key",
	"DF7D = 02 (NEO2)",
	"60-10 Activate Transaction (swipe card)",
	"Track 1 Clear data",
	"Track 2 Clear data",
	"Track 3 Clear data",
	"Tag DFEE23",
	"Tag DFEE25",
	"Tag 9F39",
	"Tag FFEE01",
	"Tag DFEE26",
	"60-13 Contact Retrieve Transaction Result",
]
results = {}

# Check project has LCD or not
readertype = DL.ShowMessageBox("", "Does the project has LCD?", 0)
if readertype == 1:
	DL.SetWindowText("Green", "*** The project has LCD ***")
else:
	DL.SetWindowText("Green", "*** The project has NO LCD ***")

# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 06 00 00 00 00 00 00")
	results["Get DUKPT DEK Attribution based on KeySlot (C7-A3)"] = bool(RetOfStep and Result)

# Set MSR Secure Parameters (C7-38)
if (Result):
	RetOfStep = DL.SendCommand('Set MSR Secure Parameters (C7-38)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 00")		
	results["Set MSR Secure Parameters (C7-38)"] = bool(RetOfStep and Result)

# First Response Control (0x63) = enable
if (Result):
	RetOfStep = DL.SendCommand('First Response Control (0x63) = enable')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")			
	results["First Response Control (0x63) = enable"] = bool(RetOfStep and Result)
		
# Poll on demand		
if (Result):
	RetOfStep = DL.SendCommand('Poll on Demand')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("01 00 00 00")
	results["Poll on Demand"] = bool(RetOfStep and Result)

# CT config		
if (Result):
	RetOfStep = DL.SendCommand('60-16 Contact Set ICS Identification (02)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("60 00 00 00")	
	results["60-16 Contact Set ICS Identification (02)"] = bool(RetOfStep and Result)
if (Result):
	RetOfStep = DL.SendCommand('60-03 Contact Set Application Data (VISA)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("60 00 00 00")	
	results["60-03 Contact Set Application Data (VISA)"] = bool(RetOfStep and Result)
if (Result):
	RetOfStep = DL.SendCommand('60-06 Contact Set Terminal Data')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("60 00 00 00")	
	results["60-06 Contact Set Terminal Data"] = bool(RetOfStep and Result)
if (Result):
	RetOfStep = DL.SendCommand('60-0A Contact Set CA Public Key')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("60 00 00 00")
	results["60-0A Contact Set CA Public Key"] = bool(RetOfStep and Result)
if (Result):
	RetOfStep = DL.SendCommand('DF7D = 02 (NEO2)')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")
	results["DF7D = 02 (NEO2)"] = bool(RetOfStep and Result)
		
# cmd 60-10, fallback to MSR, swipe card
if (Result):
	if readertype == 1:
		RetOfStep = DL.SendCommand('Activate Transaction_w LCD')
	if readertype == 0:
		RetOfStep = DL.SendCommand('Activate Transaction_w/o LCD')
	results["60-10 Activate Transaction (swipe card)"] = False   # set again below when the card data is received
	if (RetOfStep):
		Result = DL.Check_RXResponse("60 63 00 00")
		if (Result):
			if readertype == 1:
				Result = DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00')
				if (Result):
					Result = DL.Check_StringAB(DL.Get_RXResponse(1), 'E8 DF EE 25')
					sResult=DL.Get_RXResponse(1)
			if readertype == 0:   
				rx = 4
				Result = DL.Check_StringAB(DL.Get_RXResponse(rx), '56 69 56 4F 74 65 63 68 32 00 60 00')
				if (Result):
					Result = DL.Check_StringAB(DL.Get_RXResponse(rx), 'E8 DF EE 25')
					sResult=DL.Get_RXResponse(rx)
			results["60-10 Activate Transaction (swipe card)"] = bool(Result)
			if (Result):	
				if sResult!=None and sResult!="":
					sResult=sResult.replace(" ","")
					CardData=DL.GetTLV(sResult,"DFEE23")
					Track1_CardData = Track2_CardData = Track3_CardData = ""
					bresult = False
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
								TRK1DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK1)
								TRK1DecryptData = TRK1DecryptData[0:((objectMSR[0].msr_track1Length)*2)]
							if len(TRK2)> 0:
								DL.SetWindowText("blue", "Track 2:")
								TRK2DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK2)
								TRK2DecryptData = TRK2DecryptData[0:((objectMSR[0].msr_track2Length)*2)]
							if len(TRK3) > 0:
								DL.SetWindowText("blue", "Track 3:")
								TRK3DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK3)
								TRK3DecryptData = TRK3DecryptData[0:((objectMSR[0].msr_track3Length)*2)]

						TR1cleardata = "%TRACK17676760707077676760707077676760707077676760707077676760707077676760707?C"
						TR2cleardata = ";2121212121767676070707767676762121212?0"
						TR3cleardata = ";33333333337676760707077676763333333333767676070707767676333333333376767607070776767633333333337676760707?2"
						TagDFEE25 = DL.GetTLV(sResult,"DFEE25")
						Tag9F39 = DL.GetTLV(sResult,"9F39")
						TagFFEE01 = DL.GetTLV(sResult,"FFEE01")
						TagDFEE26 = DL.GetTLV(sResult,"DFEE26")

						# Verify Mask (or clear) track data
						results["Track 1 Clear data"] = (TR1cleardata == Track1_CardData)
						if results["Track 1 Clear data"]: 
							DL.SetWindowText("Blue", "Track 1 Clear data: PASS")
						else:
							DL.SetWindowText("Red", "Track 1 Clear data: FAIL")
						results["Track 2 Clear data"] = (TR2cleardata == Track2_CardData)
						if results["Track 2 Clear data"]: 
							DL.SetWindowText("Blue", "Track 2 Clear data: PASS")
						else:
							DL.SetWindowText("Red", "Track 2 Clear data: FAIL")
						results["Track 3 Clear data"] = (TR3cleardata == Track3_CardData)
						if results["Track 3 Clear data"]: 
							DL.SetWindowText("Blue", "Track 3 Clear data: PASS")
						else:
							DL.SetWindowText("Red", "Track 3 Clear data: FAIL")
									
						# Verify specific tags
						Result = DL.Check_StringAB(CardData, '83 3F 4F 28 6B 87 00')
						results["Tag DFEE23"] = bool(Result)
						if Result == False:
							DL.SetWindowText("Red", "Tag DFEE23: FAIL")
							
						results["Tag DFEE25"] = (TagDFEE25 == "0011")
						if not results["Tag DFEE25"]: 
							DL.SetWindowText("Red", "Tag DFEE25: FAIL")
						results["Tag 9F39"] = (Tag9F39 == "90")
						if not results["Tag 9F39"]: 
							DL.SetWindowText("Red", "Tag 9F39: FAIL")
						results["Tag FFEE01"] = (TagFFEE01 == "DFEE30010C")
						if not results["Tag FFEE01"]: 
							DL.SetWindowText("Red", "Tag FFEE01: FAIL")
						results["Tag DFEE26"] = (TagDFEE26 == "E800")
						if not results["Tag DFEE26"]: 
							DL.SetWindowText("Red", "Tag DFEE26: FAIL")
				else:
					DL.SetWindowText("RED", "Parse Card Data Fail")							
					
# cmd 60-13
RetOfStep = DL.SendCommand('60-13 Contact Retrieve Transaction Result')
results["60-13 Contact Retrieve Transaction Result"] = False
if (RetOfStep):
	results["60-13 Contact Retrieve Transaction Result"] = bool(DL.Check_RXResponse("56 69 56 4F 74 65 63 68 32 00 60 00 ** E8 ** 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 00 9F 39 00"))

# ---------------- Summary ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Blue", "==================== SUMMARY: CR044-TDES ====================")
failed = []
for i, item in enumerate(ITEMS):
	if item not in results:
		status = "NOT RUN"
	elif results[item]:
		status = "PASS"
	else:
		status = "FAIL"
	if status != "PASS":
		failed.append(item + ": " + status)
	DL.SetWindowText({"PASS": "Green", "FAIL": "Red", "NOT RUN": "Orange"}[status], "%2d. %-52s %s" % (i + 1, item, status))
DL.SetWindowText("Blue", "Total: %d   PASS: %d   FAIL / NOT RUN: %d" % (len(ITEMS), len(ITEMS) - len(failed), len(failed)))

# An item that was not run also makes the test FAIL
DL.fails = max(DL.fails, len(failed))
if (0 < (DL.fails + DL.warnings)):
	msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
	if failed:
		msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(failed)
	DL.setText("RED", msg)
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
