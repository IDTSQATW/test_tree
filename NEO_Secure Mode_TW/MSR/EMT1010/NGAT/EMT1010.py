#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True
CardsChecked = []
DL.fails = 0
DL.warnings = 0

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''

# Objective: 
# CS-6753, [Vendi] ISO PAN prefixes 6396210 to 6396211 are converted to plaintext.
# CS-6754, expand the range to 6396210-6396213, 4 customer cards.
# CS-7009, [Vendi] CTLP ISO Pan in clear text - issue with card blob on revs 170/171

# Check DUKPT Key  Type (81-02)
if (Result):
    RetOfStep = DL.SendCommand('Check DUKPT Key Type 81-02')
    if (RetOfStep):
        Result = DL.Check_RXResponse("81 00 00 0C FF FF 01 FF FF 01")
        if Result == 0:
            RetOfStep = DL.SendCommand('Retrieve Key Info (81-0C)')
            if (RetOfStep):
                Result = DL.Check_RXResponse("14 00 00 02 00 00")
    if not (RetOfStep and Result):
        Result = False
        DL.fails=DL.fails+1
        DL.SetWindowText("red", "Check DUKPT Key Type 81-02 / Retrieve Key Info (81-0C): FAIL")
        
# C7-36 -- 03
if (Result):
    RetOfStep = DL.SendCommand('C7-36 -- 03')
    if (RetOfStep):
        DL.Check_RXResponse("C7 00 00 00")	
    if not (RetOfStep and Result):
        Result = False
        DL.fails=DL.fails+1
        DL.SetWindowText("red", "C7-36 -- 03: FAIL (expected C7 00 00 00)")

# Poll on demand	
if (Result):
    RetOfStep = DL.SendCommand('Poll on demand')
    if (RetOfStep):
        Result = DL.Check_RXResponse("01 00 00 00")	
    if not (RetOfStep and Result):
        Result = False
        DL.fails=DL.fails+1
        DL.SetWindowText("red", "Poll on demand: FAIL (expected 01 00 00 00)")

# AT w/ LCD
if (Result):
    for i in range(1, 7):
        if i == 1: RetOfStep = DL.SendCommand('AT w/ LCD, card_PAN 6396210')
        if i == 2: RetOfStep = DL.SendCommand('AT w/ LCD, card_PAN 6396211')
        if i == 3: RetOfStep = DL.SendCommand('AT w/ LCD, card_Gift/Stored Value Card')
        if i == 4: RetOfStep = DL.SendCommand('AT w/ LCD, card_Operator/Driver Maintenance Card')
        if i == 5: RetOfStep = DL.SendCommand('AT w/ LCD, card_Prepaid Card')
        if i == 6: RetOfStep = DL.SendCommand('AT w/ LCD, card_Payroll Deduct Card')
        if i <= 2: #service code 2 or 6
            Result = DL.Check_RXResponse(0, "56 69 56 4F 74 65 63 68 32 00 02 00 ** DF EE 25 02 00 11 DF EE 23 ** 02 ** 80 1F 44 28 00 A3 9B")
        if i == 3 or i == 5 or i == 6: #service code is not 2 or 6
            Result = DL.Check_RXResponse(0, "56 69 56 4F 74 65 63 68 32 00 02 00 ** DF EE 25 02 00 11 DF EE 23 ** 02 ** 80 1F 40 24 00 83 9B")
        if i == 4: #service code is not 2 or 6
            Result = DL.Check_RXResponse(0, "56 69 56 4F 74 65 63 68 32 00 02 00 ** DF EE 25 02 00 11 DF EE 23 ** 02 ** 80 1F 3B 1F 00 83 9B")
        sResult=DL.Get_RXResponse(0)
        if Result == True and sResult!=None and sResult!="":
            sResult=sResult.replace(" ","")
            CardData=DL.GetTLV(sResult,"DFEE23")
            if CardData!=None and CardData!='':
                objectMSR = DL.ParseCardData(CardData, Key)
                EncryptType = DL.Get_EncryptionKeyType_CardData()
                EncryptMode = DL.Get_EncryptionMode_CardData()
                if objectMSR!=None:
                    CardsChecked.append(str(i))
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
                    if TRK1 and KSN is not None:
                        TRK1DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK1)
                    if TRK2 and KSN is not None:
                        TRK2DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK2)
                    if TRK3 and KSN is not None:
                        TRK3DecryptData = DL.DecryptDLL(EncryptType, EncryptMode, Key, KSN, TRK3)

                    # Transaction result verification
                    if i == 1: #card_PAN 6396210
                        TR1maskdata = "%B6396210000000026^CARD/IMAGE 03             ^17122011000021000000?."
                        TR2maskdata = ";6396210000000026=17122011000021000000?0"
                        TR1plaintextdata = "2542363339363231303030303030303032365E434152442F494D414745203033202020202020202020202020205E31373132323031313030303032313030303030303F2E"
                        TR2plaintextdata = "3B363339363231303030303030303032363D31373132323031313030303032313030303030303F30"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                                                            
                    if i == 2: #card_PAN 6396211
                        TR1maskdata = "%B6396211000000026^CARD/IMAGE 03             ^17122011000021000000?/"
                        TR2maskdata = ";6396211000000026=17122011000021000000?1"
                        TR1plaintextdata = "2542363339363231313030303030303032365E434152442F494D414745203033202020202020202020202020205E31373132323031313030303032313030303030303F2F"
                        TR2plaintextdata = "3B363339363231313030303030303032363D31373132323031313030303032313030303030303F31"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                            
                    if i == 3: #card_Gift/Stored Value Card
                        TR1maskdata = "%B6396210060541276099^CARD/IMAGE 03             ^3912006465555?&"
                        TR2maskdata = ";6396210060541276099=3912006465555?8"
                        TR1plaintextdata = "2542363339363231303036303534313237363039395E434152442F494D414745203033202020202020202020202020205E333931323030363436353535353F26"
                        TR2plaintextdata = "3B363339363231303036303534313237363039393D333931323030363436353535353F38"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                            
                    if i == 4: #card_Operator/Driver Maintenance Card
                        TR1maskdata = "%B639621150520000032^CARD/IMAGE 03             ^391275235?3"
                        TR2maskdata = ";639621150520000032=391275235?="
                        TR1plaintextdata = "25423633393632313135303532303030303033325E434152442F494D414745203033202020202020202020202020205E3339313237353233353F33"
                        TR2plaintextdata = "3B3633393632313135303532303030303033323D3339313237353233353F3D"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                            
                    if i == 5: #card_Prepaid Card
                        TR1maskdata = "%B6396212054657605009^CARD/IMAGE 03             ^3912005798080?!"
                        TR2maskdata = ";6396212054657605009=3912005798080??"
                        TR1plaintextdata = "2542363339363231323035343635373630353030395E434152442F494D414745203033202020202020202020202020205E333931323030353739383038303F21"
                        TR2plaintextdata = "3B363339363231323035343635373630353030393D333931323030353739383038303F3F"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                            
                    if i == 6: #card_Payroll Deduct Card
                        TR1maskdata = "%B6396213040926264891^CARD/IMAGE 03             ^3912001371387?%"
                        TR2maskdata = ";6396213040926264891=3912001371387?;"
                        TR1plaintextdata = "2542363339363231333034303932363236343839315E434152442F494D414745203033202020202020202020202020205E333931323030313337313338373F25"
                        TR2plaintextdata = "3B363339363231333034303932363236343839313D333931323030313337313338373F3B"
                                            
                        if Track1_CardData and Track2_CardData:
                            res1 = DL.Check_StringAB(TR1maskdata, Track1_CardData)
                            res2 = DL.Check_StringAB(TR2maskdata, Track2_CardData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Plaintext comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Plaintext comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
                                            
                        if TRK1DecryptData and TRK2DecryptData:
                            res1 = DL.Check_StringAB(TR1plaintextdata, TRK1DecryptData)
                            res2 = DL.Check_StringAB(TR2plaintextdata, TRK2DecryptData)
                            if not res1 or not res2:
                                DL.fails += 1
                                DL.SetWindowText("red", "Encryption comparison FAIL")
                            else:
                                DL.SetWindowText("blue", "Encryption comparison PASS")
                        else:
                            DL.fails += 1
                            DL.SetWindowText("red", "Track data is missing (NULL)")
            else:
                DL.fails=DL.fails+1
        else:
            DL.fails=DL.fails+1
            DL.SetWindowText("red", "Card data is wrong")
else:
	DL.fails=DL.fails+1
				
        
# Every card must be read and checked, or the test must not end as PASS
CardsExpected = 6
if len(CardsChecked) < CardsExpected:
	DL.fails=DL.fails+1
	DL.SetWindowText("red", "Only " + str(len(CardsChecked)) + " of " + str(CardsExpected) + " card test(s) checked: FAIL (cards checked: " + " ".join(CardsChecked) + ")")

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )