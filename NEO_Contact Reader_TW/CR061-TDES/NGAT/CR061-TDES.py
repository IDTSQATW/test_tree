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

def checked(ok, step):
	# Count a failed reply, give its result back
	if ok == False:
		DL.fails=DL.fails+1
		DL.SetWindowText("Red", step + ": FAIL")
	return ok

# Objective: Tag FFEE1D can work if had been changed before

# Check data encryption TYPE is TDES	
if (Result):
	RetOfStep = DL.SendCommand('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("C7 00 00 06 00 00 00 00 00 00"), "Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
		
# Check reader is VP3350 or not
readermodel = DL.ShowMessageBox("", "Is this VP3350?", 0)
if readermodel == 1:
	DL.SetWindowText("Green", "*** This is VP3350 ***")
	RetOfStep = DL.SendCommand('0105 do not use LCD')
	if (RetOfStep):
		Result = checked(DL.Check_RXResponse("01 00 00 00"), "0105 do not use LCD")
else:
	DL.SetWindowText("Green", "*** non-VP3350 reader ***")		
    
readertype = DL.ShowMessageBox("", "Is this NSRED project?", 0)
		
# Poll on demand		
if (Result):
	RetOfStep = DL.SendCommand('Poll on Demand')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("01 00 00 00"), "Poll on Demand")

# Contact data: 60 60 = data not exist, then load it (60-10 itself would wait 120 s for a card)
NoData = False
if (Result):
	RetOfStep = DL.SendCommand('60-04 Contact Retrieve Terminal Data')
	if (RetOfStep) and "60600000" in str(DL.Get_RXResponse(0)).replace(" ", ""):
		NoData = True
	RetOfStep = DL.SendCommand('60-01 Contact Retrieve Application Data (VISA)')
	if (RetOfStep) and "60600000" in str(DL.Get_RXResponse(0)).replace(" ", ""):
		NoData = True
if (NoData):
	DL.SetWindowText("Blue", "*** The reader has no contact data, load it (LCD: 4C, no LCD: 2C) ***")
	if DL.ShowMessageBox("", "Does the reader have an LCD?\r\nOK = Yes (4C), Cancel = No (2C)", 0) == 1:
		ctData = ['60-16 Contact Set ICS Identification (04)', '60-06 Contact Set Terminal Data (4C)']
	else:
		ctData = ['60-16 Contact Set ICS Identification (02)', '60-06 Contact Set Terminal Data']
	for tid in ctData + ['60-03 Contact Set Application Data (VISA)', '60-0A Contact Set CA Public Key']:
		if (Result):
			DL.SendCommand(tid)
			Result = checked(DL.Check_RXResponse("60 00 00 00"), tid)

if (Result):
	for i in range(1, 3):
		if readermodel == 1: #VP3350
			if i == 1:
				if readertype == 1: #NSRED
					RetOfStep = DL.SendCommand('DFEE1D--02 02 21 0A 30 (NEO3)')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--02 02 21 0A 30 (NEO3)")
				if readertype == 0: #SRED
					RetOfStep = DL.SendCommand('DFEE1D--02 02 21 0A 30 (NEO3_SRED)')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--02 02 21 0A 30 (NEO3_SRED)")
			if i == 2:
				if readertype == 1: #NSRED
					RetOfStep = DL.SendCommand('DFEE1D--06 04 7E 0F 31 (NEO3)')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--06 04 7E 0F 31 (NEO3)")
				if readertype == 0: #SRED
					RetOfStep = DL.SendCommand('DFEE1D--06 04 7E 0F 31 (NEO3_SRED)')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--06 04 7E 0F 31 (NEO3_SRED)")
		if readermodel == 0: #non-VP3350
			if i == 1:
				RetOfStep = DL.SendCommand('DFEE1D--02 02 21 0A 30 (NEO3_SRED)')
				if (RetOfStep):
					Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--02 02 21 0A 30 (NEO3_SRED)")
			if i == 2:
				RetOfStep = DL.SendCommand('DFEE1D--06 04 7E 0F 31 (NEO3_SRED)')
				if (RetOfStep):
					Result = checked(DL.Check_RXResponse("C7 00 00 00"), "DFEE1D--06 04 7E 0F 31 (NEO3_SRED)")
				
		# cmd 60-10, insert card		
		if (Result):
			RetOfStep = DL.SendCommand('Activate Transaction')
			if (RetOfStep):
				Result = checked(DL.Check_RXResponse("60 63 00 00"), "Activate Transaction")
				alldata = DL.Get_RXResponse(1)
				CTresultcode = DL.GetTLV(alldata,"DFEE25")
				if (Result):
					Result = checked(DL.Check_StringAB(DL.Get_RXResponse(1), '56 69 56 4F 74 65 63 68 32 00 60 00'), "Activate Transaction")
					if (Result):
						ksn = DL.GetTLV(alldata,"DFEE12")	
						mask57 = DL.GetTLV(alldata,"57", 0)
						enc57 = DL.GetTLV(alldata,"57", 1)
						dec57 = DL.DecryptDLL(0,1, strKey, ksn, enc57)	
						mask5A = DL.GetTLV(alldata,"5A", 0)
						enc5A = DL.GetTLV(alldata,"5A", 1)
						dec5A = DL.DecryptDLL(0,1, strKey, ksn, enc5A)	
					
						# Tag 57
						if i == 1:
							Result = DL.Check_StringAB(mask57, '47 AA AA AA AA AA AA 10 DA AA AA AA AA AA AA AA AA')
						if i == 2:
							Result = DL.Check_StringAB(mask57, '47 61 73 FF FF FF 00 10 D2 01 2F FF FF FF FF FF FF')
							
						if Result == True and DL.Check_RXResponse(1, '57 A1 11'):
							DL.SetWindowText("blue", "Tag 57_Mask: PASS")
						else:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "Tag 57_Mask: FAIL")
						
						Result = DL.Check_StringAB(dec57, '57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89')
						if Result == True and DL.Check_RXResponse(1, '57 C1 18'):
							DL.SetWindowText("blue", "Tag 57_Enc: PASS")
						else:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "Tag 57_Enc: FAIL")

						# Tag 5A
						if i == 1:
							Result = DL.Check_StringAB(mask5A, '47 AA AA AA AA AA AA 10')
						if i == 2:
							Result = DL.Check_StringAB(mask5A, '47 61 73 FF FF FF 00 10')
							
						if Result == True and DL.Check_RXResponse(1, '5A A1 08'):
							DL.SetWindowText("blue", "Tag 5A_Mask: PASS")
						else:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "Tag 5A_Mask: FAIL")
						
						Result = DL.Check_StringAB(dec5A, '5A 08 47 61 73 90 01 01 00 10')
						if Result == True and DL.Check_RXResponse(1, '5A C1 10'):
							DL.SetWindowText("blue", "Tag 5A_Enc: PASS")
						else:
							DL.fails=DL.fails+1
							DL.SetWindowText("red", "Tag 5A_Enc: FAIL")
						
						# Tags 9F39/ FFEE01/ DFEE26
						if DL.GetTLV(alldata,"9F39").replace(" ", "") not in ("05", "07"): 
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag 9F39: FAIL")
						if DL.Check_RXResponse(1, "FFEE01 ** DFEE300101") == False: 
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag FFEE01: FAIL")				
						if DL.Check_RXResponse(1, "DFEE26 02 E000") == False: 
							DL.fails=DL.fails+1
							DL.SetWindowText("Red", "Tag DFEE26: FAIL")

				# cmd 60-11					
				if CTresultcode != "0010":
					checked(False, "Activate Transaction, tag DFEE25 is not 00 10")
				if  CTresultcode == "0010":
					RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-11 Contact Authenticate Transaction")
						alldata = DL.Get_RXResponse(1)
						CTresultcode = DL.GetTLV(alldata,"DFEE25")	
						if (Result):
							Result = checked(DL.Check_RXResponse(1, '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-11 Contact Authenticate Transaction")
							if (Result):
								# Tags 9F39/ FFEE01/ DFEE26
								if DL.GetTLV(alldata,"9F39").replace(" ", "") not in ("05", "07"): 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag 9F39: FAIL")
								if DL.Check_RXResponse(1, "FFEE01 ** DFEE300101") == False: 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag FFEE01: FAIL")				
								if DL.Check_RXResponse(1, "DFEE26 02 E000") == False: 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag DFEE26: FAIL")
							
				# cmd 60-12
				if CTresultcode != "0004":
					checked(False, "60-11 Contact Authenticate Transaction, tag DFEE25 is not 00 04")
				if  CTresultcode == "0004":
					RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-12 Contact Apply Host Response")
						alldata = DL.Get_RXResponse(1)
						CTresultcode = DL.GetTLV(alldata,"DFEE25")
						if (Result):
							Result = checked(DL.Check_RXResponse(1, '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-12 Contact Apply Host Response")
							if (Result):
								# Tags 9F39/ FFEE01/ DFEE26
								if DL.GetTLV(alldata,"9F39").replace(" ", "") not in ("05", "07"): 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag 9F39: FAIL")
								if DL.Check_RXResponse(1, "FFEE01 ** DFEE300101") == False: 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag FFEE01: FAIL")				
								if DL.Check_RXResponse(1, "DFEE26 02 E000") == False: 
									DL.fails=DL.fails+1
									DL.SetWindowText("Red", "Tag DFEE26: FAIL")

# Always restore the default mask, other scripts need it
RetOfStep = DL.SendCommand('DFEE1D--04 04 2A 0C 31 (default)')
if (RetOfStep):
	checked(DL.Check_RXResponse("C7 00 00 00"), 'DFEE1D--04 04 2A 0C 31 (default)')

if readermodel == 1:
	RetOfStep = DL.SendCommand('0105 default (VP3350)')
	if (RetOfStep):
		Result = checked(DL.Check_RXResponse("01 00 00 00"), "0105 default (VP3350)")
        
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )