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

# Objective: to verify case SDK: V2CA0250300v4.1a (during testing, LCD will display msg 'call your bank' & PAN)

# Check project has LCD or not
lcdtype = DL.ShowMessageBox("", "Does the project has LCD?", 0)
if lcdtype == 1:
	DL.SetWindowText("Green", "*** The project has LCD ***")
else:
	DL.SetWindowText("Green", "*** The project has NO LCD ***")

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
		
# Poll on demand		
if (Result):
	RetOfStep = DL.SendCommand('Poll on Demand')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("01 00 00 00"), "Poll on Demand")
		
# 04-00 set date = 20200105
if (Result):
	RetOfStep = DL.SendCommand('04-00 set date = 20200105')
	if (RetOfStep):
		Result = Result and checked(DL.Check_RXResponse("04 00 00 00"), "04-00 set date = 20200105")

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
		
# cmd 60-10, insert card
if (Result):
	if lcdtype == 1:
		RetOfStep = DL.SendCommand('Activate Transaction_w LCD')
	if lcdtype == 0:
		RetOfStep = DL.SendCommand('Activate Transaction_w/o LCD')	
	if (RetOfStep):
		Result = checked(DL.Check_RXResponse("60 63 00 00"), "Activate Transaction")
		if lcdtype == 1:
			alldata = DL.Get_RXResponse(1)
		if lcdtype == 0:
			alldata = DL.Get_RXResponse(5)	
		CTresultcode = DL.GetTLV(alldata,"DFEE25")
		if (Result):
			checked(DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 60 00'), "Activate Transaction")

		# cmd 60-11					
		if CTresultcode != "0010":
			fail("Activate Transaction, tag DFEE25 is not 00 10: FAIL")
		if  CTresultcode == "0010":
			if lcdtype == 1:
				RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction_w LCD')
			if lcdtype == 0:
				RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction_w/o LCD')
			if (RetOfStep):
				Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-11 Contact Authenticate Transaction")
				if lcdtype == 1:
					alldata = DL.Get_RXResponse(1)
				if lcdtype == 0:
					alldata = DL.Get_RXResponse(2)
				CTresultcode = DL.GetTLV(alldata,"DFEE25")	
				if (Result):
					checked(DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 60 00'), "60-11 Contact Authenticate Transaction")
				
				# cmd 60-12
				if CTresultcode != "0004":
					fail("60-11 Contact Authenticate Transaction, tag DFEE25 is not 00 04: FAIL")
				if  CTresultcode == "0004":
					if lcdtype == 1:
						RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response_w LCD')
					if lcdtype == 0:
						RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response_w/o LCD')
					if (RetOfStep):
						Result = checked(DL.Check_RXResponse("60 63 00 00"), "60-12 Contact Apply Host Response")
						if (Result):
							if lcdtype == 1:
								lcdcheck = DL.ShowMessageBox('Notice','Does LCD display msg "CALL YOUR BANK" & correct mask PAN?', 0)
							if lcdtype == 0:
								lcdcheck = DL.Check_RXResponse(1, "56 69 56 4F 74 65 63 68 32 00 61 01 ** 04 1C")
								if lcdcheck == 1:
									lcdcheck = DL.Check_RXResponse(2, "56 69 56 4F 74 65 63 68 32 00 61 01 ** 12 00 01 34 37 36 31 2A 2A 2A 2A 2A 2A 2A 2A 30 30 31 30 1C")
							if lcdcheck != 1:
									fail("LCD msg: FAIL")
							else:
								if lcdtype == 1:
									alldata = DL.Get_RXResponse(1)
								if lcdtype == 0:	
									RetOfStep = DL.SendCommand('LCD confirmed, OK')
									alldata = DL.Get_RXResponse(2)
								CTresultcode = DL.GetTLV(alldata,"DFEE25")
								if (RetOfStep):
									Result = DL.Check_StringAB(CTresultcode, '00 02')
									if Result != True:
										fail("cmd 60-12, tag DFEE25 value: FAIL")
									if lcdtype == 1:
										lcdcheck = DL.ShowMessageBox('Notice','Does LCD display msg "APPROVED"?', 0)
									if lcdtype == 0:
										lcdcheck = DL.Check_RXResponse(1, "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 ** 03 00 ** 03 1C 02 00 **")
									if lcdcheck != 1:
										fail("LCD msg: FAIL")

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
