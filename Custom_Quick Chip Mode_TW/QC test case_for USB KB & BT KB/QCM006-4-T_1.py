#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result = True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'
KSN='629949012C0004600001'

def must(step, expect):
	# Check the response; if it is not as expected, show why and stop the test
	ok = DL.Check_RXResponse(expect)
	if not ok:
		DL.SetWindowText("red", "*** FAIL: " + step + " -- expected RX: " + expect + " -> test stopped")
		DL.fails = DL.fails + 1
	return ok

#Objective: Encryption ON, MSR test under Quick Chip Mode. (IDT/ VISA MSD/ AAMVA/ JIS 2/ ISO4909 3T)
#Output interface: USB-KB (card data is read with DL.ReadKeyBoardCardData)

#-----------------------------------------------------------------
# Check Salt Key exists (81-0D, Key Name Index 0x51 Salt Key, slot 0)
# DFEC11 (Salted HMAC Token, 32 bytes) is mandatory, and it is only output when the Salt Key exists.
# No Salt Key -> the test FAILS at once and nothing else is run.
DL.SetWindowText("black", "*** Check Salt Key exists (81-0D)")
DL.SendIOCommand("IDG", "81 0D 51 00 00", 3000, 1)
saltkey = False
rsp = DL.Get_RXResponse(0)
if rsp != None:
	rsp = str(rsp).replace(" ", "").upper()
	if rsp.find("5669564F7465636832008100") >= 0 or rsp.startswith("8100"):   # 81 response, status 00 (OK)
		saltkey = True
if saltkey:
	DL.SetWindowText("Green", "*** Salt Key exists")
else:
	DL.SetWindowText("red", "*** Salt Key does not exist -> DFEC11 cannot be output, test stopped")
	DL.fails = DL.fails + 1
	Result = False
time.sleep(0.2)

# Poll on demand
if (Result):
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1)
	Result = must("Poll on demand", "01 00 00 00")
	time.sleep(12)

# DF7D = 02 (NEO2)
if (Result):
	DL.SetWindowText("black", "*** DF7D = 02 (NEO2)")
	DL.SendIOCommand("IDG", "04 00 DF EE 7D 01 02", 3000, 1)
	Result = must("DF7D = 02 (NEO2)", "04 00 00 00")

# Output = USB-KB, enable MSR Additional Tags (Pure and Fallback)
if (Result):
	DL.SetWindowText("Green", "*** output interface = USB-KB, enable MSR Additional Tags ***")
	DL.SendIOCommand("IDG", "04 00 DFEC4F 08 01 00 01 00 00 00 00 00", 3000, 1)
	Result = must("output interface = USB-KB, enable MSR Additional Tags", "04 00 00 00")

# DFEF4B = 3F
if (Result):
	DL.SetWindowText("black", "*** DFEF4B = 3F")
	DL.SendIOCommand("IDG", "04 00 DF EF 4B 03 3F 00 00", 3000, 1)
	Result = must("DFEF4B = 3F", "04 00 00 00")

# Get Data Encryption (C7-37) = encryption ON
if (Result):
	DL.SetWindowText("black", "*** Get Data Encryption (C7-37)")
	DL.SendIOCommand("IDG", "C7 37", 3000, 1)
	Result = must("Get Data Encryption (C7-37)", "C7 00 00 01 03")
	time.sleep(0.5)

# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1)
	Result = must("Get DUKPT DEK Attribution based on KeySlot (C7-A3)", "C7 00 00 06 00 00 00 00 00 00")
	time.sleep(0.5)

# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1)
	Result = must("QuickChip mode (02)", "01 00 00 00")
	time.sleep(10)

# 18-01 to let NGAT to reconnect
if (Result):
	DL.SetWindowText("black", "*** Ping the reader")
	DL.SendIOCommand("IDG", "1801", 3000, 1)
	Result = must("Ping the reader", "18 00 00 00")
	time.sleep(0.2)
#-----------------------------------------------------------------
def hexval(s):
	# hex string without spaces, upper case (for format checks only)
	return s.replace(" ", "").upper()

def kb_complete(s):
	# USB-KB data is complete when the last tag DFEF57 (FW version) is fully received
	h = hexval(s)
	k = h.find("DFEF57", max(h.find("DFEE23"), 0))
	if k < 0:
		return False
	l = int(h[k+6:k+8], 16)
	return len(h) >= k + 8 + l*2

def read_rest(strCardData):
	# ReadKeyBoardCardData may return before the reader has typed all the data
	# (e.g. a pause in typing), so keep reading until the data is complete
	for k in range(10):
		if kb_complete(strCardData):
			return strCardData
		more = DL.ReadKeyBoardCardData(3000)
		if more == None or more == "":
			break
		DL.SetWindowText("blue", more)
		strCardData = strCardData + more
	if not kb_complete(strCardData):
		DL.SetWindowText("red", "USB-KB data is not complete (DFEF57 not received)")
	return strCardData

def tlv_value(s, tag):
	# Get the hex value of a TLV (e.g. DFEF4D) from the USB-KB data
	p = s.find(tag)
	if p < 0:
		return ""
	p = p + len(tag)
	l = int(s[p:p+2], 16)
	p = p + 2
	if l == 0x81:
		l = int(s[p:p+2], 16)
		p = p + 2
	elif l == 0x82:
		l = int(s[p:p+4], 16)
		p = p + 4
	return s[p:p + l*2]

def msr_raw_data(s):
	# Rebuild the enhanced MSR data in DFEE23 as hex, so DL.ParseCardData can read it.
	# In USB-KB output the masked tracks are typed as ASCII, the other fields as hex.
	p = s.find("DFEE23")
	if p < 0:
		return ""
	p = p + 6
	L = int(s[p:p+2], 16)           # DFEE23 length (BER)
	p = p + 2
	if L == 0x81:
		L = int(s[p:p+2], 16)
		p = p + 2
	elif L == 0x82:
		L = int(s[p:p+4], 16)
		p = p + 4
	hdr = s[p:p+20]                 # 02 LLLL 80 3F 4D 27 69 87 BF
	tlen = [int(hdr[10:12], 16), int(hdr[12:14], 16), int(hdr[14:16], 16)]
	masked = int(hdr[16:18], 16)    # clear/masked data sent status
	alen = 0
	for k in range(3):
		if masked & (1 << k):
			alen = alen + tlen[k]
	ascii_part = s[p+20:p+20+alen]
	# The rest of DFEE23 (encrypted tracks, hash, serial number, KSN, LRC, check sum, 03) is hex.
	# The length bytes in USB-KB output do not match the typed data, so find the end of
	# DFEE23 instead: the ETX (03) right before the next tag, or the end of the data.
	r0 = p + 20 + alen
	r1 = len(s)
	for tag in ["DFEF57", "DFEC", "DFEE", "DFEF", "9F39"]:
		k = s.find(tag, r0)
		while k > 0:
			if (k - r0) % 2 == 0 and s[k-2:k] == "03":
				if k < r1:
					r1 = k
				break
			k = s.find(tag, k + 1)
	rest = s[r0:r1].strip()
	rawdata = hdr + DL.stringToHexString(ascii_part) + rest
	rawdata = rawdata.replace(" ", "").upper()
	# Length update (LSB first)
	l = "%04X" % ((len(rawdata) - 12) // 2)
	l = l[2:] + l[0:2]
	rawdata = rawdata[0:2] + l + rawdata[6:]
	# LRC / check sum update
	lrc = DL.GetLRC(rawdata[6:-6])
	checksum = DL.GetSUM(rawdata[6:-6])
	rawdata = rawdata[0:-6] + lrc + checksum + rawdata[-2:]
	return rawdata

def check(label, ok):
	if ok:
		DL.SetWindowText("blue", label + " PASS")
	else:
		DL.SetWindowText("red", label + " FAIL")
		DL.fails = DL.fails + 1

def msr_check(strCardData, extra_patterns):
	global KSN
	# Check format
	h = hexval(strCardData)
	for pattern in ["DFEE23", "803F4D276987BF", "DFEF4C064C2668000000", "DFEF4D"] + extra_patterns:
		check("Format " + pattern, -1 != h.find(pattern))

	# Salted HMAC Token (mandatory)
	check("Format DFEC1120", -1 != h.find("DFEC1120"))

	# Check mask data
	check("Mask1 data", -1 != strCardData.find('%*4547********0000^LLIBRE ROBERT-GUILLERMO ^1102***************************?*'))
	check("Mask2 data", -1 != strCardData.find(';4547********0000=1102***************?*'))

	# Decrypt tracks (DFEE23)
	TRK1DecryptData = ""
	TRK2DecryptData = ""
	TRK3DecryptData = ""
	rawdata = msr_raw_data(strCardData)
	if rawdata:
		objectMSR = DL.ParseCardData(rawdata, Key)
		if objectMSR != None:
			EncryptType = DL.Get_EncryptionKeyType_CardData()
			EncryptMode = DL.Get_EncryptionMode_CardData()
			KSN = DL.Get_KSN_CardData()
			TRK1 = DL.Get_EncryptTrackN_CardData(1)
			TRK2 = DL.Get_EncryptTrackN_CardData(2)
			TRK3 = DL.Get_EncryptTrackN_CardData(3)
			if len(TRK1) > 0:
				TRK1DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK1)
			if len(TRK2) > 0:
				TRK2DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK2)
			if len(TRK3) > 0:
				TRK3DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK3)
	check("TRK1DecryptData", -1 != hexval(TRK1DecryptData).find("2542343534373537303030313037303030305E4C4C4942524520524F424552542D4755494C4C45524D4F205E313130323130313030303030303034303030303030303330363030303030303F"))
	check("TRK2DecryptData", -1 != hexval(TRK2DecryptData).find("3B343534373537303030313037303030303D313130323130313030303030333036303030303F"))
	check("TRK3DecryptData", -1 != hexval(TRK3DecryptData).find("3B3031343534373537303030313037303030303D37393738303030303030303030303030303030333031393031383034303230303031313032343D33303235303030313134313430313035383539383D3D313D30303030303032363030303030303030303030303F"))

	# Decrypt DFEF4D
	decDFEF4D = ""
	DFEF4D = tlv_value(hexval(strCardData), "DFEF4D")
	if KSN and DFEF4D:
		decDFEF4D = DL.DecryptDLL(0, 1, strKey, KSN, DFEF4D)
	check("DFEF4DDecryptData", -1 != hexval(decDFEF4D).find(hexval("25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F")))
#-----------------------------------------------------------------
if (Result):
	DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, USB or Bluetooth")
	ctcheck = DL.ShowMessageBox("Check HW", "Does the project support CT reader?", 0)
	if ctcheck == 1: #w/ CT reader
		n = 3
	else:            #w/o CT reader
		n = 2
	for i in range (1, n):
		strCardData = ""
		if i == 1:
			DL.SetWindowText("black", "*** MSR transaction")
		if i == 2:
			DL.SetWindowText("black", "*** Fallback MSR transaction")
			# Insert the MSR card 3 times (the reader outputs an error code each time, e.g. DFEF6102F250 / F222)
			for t in ["1st", "2nd", "3rd"]:
				DL.SetWindowText("blue", ">>> Please INSERT the MSR card (" + t + " time), then remove it")
				s = DL.ReadKeyBoardCardData(60000)
				if s == None:
					s = ""
				DL.SetWindowText("blue", s)
				if -1 != hexval(s).find("DFEE23"):
					strCardData = s
					break

		# Swipe the card and read USB-KB data until the MSR data (DFEE23) arrives
		if strCardData == "":
			DL.SetWindowText("blue", ">>> Please SWIPE the ISO 4909 (3T) card")
		for r in range(5):
			if strCardData != "":
				break
			s = DL.ReadKeyBoardCardData(60000)
			if s == None:
				s = ""
			DL.SetWindowText("blue", s)
			if -1 != hexval(s).find("DFEE23"):
				strCardData = s
				break
			if s == "":
				break
			DL.SetWindowText("blue", ">>> No MSR data yet, please SWIPE the ISO 4909 (3T) card again")

		if strCardData != "":
			strCardData = read_rest(strCardData)

		if strCardData == "":
			DL.SetWindowText("red", "No MSR data (DFEE23) received")
			DL.fails = DL.fails + 1
		else:
			if i == 1:
				msr_check(strCardData, ["9F390190"])                   # POS entry mode 90 = MSR
			else:
				msr_check(strCardData, ["DFEE25020007", "9F390180"])   # fallback: DFEE25 + POS entry mode 80

# Change back to default only when the test has run (not stopped by a failed step)
if (Result):
	DL.ShowMessageBox("Connection check", "Reader connect w/ PC via USB cable and then click OK", 0)
	#-----------------------------------------------------------------Change to default
	# Poll on demand
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1)
	Result = DL.Check_RXResponse("01 00 00 00")
	time.sleep(12)

	# Enable 3 interfaces
	if (Result):
		DL.SetWindowText("black", "*** Enable All interfaces")
		DL.SendIOCommand("IDG", "04 00 DF EF 37 01 03", 3000, 1)     #VP6328 only can enable CL +MSR
		time.sleep(0.2)
		DL.SendIOCommand("IDG", "04 00 DF EF 37 01 07", 3000, 1)     #VP6328 can not accept this cmd
		time.sleep(0.2)

	# Output = USB-KB, disable MSR Additional Tags (back to default)
	if (Result):
		DL.SetWindowText("black", "*** output interface = USB-KB, disable MSR Additional Tags")
		DL.SendIOCommand("IDG", "04 00 DFEC4F 08 01 00 00 00 00 00 00 00", 3000, 1)
		DL.Check_RXResponse("04 00 00 00")

	# QuickChip mode
	if (Result):
		DL.SetWindowText("black", "*** QuickChip mode (02)")
		DL.SendIOCommand("IDG", "01 01 02", 3000, 1)
		DL.Check_RXResponse("01 00 00 00")
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
