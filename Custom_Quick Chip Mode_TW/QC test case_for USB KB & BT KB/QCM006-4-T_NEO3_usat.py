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

#Objective: Encryption ON, MSR test under Quick Chip Mode. (IDT/ VISA MSD/ AAMVA/ JIS 2/ ISO4909 3T)
#Output interface: USB-KB, encryption TDES (DL.DecryptDLL)
#Converted from QCM006-4-T_NEO3_usat.txt

def read_card_data():
	strCardData = DL.ReadKeyBoardCardData(60000)
	if strCardData == None:
		strCardData = ""
	return strCardData.strip()

def msr_raw_data(s):
	# Rebuild the enhanced MSR data as hex so DL.ParseCardData can read it.
	# In USB-KB output the masked/clear tracks are typed as ASCII, the other fields as hex.
	p = -1
	for k in range(len(s) - 8):
		if s[k:k+2] == "02" and s[k+6:k+7] == "8":
			p = k
			break
	if p < 0:
		return ""
	hdr = s[p:p+20]                 # 02 LLLL + card encode type, track status, T1/T2/T3 length, masked status, encrypted status
	tlen = [int(hdr[10:12], 16), int(hdr[12:14], 16), int(hdr[14:16], 16)]
	masked = int(hdr[16:18], 16)
	alen = 0
	for k in range(3):
		if masked & (1 << k):
			alen = alen + tlen[k]
	# the rest (encrypted tracks, hash, serial number, KSN, LRC, check sum, 03) is hex;
	# USB-KB output adds tag DFEF57 (FW version) after the 03, cut it off
	r0 = p + 20 + alen
	r1 = s.find("03DFEF57", r0)
	rest = s[r0:r1+2] if r1 >= 0 else s[r0:].strip()
	rawdata = hdr + DL.stringToHexString(s[p+20:p+20+alen]) + rest
	rawdata = rawdata.replace(" ", "").upper()
	#Length update (LSB first)
	l = "%04X" % ((len(rawdata) - 12) // 2)
	rawdata = rawdata[0:2] + l[2:] + l[0:2] + rawdata[6:]
	#LRC/ check sum update
	lrc = DL.GetLRC(rawdata[6:-6])
	checksum = DL.GetSUM(rawdata[6:-6])
	return rawdata[0:-6] + lrc + checksum + rawdata[-2:]

def decrypt_tracks(strCardData):
	# return decrypted Track 1/2/3 (hex)
	dec = ["", "", ""]
	rawdata = msr_raw_data(strCardData)
	if rawdata == "":
		return dec
	objectMSR = DL.ParseCardData(rawdata, Key)
	if objectMSR == None:
		return dec
	EncryptType = DL.Get_EncryptionKeyType_CardData()
	EncryptMode = DL.Get_EncryptionMode_CardData()
	KSN = DL.Get_KSN_CardData()
	for n in range(1, 4):
		TRK = DL.Get_EncryptTrackN_CardData(n)
		if TRK != None and len(TRK) > 0:
			d = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK)
			if d != None:
				dec[n-1] = str(d).replace(" ", "").upper()
	return dec

# Poll on demand
if (Result):
	DL.SetWindowText("black", "*** Poll on demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(12)
    
# Set DF7D = 02 (NEO2)
if (Result):
	DL.SetWindowText("black", "*** Set DF7D = 02 (NEO2)")
	DL.SendIOCommand("IDG", "04 00 DF EE 7D 01 02", 3000, 1) 
	Result = DL.Check_RXResponse("04 00 00 00")	

# Get DUKPT DEK Attribution based on KeySlot (C7-A3) = TDES
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1) 
	Result = DL.Check_RXResponse("C7 00 00 06 00 00 00 00 00 00")
	time.sleep(0.5)

# QuickChip mode
if (Result):
	DL.SetWindowText("black", "*** QuickChip mode (02)")
	DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
	Result = DL.Check_RXResponse("01 00 00 00")	
	time.sleep(10)
#-----------------------------------------------------------------
if (Result):       
    DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, USB or Bluetooth")
    for i in range (1, 7):
        if i == 1:
            DL.SetWindowText("black", "*** Swipe IDT test card")
        if i == 2:
            DL.SetWindowText("black", "*** Swipe AAMVA card")
        if i == 3:
            DL.SetWindowText("black", "*** Swipe JIS 1 card")
        if i == 4:
            DL.SetWindowText("black", "*** Swipe JIS 2 card")
        if i == 5:
            DL.SetWindowText("black", "*** Swipe VISA MSD card")
        if i == 6:
            DL.SetWindowText("black", "*** Swipe ISO 4909 (3T) card")
            
        hdrs = ['833F4F286B82BF', '813F30235282BF', '801F482800A39B', '85170048008292', '80170028008292', '803F4D276987BF']
        # read the card data; if it is not this card's MSR data (e.g. card not read correctly), ask to swipe again
        for r in range(3):
            strCardData = read_card_data()
            DL.SetWindowText("blue", strCardData)
            if strCardData == "" or -1 != strCardData.find(hdrs[i-1]):
                break
            DL.SetWindowText("red", ">>> Not the expected MSR data, please swipe the card again")
        
        if i == 1:#IDT test--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('833F4F286B82BF')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';2121*****************************1212?*')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[0].find('25545241434B31373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373037373637363736303730373F43')):
                DL.SetWindowText("blue", "TRK1DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK1DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[1].find('3B323132313231323132313736373637363037303730373736373637363736323132313231323F30')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[2].find('3B33333333333333333333373637363736303730373037373637363736333333333333333333333736373637363037303730373736373637363333333333333333333337363736373630373037303737363736373633333333333333333333373637363736303730373F32')):
                DL.SetWindowText("blue", "TRK3DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK3DecryptData FAIL")
                DL.fails=DL.fails+1
            
        if i == 2:#AAMVA--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('813F30235282BF')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';3555************************0303?*')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[0].find('254E594E455720594F524B5E4C4545244252554345244A525E363535204E2E2042455252592053542E2C20234B5E3F52')):
                DL.SetWindowText("blue", "TRK1DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK1DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[1].find('3B333535353535313131313131313131313131313D3030303931393737303330333F3F')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[2].find('25232339323832312D30303434304141424242424242424242425454545446353037313235425257424C4B303132333435363738392020202020202020202020202020202043434343434353535353533F25')):
                DL.SetWindowText("blue", "TRK3DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK3DecryptData FAIL")
                DL.fails=DL.fails+1
            
        if i == 3:#JIS 1--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('801F482800A39B')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';a900*************************************************************0000?')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';4322********2833=1108****************?*')):
                DL.SetWindowText("blue", "Mask2 data PASS")
            else:
                DL.SetWindowText("red", "Mask2 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[0].find('7F6139303030303030303231313131313233343536373839303132323232323333333333343434343435353535353636363636373737373738383838383939393939303030307F15')):
                DL.SetWindowText("blue", "TRK1DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK1DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[1].find('3B343332323036313030303837323833333D31313038323031383836343038323531303030303F3B')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            
        if i == 4:#JIS 2--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('85170048008292')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';1234*************************************************************6789?*')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[1].find('313233343536373839303132333435363738393031323334353637383930313233343536373839303132333435363738393031323334353637383930313233343536373839')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            
        if i == 5:#VISA MSD--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('80170028008292')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find(';4761********0010=2012****************?')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[1].find('3B343736313733393030313031303031303D32303132313230303031323333393930303033313F')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            
        if i == 6:#ISO 4909 (3T)--------------------------------------------------------------
            # Check MSR format
            if(-1 != strCardData.find('803F4D276987BF')):
                DL.SetWindowText("blue", "MSR format PASS")
            else:
                DL.SetWindowText("red", "MSR format FAIL")
                DL.fails=DL.fails+1
            # Check mask data
            if(-1 != strCardData.find('%*4547********0000^LLIBRE ROBERT-GUILLERMO ^1102***************************?*;4547********0000=1102***************?*')):
                DL.SetWindowText("blue", "Mask1 data PASS")
            else:
                DL.SetWindowText("red", "Mask1 data FAIL")
                DL.fails=DL.fails+1
            # Check decryption data
            TRKDecryptData = decrypt_tracks(strCardData)
            if(-1 != TRKDecryptData[0].find('2542343534373537303030313037303030305E4C4C4942524520524F424552542D4755494C4C45524D4F205E313130323130313030303030303034303030303030303330363030303030303F')):
                DL.SetWindowText("blue", "TRK1DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK1DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[1].find('3B343534373537303030313037303030303D313130323130313030303030333036303030303F')):
                DL.SetWindowText("blue", "TRK2DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK2DecryptData FAIL")
                DL.fails=DL.fails+1
            if(-1 != TRKDecryptData[2].find('3B3031343534373537303030313037303030303D37393738303030303030303030303030303030333031393031383034303230303031313032343D33303235303030313134313430313035383539383D3D313D30303030303032363030303030303030303030303F')):
                DL.SetWindowText("blue", "TRK3DecryptData PASS")
            else:
                DL.SetWindowText("red", "TRK3DecryptData FAIL")
                DL.fails=DL.fails+1
            
else:
    DL.fails=DL.fails+1
    
DL.ShowMessageBox("Connection check", "Reader connect w/ PC via USB cable and then click OK", 0)
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
