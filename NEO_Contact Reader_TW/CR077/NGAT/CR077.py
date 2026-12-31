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

def fail(text):
	DL.fails = DL.fails + 1
	DL.SetWindowText("Red", text)

def checked(ok, step):
	# Count a failed check, give its result back
	if ok == False:
		fail(step + ", reply: FAIL")
	return ok

# Objective: to verify JIRA#CS-3754, under auto poll, insert card first and then send CT transaction cmd

# Check project has LCD or not
lcdtype = DL.ShowMessageBox("", "Does the project has LCD?", 0)
if lcdtype == 1:
	DL.SetWindowText("Green", "*** The project has LCD ***")
else:
	DL.SetWindowText("Green", "*** The project has NO LCD ***")
	
# Check reader is VP3350 or not
modeltype = DL.ShowMessageBox("", "Is this VP3350?", 0)
if modeltype == 1:
	DL.SetWindowText("Green", "*** This is VP3350 ***")
	RetOfStep = DL.SendCommand('0105 do not use LCD')
	if (RetOfStep):
		Result = checked(DL.Check_RXResponse("01 00 00 00"), "0105 do not use LCD")
else:
	DL.SetWindowText("Green", "*** non-VP3350 reader ***")	

# Check data encryption TYPE is TDES	
if (Result):
	RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("C7 00 00 06 00 00 00 00 00 00"), "Get DUKPT DEK Attribution based on KeySlot (C7-A3)")

# First Response Control (0x63) = enable
if (Result):
	RetOfStep = DL.SendCommand('First Response Control (0x63) = enable')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("04 00 00 00"), "First Response Control (0x63) = enable")
		
# Auto Poll			
if (Result):
	RetOfStep = DL.SendCommand('Auto poll')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("01 00 00 00"), "Auto poll")

# CT config		
if (Result):
	RetOfStep = DL.SendCommand('60-16 Contact Set ICS Identification (02)')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("60 00 00 00"), "60-16 Contact Set ICS Identification (02)")
if (Result):
	RetOfStep = DL.SendCommand('60-03 Contact Set Application Data (VISA)')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("60 00 00 00"), "60-03 Contact Set Application Data (VISA)")
if (Result):
	RetOfStep = DL.SendCommand('60-06 Contact Set Terminal Data')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("60 00 00 00"), "60-06 Contact Set Terminal Data")
if (Result):
	RetOfStep = DL.SendCommand('60-0A Contact Set CA Public Key')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("60 00 00 00"), "60-0A Contact Set CA Public Key")
	
# cmd 02-40, insert card
if (Result):
	DL.ShowMessageBox('Notice','Please insert CT card (EMV Test Card V2 T=0) first then click OK', 0)
	time.sleep(1)	
	RetOfStep = DL.SendCommand('Activate Transaction_02-40 (CT ON)')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("02 63 00 00"), "Activate Transaction_02-40 (CT ON)")
		alldata = DL.Get_RXResponse(1)
		CTresultcode = DL.GetTLV(alldata,"DFEE25")
		if (Result):
			Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 02 00'), "Activate Transaction_02-40 (CT ON)")
			if (Result):
				ksn = DL.GetTLV(alldata,"DFEE12")	
		
				mask57 = DL.GetTLV(alldata,"57", 0)
				enc57 = DL.GetTLV(alldata,"57", 1)
				dec57 = DL.DecryptDLL(0,1, strKey, ksn, enc57)	
		
				mask5A = DL.GetTLV(alldata,"5A", 0)
				enc5A = DL.GetTLV(alldata,"5A", 1)
				dec5A = DL.DecryptDLL(0,1, strKey, ksn, enc5A)	
		
				Tag9F39 = DL.GetTLV(alldata,"9F39")
				TagFFEE01 = DL.GetTLV(alldata,"FFEE01")
				TagDFEE26 = DL.GetTLV(alldata,"DFEE26")
		
			# Tag 57
				Result = DL.Check_StringAB(mask57, '47 61 CC CC CC CC 00 10 D2 01 2C CC CC CC CC CC CC')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '57 A1 11'):
					DL.SetWindowText("blue", "Tag 57_Mask: PASS")
				else:
					fail("Tag 57_Mask: FAIL")
			
				Result = DL.Check_StringAB(dec57, '57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '57 C1 18'):
					DL.SetWindowText("blue", "Tag 57_Enc: PASS")
				else:
					fail("Tag 57_Enc: FAIL")

			# Tag 5A
				Result = DL.Check_StringAB(mask5A, '47 61 CC CC CC CC 00 10')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '5A A1 08'):
					DL.SetWindowText("blue", "Tag 5A_Mask: PASS")
				else:
					fail("Tag 5A_Mask: FAIL")
			
				Result = DL.Check_StringAB(dec5A, '5A 08 47 61 73 90 01 01 00 10')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '5A C1 10'):
					DL.SetWindowText("blue", "Tag 5A_Enc: PASS")
				else:
					fail("Tag 5A_Enc: FAIL")

		# cmd 60-11					
		if CTresultcode != "0010":
			fail("Activate Transaction_02-40 (CT ON), tag DFEE25 is not 00 10: FAIL")
		if  CTresultcode == "0010":
			RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction')
			if (RetOfStep):
				Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-11 Contact Authenticate Transaction")
				alldata = DL.Get_RXResponse(1)
				CTresultcode = DL.GetTLV(alldata,"DFEE25")	
				if (Result):
					Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-11 Contact Authenticate Transaction")
					
				# cmd 60-12
				if CTresultcode != "0004":
					fail("60-11 Contact Authenticate Transaction, tag DFEE25 is not 00 04: FAIL")
				if  CTresultcode == "0004":
					RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-12 Contact Apply Host Response")
						alldata = DL.Get_RXResponse(1)
						CTresultcode = DL.GetTLV(alldata,"DFEE25")
						if (Result):
							Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-12 Contact Apply Host Response")

	DL.ShowMessageBox('Notice','Please remove card then click OK', 0)
			
# cmd 60-10, insert card
if (Result):
	DL.ShowMessageBox('Notice','Please insert CT card (EMV Test Card V2 T=0) first then click OK', 0)
	time.sleep(1)
	RetOfStep = DL.SendCommand('Activate Transaction_60-10')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("60 63 00 00"), "Activate Transaction_60-10")
		alldata = DL.Get_RXResponse(1)
		CTresultcode = DL.GetTLV(alldata,"DFEE25")
		if (Result):
			Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "Activate Transaction_60-10")
			if (Result):
				ksn = DL.GetTLV(alldata,"DFEE12")	
		
				mask57 = DL.GetTLV(alldata,"57", 0)
				enc57 = DL.GetTLV(alldata,"57", 1)
				dec57 = DL.DecryptDLL(0,1, strKey, ksn, enc57)	
		
				mask5A = DL.GetTLV(alldata,"5A", 0)
				enc5A = DL.GetTLV(alldata,"5A", 1)
				dec5A = DL.DecryptDLL(0,1, strKey, ksn, enc5A)	
		
				Tag9F39 = DL.GetTLV(alldata,"9F39")
				TagFFEE01 = DL.GetTLV(alldata,"FFEE01")
				TagDFEE26 = DL.GetTLV(alldata,"DFEE26")
		
			# Tag 57
				Result = DL.Check_StringAB(mask57, '47 61 CC CC CC CC 00 10 D2 01 2C CC CC CC CC CC CC')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '57 A1 11'):
					DL.SetWindowText("blue", "Tag 57_Mask: PASS")
				else:
					fail("Tag 57_Mask: FAIL")
			
				Result = DL.Check_StringAB(dec57, '57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '57 C1 18'):
					DL.SetWindowText("blue", "Tag 57_Enc: PASS")
				else:
					fail("Tag 57_Enc: FAIL")

			# Tag 5A
				Result = DL.Check_StringAB(mask5A, '47 61 CC CC CC CC 00 10')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '5A A1 08'):
					DL.SetWindowText("blue", "Tag 5A_Mask: PASS")
				else:
					fail("Tag 5A_Mask: FAIL")
			
				Result = DL.Check_StringAB(dec5A, '5A 08 47 61 73 90 01 01 00 10')
				if Result == True and DL.Check_StringAB(DL.Get_RXResponse(1), '5A C1 10'):
					DL.SetWindowText("blue", "Tag 5A_Enc: PASS")
				else:
					fail("Tag 5A_Enc: FAIL")

		# cmd 60-11					
		if CTresultcode != "0010":
			fail("Activate Transaction_60-10, tag DFEE25 is not 00 10: FAIL")
		if  CTresultcode == "0010":
			Result = True
			RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction')
			if (RetOfStep):
				Result = Result and checked(DL.Check_RXResponse("60 63 00 00"), "60-11 Contact Authenticate Transaction")
				alldata = DL.Get_RXResponse(1)
				CTresultcode = DL.GetTLV(alldata,"DFEE25")	
				if (Result):
					Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-11 Contact Authenticate Transaction")
				
				# cmd 60-12
				if CTresultcode != "0004":
					fail("60-11 Contact Authenticate Transaction, tag DFEE25 is not 00 04: FAIL")
				if  CTresultcode == "0004":
					Result = True
					RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response')
					if (RetOfStep):
						Result = Result and checked(DL.Check_RXResponse("60 63 00 00"), "60-12 Contact Apply Host Response")
						alldata = DL.Get_RXResponse(1)
						CTresultcode = DL.GetTLV(alldata,"DFEE25")
						if (Result):
							Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-12 Contact Apply Host Response")
			
	DL.ShowMessageBox('Notice','Please remove card then click OK', 0)		

if modeltype == 1:
	RetOfStep = DL.SendCommand('0105 default (VP3350)')
	if (RetOfStep):
		Result = checked(DL.Check_RXResponse("01 00 00 00"), "0105 default (VP3350)")

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
