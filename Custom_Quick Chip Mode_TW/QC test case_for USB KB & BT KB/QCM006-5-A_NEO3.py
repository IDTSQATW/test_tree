#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey ='FEDCBA9876543210F1F1F1F1F1F1F1F1'

# Objective: Encryption ON, CT (& Fallback to CT) test under Quick Chip Mode. (T=0/ Discover)

# Get DUKPT DEK Attribution based on KeySlot (C7-A3)
if (Result):
	DL.SetWindowText("black", "*** Get DUKPT DEK Attribution based on KeySlot (C7-A3)")
	DL.SendIOCommand("IDG", "C7 A3 01 00", 3000, 1) 
	Result = DL.Check_RXResponse("C7 00 00 06 01 02 00 00 00 00")
	time.sleep(0.1)
#-----------------------------------------------------------------
if (Result):
    for i in range (1, 3):
        if i == 1:     #test 4C
            # poll on demand = 01
            if (Result):
                DL.SetWindowText("black", "*** poll on demand = 01")
                DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
                Result = DL.Check_RXResponse("01 00 00 00")
                time.sleep(11)

            # DF7D = 02 (NEO2)
            if (Result):
                DL.SetWindowText("black", "*** DF7D = 02 (NEO2)")
                DL.SendIOCommand("IDG", "04 00 DF EE 7D 01 02", 3000, 1) 
                DL.Check_RXResponse("04 00 00 00")
                
            # Set CT ICS Identification = 4C
            if (Result):
                DL.SetWindowText("black", "*** Set CT ICS Identification = 4C")
                DL.SendIOCommand("IDG", "60 16 04", 3000, 1) 
                DL.Check_RXResponse("60 00 00 00")
                
            # Set CT terminal data = 4C
            if (Result):
                DL.SetWindowText("black", "*** Set CT terminal data = 4C")
                DL.SendIOCommand("IDG", "6006 16009f33036008c89f3501259f40056000f05001df110101df260101df270100dfee1e08d09c20f0c20e16005f3601029f1a0208409f1e085465726d696e616c9f150212349f160f3030303030303030303030303030309f1c0838373635343332319f4e2231303732312057616c6b65722053742e20437970726573732c204341202c5553412edfee150101dfee160100dfee170105dfee180180dfee1f0180dfee1b083030303135313030dfee2203323c3cdf1008656e667265737a68", 3000, 1) 
                DL.Check_RXResponse("60 00 00 00")
                
            # Set transaction interface = CT+MSR
            if (Result):
                DL.SetWindowText("black", "*** Set transaction interface = CT+MSR")
                DL.SendIOCommand("IDG", "04 00 DF EF 37 01 05", 3000, 1) 
                DL.Check_RXResponse("04 00 00 00")
        if i == 2:     #test 5C
            # poll on demand = 01
            if (Result):
                DL.SetWindowText("black", "*** poll on demand = 01")
                DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
                Result = DL.Check_RXResponse("01 00 00 00")
                time.sleep(10)
                
            # Set CT ICS Identification = 5C
            if (Result):
                DL.SetWindowText("black", "*** Set CT ICS Identification = 5C")
                DL.SendIOCommand("IDG", "60 16 05", 3000, 1) 
                DL.Check_RXResponse("60 00 00 00")
                
            # Set CT terminal data = 5C
            if (Result):
                DL.SetWindowText("black", "*** Set CT terminal data = 5C")
                DL.SendIOCommand("IDG", "60 06 16 00 9F 33 03 60 28 C8 9F 35 01 21 9F 40 05 F0 00 F0 A0 01 DF 11 01 00 DF 26 01 01 DF 27 01 00 DF EE 1E 08 D0 9C 20 D0 C4 1E 16 00 5F 36 01 02 9F 1A 02 08 40 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 22 03 32 3C 3C DF 10 08 65 6E 66 72 65 73 7A 68", 3000, 1) 
                DL.Check_RXResponse("60 00 00 00")

        # Quick Chip mode = 02
        if (Result):
            DL.SetWindowText("black", "*** Quick Chip mode = 02")
            DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
            DL.Check_RXResponse("01 00 00 00")
            time.sleep(10)
            
            if (Result): 
                DL.SetWindowText("red", "/// Must remain only 1 connection w/ PC, USB or Bluetooth")
                
                ################# CT transaction #################
                DL.SetWindowText("black", "*** Insert T=0 card")
                strCardData = DL.ReadKeyBoardCardData(60000)
                ksn = DL.GetTLV(strCardData, "DFEE12")
                
                # Check mask 5A = DFEF5B
                if(-1 != strCardData.find('DFEF5B084761CCCCCCCC0010')):
                    DL.SetWindowText("blue", "DFEF5B PASS")
                else:
                    DL.SetWindowText("red", "DFEF5B FAIL")
                    DL.fails=DL.fails+1
                # Check enc 5A
                enc5A = DL.GetTLV_Embedded(strCardData,"5A", 0)
                dec5A = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc5A)
                if DL.Check_StringAB(dec5A, '5A084761739001010010'):
                    DL.SetWindowText("blue", "5A PASS")
                else:
                    DL.SetWindowText("red", "5A FAIL")
                    DL.fails=DL.fails+1
                    
                # Check mask 57 = DFEF5D
                if(-1 != strCardData.find('DFEF5D114761CCCCCCCC0010D2012CCCCCCCCCCCCC')):
                    DL.SetWindowText("blue", "DFEF5D PASS")
                else:
                    DL.SetWindowText("red", "DFEF5D FAIL")
                    DL.fails=DL.fails+1
                # Check enc 57
                enc57 = DL.GetTLV_Embedded(strCardData,"57", 0)
                dec57 = DL.AES_DUPKT_EMVData_Decipher(ksn, strKey, enc57)
                if DL.Check_StringAB(dec57, '57114761739001010010D20122010123456789'):
                    DL.SetWindowText("blue", "57 PASS")
                else:
                    DL.SetWindowText("red", "57 FAIL")
                    DL.fails=DL.fails+1
                    
                # Check DFEF57
                if(-1 != strCardData.find('DFEF57')):
                    DL.SetWindowText("blue", "DFEF57 PASS")
                else:
                    DL.SetWindowText("red", "DFEF57 FAIL")
                    DL.fails=DL.fails+1
                    
                # Check DFEC18
                if(-1 != strCardData.find('DFEC18')):
                    DL.SetWindowText("blue", "DFEC18 PASS")
                else:
                    DL.SetWindowText("red", "DFEC18 FAIL")
                    DL.fails=DL.fails+1

                ################# Fallback to CT transaction (default: disable) #################
                DL.SetWindowText("black", "*** Swipe Discover card (PAN = 6510000000000026)")
                strCardData = DL.ReadKeyBoardCardData(20000)
                #Tracks data, ASCII convert to HEX 
                rawdata = strCardData[0:26] + DL.stringToHexString(strCardData[26:134])+ strCardData[134:520]
                #Length update
                l = str(0)+str(hex((len(rawdata)-12)/2)[2:])
                l = l[2:]+l[0:2]
                rawdata = rawdata[0:2] + l + rawdata[6:628]
                rawdata = rawdata.upper()
                #LRC/ check sum update
                lrc = DL.GetLRC(rawdata[6:622])
                checksum = DL.GetSUM(rawdata[6:622])
                #Final MSR data
                rawdata = rawdata[0:622] + lrc + checksum + rawdata[626:628]
                objectMSR = DL.ParseCardData(rawdata, Key)
                KSN = DL.Get_KSN_CardData()
                TRK1 = DL.Get_EncryptTrackN_CardData(1)
                TRK2 = DL.Get_EncryptTrackN_CardData(2)
                TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                
                # Check MSR format
                if(-1 != strCardData.find('805F442800A39B021600')):
                    DL.SetWindowText("blue", "MSR format PASS")
                else:
                    DL.SetWindowText("red", "MSR format FAIL")
                    DL.fails=DL.fails+1
                    
                # Check mask data
                if(-1 != strCardData.find('%*6510********0026^CARD/IMAGE 03             ^1712****************?')):
                    DL.SetWindowText("blue", "Mask1 data PASS")
                else:
                    DL.SetWindowText("red", "Mask1 data FAIL")
                    DL.fails=DL.fails+1
                    
                if(-1 != strCardData.find(';6510********0026=1712****************?')):
                    DL.SetWindowText("blue", "Mask2 data PASS")
                else:
                    DL.SetWindowText("red", "Mask2 data FAIL")
                    DL.fails=DL.fails+1
                    
                # Check decryption data
                if(-1 != TRK1DecryptData.find('2542363531303030303030303030303032365E434152442F494D414745203033202020202020202020202020205E31373132323031313030303032313030303030303F')):
                    DL.SetWindowText("blue", "TRK1DecryptData PASS")
                else:
                    DL.SetWindowText("red", "TRK1DecryptData FAIL")
                    DL.fails=DL.fails+1
                    
                if(-1 != TRK2DecryptData.find('3B363531303030303030303030303032363D31373132323031313030303032313030303030303F3B')):
                    DL.SetWindowText("blue", "TRK2DecryptData PASS")
                else:
                    DL.SetWindowText("red", "TRK2DecryptData FAIL")
                    DL.fails=DL.fails+1

                ################ Fallback to MSR transaction (default: can retry ICC card 3 times) #################
                DL.SetWindowText("black", "*** Fallback to MSR transaction (Insert MSR card 3 times --> (Green LED 4 is flash ON) Swipe card")
                DL.SetWindowText("black", "*** Insert IDT test card, @1st time")
                strCardData1 = DL.ReadKeyBoardCardData(30000)
                if(-1 != strCardData1.find('DFEF6102F250')):
                    DL.SetWindowText("blue", "PASS")
                else:
                    DL.SetWindowText("red", "Error code FAIL")
                    DL.fails=DL.fails+1
                DL.SetWindowText("black", "*** Insert IDT test card, @2nd time")
                strCardData1 = DL.ReadKeyBoardCardData(30000)
                DL.SetWindowText("black", "*** Insert IDT test card, @3rd time")
                strCardData1 = DL.ReadKeyBoardCardData(30000)
                if(-1 != strCardData1.find('DFEF6102F222')):
                    DL.SetWindowText("blue", "PASS")
                else:
                    DL.SetWindowText("red", "Error code FAIL")
                    DL.fails=DL.fails+1
                DL.SetWindowText("black", "*** Swipe Discover card (PAN = 6510000000000026)")
                strCardData = DL.ReadKeyBoardCardData(30000)
                if(-1 != strCardData.find('DFEE25')):
                    msr_pos = strCardData.find('DFEE2382')   # MSR data = value of tag DFEE23 (DFEE23 82 LL LL ...)
                    if msr_pos == -1:
                        DL.SetWindowText("red", "DFEE23 (MSR data) not found FAIL")
                        DL.fails=DL.fails+1
                    elif(-1 != strCardData.find('9F390180')):
                        # Locate the MSR data by tag DFEE23 instead of a fixed offset:
                        # newer FW adds tags (DFEC50/DFEF4C/DFEF4D/DFEE4E) before DFEE23, so a fixed offset (32) cuts the wrong data
                        msrdata = strCardData[msr_pos + 12:]
                        #Tracks data, ASCII convert to HEX
                        rawdata = msrdata[0:26] + DL.stringToHexString(msrdata[26:134])+ msrdata[134:520]
                        #Length update
                        l = str(0)+str(hex((len(rawdata)-12)/2)[2:])
                        l = l[2:]+l[0:2]
                        rawdata = rawdata[0:2] + l + rawdata[6:628]
                        rawdata = rawdata.upper()
                        #LRC/ check sum update
                        lrc = DL.GetLRC(rawdata[6:622])
                        checksum = DL.GetSUM(rawdata[6:622])
                        #Final MSR data
                        rawdata = rawdata[0:622] + lrc + checksum + rawdata[626:628]
                        objectMSR = DL.ParseCardData(rawdata, Key)
                        KSN = DL.Get_KSN_CardData()
                        TRK1 = DL.Get_EncryptTrackN_CardData(1)
                        TRK2 = DL.Get_EncryptTrackN_CardData(2)
                        TRK1DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK1)
                        TRK2DecryptData = DL.AES_DUPKT_EMVData_Decipher(KSN, strKey, TRK2)
                        
                        # Check MSR format
                        if(-1 != strCardData.find('805F442800A39B021600')):
                            DL.SetWindowText("blue", "MSR format PASS")
                        else:
                            DL.SetWindowText("red", "MSR format FAIL")
                            DL.fails=DL.fails+1
                            
                        # Check mask data
                        if(-1 != strCardData.find('%*6510********0026^CARD/IMAGE 03             ^1712****************?')):
                            DL.SetWindowText("blue", "Mask1 data PASS")
                        else:
                            DL.SetWindowText("red", "Mask1 data FAIL")
                            DL.fails=DL.fails+1
                            
                        if(-1 != strCardData.find(';6510********0026=1712****************?')):
                            DL.SetWindowText("blue", "Mask2 data PASS")
                        else:
                            DL.SetWindowText("red", "Mask2 data FAIL")
                            DL.fails=DL.fails+1
                            
                        # Check decryption data
                        if(-1 != TRK1DecryptData.find('2542363531303030303030303030303032365E434152442F494D414745203033202020202020202020202020205E31373132323031313030303032313030303030303F')):
                            DL.SetWindowText("blue", "TRK1DecryptData PASS")
                        else:
                            DL.SetWindowText("red", "TRK1DecryptData FAIL")
                            DL.fails=DL.fails+1
                            
                        if(-1 != TRK2DecryptData.find('3B363531303030303030303030303032363D31373132323031313030303032313030303030303F3B')):
                            DL.SetWindowText("blue", "TRK2DecryptData PASS")
                        else:
                            DL.SetWindowText("red", "TRK2DecryptData FAIL")
                            DL.fails=DL.fails+1
                    else:
                        DL.SetWindowText("red", "9F39 FAIL")
                        DL.fails=DL.fails+1
                else:
                    DL.SetWindowText("red", "DFEE25 FAIL")
                    DL.fails=DL.fails+1
                    DL.SendIOCommand("IDG", "05 01", 3000, 1) 
                    
                speedcheck = DL.ShowMessageBox("", "When fallback to MSR reader, LED 3 was turned ON (flash status)?", 0)
                if speedcheck != 1:
                    DL.SetWindowText("Red", "LED FAIL")
                    DL.fails=DL.fails+1

                DL.ShowMessageBox("Connection check", "Reader connect w/ PC via USB cable and then click OK", 0)
            else:
                DL.fails=DL.fails+1
        else:
            DL.fails=DL.fails+1
    
    # Change transaction interface to ALL
    DL.SetWindowText("black", "*** poll on demand = 01")
    DL.SendIOCommand("IDG", "01 01 01", 3000, 1) 
    time.sleep(12)
    DL.SetWindowText("black", "*** Set transaction interface = ALL")
    DL.SendIOCommand("IDG", "04 00 DF EF 37 01 07", 3000, 1) 
    time.sleep(0.2)
    DL.SetWindowText("black", "*** Change to Quick Chip Mode")
    DL.SendIOCommand("IDG", "01 01 02", 3000, 1) 
    time.sleep(0.2)
else:
    DL.fails=DL.fails+1
#-----------------------------------------------------------------
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )