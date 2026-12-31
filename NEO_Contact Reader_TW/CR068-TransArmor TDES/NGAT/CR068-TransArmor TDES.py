#!/usr/bin/env python
# -*- coding: utf-8 -*-
import re
import sys
import time
RetOfStep = True
Result = True
rxcounter = False
Finished = False		# True = the 60-12 result was received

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

def poll(ms):
	# Read one frame that arrives without a new command, "" = nothing
	try:
		reply = DL.GetResponse(ms)
	except Exception:
		reply = ""
	reply = " ".join(re.findall("..", "".join(str(reply or "").upper().split())))
	if reply != "":
		DL.SetWindowText("Black", "RX: " + reply)
	return reply

def drain():
	# Late 61-01 display messages must not be taken as the reply of the next command
	for i in range(20):
		if poll(50) == "":
			break

def ask_c7(cmd):
	# Send a C7 command, give its own reply back (other frames are skipped)
	drain()
	try:
		DL.SendIOCommand("IDG", cmd, 2000, 1)
		reply = str(DL.Get_RXResponse(0) or "")
	except Exception:
		reply = ""
	end = time.time() + 1
	while "56 69 56 4F 74 65 63 68 32 00 C7" not in reply and time.time() < end:
		reply = poll(100)
	return reply

# Set the data encryption back to the default (TDES DUKPT management, TDES data key) and read it back
def set_default_encryption():
	cmd = "C7 A2 01 00 00 00 00 00 00 00"
	for i in range(2):
		if i == 1:
			# The reader may still be in a transaction: cancel it, then try once more
			try:
				DL.SendIOCommand("IDG", "05 01", 5000, 1)
			except Exception:
				pass
			time.sleep(1)
		ask_c7(cmd)
		time.sleep(1)
		if "C7 00 00 06 00 00 00 00 00 00" in ask_c7("C7 A3 01 00"):
			DL.SetWindowText("Green", "The reader is back to the default encryption (TDES)")
			return
	DL.fails=DL.fails+1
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
		
	# Poll on demand		
	if (Result):
		RetOfStep = DL.SendCommand('Poll on Demand')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("01 00 00 00")

	# CT config		
	if (Result):
		RetOfStep = DL.SendCommand('60-16 Contact Set ICS Identification (02)')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("60 00 00 00")	
	if (Result):
		RetOfStep = DL.SendCommand('60-03 Contact Set Application Data (VISA)')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("60 00 00 00")	
	if (Result):
		RetOfStep = DL.SendCommand('60-06 Contact Set Terminal Data')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("60 00 00 00")	
	if (Result):
		RetOfStep = DL.SendCommand('60-0A Contact Set CA Public Key')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("60 00 00 00")	
	if (Result):
		RetOfStep = DL.SendCommand('DFED59 = 00 (Send First Response 0x63)')
		if (RetOfStep):
			Result = Result and DL.Check_RXResponse("04 00 00 00")			
		
	# cmd 60-10, insert card
	if (Result):
		if lcdtype == 1:
			RetOfStep = DL.SendCommand('Activate Transaction_w LCD')
		if lcdtype == 0:
			RetOfStep = DL.SendCommand('Activate Transaction_w/o LCD')	
		if (RetOfStep):
			Result = DL.Check_RXResponse("60 63 00 00")
			if lcdtype == 1:
				alldata = DL.Get_RXResponse(3)
				rxcounter = DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 61 01')
				if rxcounter == True:
					DL.SendIOCommand("IDG", "05 01", 5000, 1)
					DL.SendCommand('Activate Transaction (w/ 61-01)')
					Result = DL.Check_RXResponse("60 63 00 00")
					alldata = DL.Get_RXResponse(4)
				else:
					DL.SetWindowText("blue", "Notice: check string fail is normal")
			if lcdtype == 0:
				alldata = DL.Get_RXResponse(6)	
			CTresultcode = DL.GetTLV(alldata,"DFEE25")
			if (Result):
				Result = DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 60 00')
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
					if Result == True and DL.Check_StringAB(alldata, '57 A1 11'):
						DL.SetWindowText("blue", "Tag 57_Mask: PASS")
					else:
						DL.fails=DL.fails+1
						DL.SetWindowText("red", "Tag 57_Mask: FAIL")
			
					Result = DL.Check_StringAB(dec57, '3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F')
					if Result == True and DL.Check_StringAB(alldata, '57 C1 28'):
						DL.SetWindowText("blue", "Tag 57_Enc: PASS")
					else:
						DL.fails=DL.fails+1
						DL.SetWindowText("red", "Tag 57_Enc: FAIL")

				# Tag 5A
					Result = DL.Check_StringAB(mask5A, '47 61 CC CC CC CC 00 10')
					if Result == True and DL.Check_StringAB(alldata, '5A A1 08'):
						DL.SetWindowText("blue", "Tag 5A_Mask: PASS")
					else:
						DL.fails=DL.fails+1
						DL.SetWindowText("red", "Tag 5A_Mask: FAIL")
			
					Result = DL.Check_StringAB(dec5A, '34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30')
					if Result == True and DL.Check_StringAB(alldata, '5A C1 10'):
						DL.SetWindowText("blue", "Tag 5A_Enc: PASS")
					else:
						DL.fails=DL.fails+1
						DL.SetWindowText("red", "Tag 5A_Enc: FAIL")
			
				# Tags 9F39/ FFEE01/ DFEE26
					if Tag9F39 != "05": 
						DL.fails=DL.fails+1
						DL.SetWindowText("Red", "Tag 9F39: FAIL")
		
					if TagFFEE01 != "DFEE300101": 
						DL.fails=DL.fails+1
						DL.SetWindowText("Red", "Tag FFEE01: FAIL")
		
					if TagDFEE26 != "E406": 
						DL.fails=DL.fails+1
						DL.SetWindowText("Red", "Tag DFEE26: FAIL")

			# cmd 60-11					
			if  CTresultcode == "0010":
				Result = True
				if lcdtype == 1:
					RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction_w LCD')
				if lcdtype == 0:
					RetOfStep = DL.SendCommand('60-11 Contact Authenticate Transaction_w/o LCD')
				if (RetOfStep):
					Result = Result and DL.Check_RXResponse("60 63 00 00")
					if lcdtype == 1:
						alldata = DL.Get_RXResponse(1)
					if lcdtype == 0:
						alldata = DL.Get_RXResponse(2)
					CTresultcode = DL.GetTLV(alldata,"DFEE25")	
					if (Result):
						Result = DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 60 00')
						if (Result):
							ksn = DL.GetTLV(alldata,"DFEE12")	
						
							Tag9F39 = DL.GetTLV(alldata,"9F39")
							TagFFEE01 = DL.GetTLV(alldata,"FFEE01")
							TagDFEE26 = DL.GetTLV(alldata,"DFEE26")
					
							# Tags 9F39/ FFEE01/ DFEE26
							if Tag9F39 != "05": 
								DL.fails=DL.fails+1
								DL.SetWindowText("Red", "Tag 9F39: FAIL")
				
							if TagFFEE01 != "DFEE300101": 
								DL.fails=DL.fails+1
								DL.SetWindowText("Red", "Tag FFEE01: FAIL")
				
							if TagDFEE26 != "E406": 
								DL.fails=DL.fails+1
								DL.SetWindowText("Red", "Tag DFEE26: FAIL")
						
					# cmd 60-12
					if  CTresultcode == "0004":
						Result = True
						if lcdtype == 1:
							RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response_w LCD')
						if lcdtype == 0:
							RetOfStep = DL.SendCommand('60-12 Contact Apply Host Response_w/o LCD')					
						if (RetOfStep):
							Result = Result and DL.Check_RXResponse("60 63 00 00")
							if lcdtype == 1:
								alldata = DL.Get_RXResponse(1)
							if lcdtype == 0:
								alldata = DL.Get_RXResponse(2)						
							CTresultcode = DL.GetTLV(alldata,"DFEE25")
							if (Result):
								Result = DL.Check_StringAB(alldata, '56 69 56 4F 74 65 63 68 32 00 60 00')
								if (Result):
									Finished = True
									ksn = DL.GetTLV(alldata,"DFEE12")
								
									Tag9F39 = DL.GetTLV(alldata,"9F39")
									TagFFEE01 = DL.GetTLV(alldata,"FFEE01")
									TagDFEE26 = DL.GetTLV(alldata,"DFEE26")
												
									# Tags 9F39/ FFEE01/ DFEE26
									if Tag9F39 != "05": 
										DL.fails=DL.fails+1
										DL.SetWindowText("Red", "Tag 9F39: FAIL")
						
									if TagFFEE01 != "DFEE300101": 
										DL.fails=DL.fails+1
										DL.SetWindowText("Red", "Tag FFEE01: FAIL")
						
									if TagDFEE26 != "E406": 
										DL.fails=DL.fails+1
										DL.SetWindowText("Red", "Tag DFEE26: FAIL")
	else:
		DL.fails=DL.fails+1
	if Finished == False and DL.fails == 0:
		DL.fails=DL.fails+1
		DL.SetWindowText("Red", "The transaction (60-10, 60-11, 60-12) is not completed: FAIL")
except Exception as e:
	DL.fails=DL.fails+1
	DL.SetWindowText("Red", "Script error: " + str(e))
finally:
	set_default_encryption()

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )