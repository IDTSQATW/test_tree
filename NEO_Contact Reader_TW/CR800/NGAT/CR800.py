#!/usr/bin/env python
# -*- coding: utf-8 -*-
import re
import sys
import time
Result= True
strKey = '0123456789ABCDEFFEDCBA9876543210'

def fail(text):
	DL.fails = DL.fails + 1
	DL.SetWindowText("Red", text)

def checked(ok, step):
	# Count a failed check, give its result back
	if ok == False:
		fail(step + ", reply: FAIL")
	return ok

def poll(ms):
	# Read one frame that arrives without a new command, "" = nothing
	try:
		reply = DL.GetResponse(ms)
	except Exception:
		reply = ""
	reply = spaced(reply)
	if reply != "":
		DL.SetWindowText("black", "RX: " + reply)
	return reply

def spaced(reply):
	return " ".join(re.findall("..", "".join(str(reply or "").upper().split())))

def drain():
	# Late frames must not be taken as the reply of the next command
	for i in range(20):
		if poll(50) == "":
			break

def start_transaction(cmd):
	# Send 60-10 and wait for its result. Skips 60 63 and the 61-01 display messages (reader without LCD).
	DL.ShowMessageBox("Card", "Click OK --> Insert the 'VISA IIN SAME' card within 10 seconds", 0)
	drain()
	DL.SendIOCommand("IDG", cmd, 3000, 1)
	reply = spaced(DL.Get_RXResponse(0))
	DL.SetWindowText("Blue", "")
	DL.SetWindowText("Blue", "**************************************************")
	DL.SetWindowText("Blue", ">>>>>  INSERT THE 'VISA IIN SAME' CARD NOW  <<<<<")
	DL.SetWindowText("Blue", "**************************************************")
	end = time.time() + 32
	while True:
		found = re.search("56 69 56 4F 74 65 63 68 32 00 60 (?!63).*", reply)
		if found:
			return found.group()
		if time.time() >= end:
			return ""
		reply = poll(100)
		if reply == "":
			time.sleep(0.01)
		elif re.search("56 69 56 4F 74 65 63 68 32 00 61 01 .. .. 08 02", reply):
			# A reader without LCD sends its language menu to the host: select the first language
			DL.SetWindowText("black", "*** 61-01 (select Language)")
			DL.SendIOCommand("IDG", "61 01 08 01 00 01", 2000, 1)
			reply = spaced(DL.Get_RXResponse(0))

def cancel():
	drain()
	DL.SendIOCommand("IDG", "05 01", 32000, 1)
	time.sleep(2)
	drain()

# LCD: 4C, no LCD: 2C
if DL.ShowMessageBox("", "Does the reader have an LCD?\r\nOK = Yes (4C), Cancel = No (2C)", 0) == 1:
	ctName = "4C"
	ctID = "60 16 04"
	ctTerminalData = "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C"
else:
	ctName = "2C"
	ctID = "60 16 02"
	ctTerminalData = "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C"

# Reset to default config
if (Result):
	DL.SetWindowText("black", "*** Reset to default")
	DL.SendIOCommand("IDG", "04 09", 3000, 1)
	Result = checked(DL.Check_RXResponse("04 00 00 00"), "Reset to default")

# Poll On Demand/ Burst mode off
if (Result):
	DL.SetWindowText("black", "*** Poll On Demand")
	DL.SendIOCommand("IDG", "01 01 01", 3000, 1)
	Result = checked(DL.Check_RXResponse("01 00 00 00"), "Poll On Demand")
if (Result):
	DL.SetWindowText("black", "*** Burst mode off")
	DL.SendIOCommand("IDG", "04 00 DF EE 7E 01 00", 3000, 1)
	Result = checked(DL.Check_RXResponse("04 00 00 00"), "Burst mode off")

if (Result):
	DL.SetWindowText("black", "*** First Response Control (0x63) = enable")
	DL.SendIOCommand("IDG", "04 00 DF ED 59 01 00", 3000, 1)
	Result = checked(DL.Check_RXResponse("04 00 00 00"), "First Response Control (0x63) = enable")

######################################################################################################
DL.SetWindowText("green", "######################################################################################################")

# NEO2 CT config (4C or 2C)
if (Result):
	DL.SetWindowText("black", "*** 60-16, Set " + ctName)
	DL.SendIOCommand("IDG", ctID, 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "60-16, Set " + ctName)
if (Result):
	DL.SetWindowText("black", "*** 60-03 Contact Set Application Data (VISA)")
	DL.SendIOCommand("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "60-03 Contact Set Application Data (VISA)")
if (Result):
	DL.SetWindowText("black", "*** 60-06 Contact Set Terminal Data")
	DL.SendIOCommand("IDG", ctTerminalData, 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "60-06 Contact Set Terminal Data")
if (Result):
	DL.SetWindowText("black", "*** 60-0A Contact Set CA Public Key")
	DL.SendIOCommand("IDG", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "60-0A Contact Set CA Public Key")

if (Result):
	DL.SetWindowText("black", "*** cmd 60-10")
	Data = start_transaction("60 10 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00")
	Result = checked('DF EE 25 02 00 10' in Data, "cmd 60-10, transaction result (DFEE25 = 0010)")
	if (Result):
		Result = checked('84 07 A0 00 00 00 03 10 10' in Data, "Tag 84 = A0000000031010")

cancel()
DL.ShowMessageBox("Card", "Remove the card", 0)

######################################################################################################
DL.SetWindowText("green", "######################################################################################################")

# NEO2 CT config (1C, common AID)
if (Result):
	DL.SetWindowText("black", "*** Set 1C")
	DL.SendIOCommand("IDG", "60 16 01", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "Set 1C")
if (Result):
	DL.SetWindowText("black", "*** Set DFED48=01")
	DL.SendIOCommand("IDG", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C DF ED 48 01 01", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "Set DFED48=01")
if (Result):
	DL.SetWindowText("black", "*** Remove Application Data")
	DL.SendIOCommand("IDG", "60 02", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 ?? 00 00"), "Remove Application Data")
if (Result):
	DL.SetWindowText("black", "*** Load A0000000031010")
	DL.SendIOCommand("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 8C 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 40 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "Load A0000000031010")
if (Result):
	DL.SetWindowText("black", "*** Load A0000000980840")
	DL.SendIOCommand("IDG", "60 03 07 00 A0 00 00 00 98 08 40 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 8C 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 40 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000, 1)
	Result = checked(DL.Check_RXResponse("60 00 00 00"), "Load A0000000980840")

# cmd 60-10
if (Result):
	DL.SetWindowText("black", "*** cmd 60-10")
	Data = start_transaction("60 10 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00")
	Result = checked('DF EE 25 02 00 10' in Data, "cmd 60-10, transaction result (DFEE25 = 0010)")
	if (Result):
		Result = '84 07 A0 00 00 00 98 08 40' in Data
		if (Result):
			DL.SetWindowText("green", "***** GET US Common Debit AID, A0000000980840 (VISA)")
		else:
			fail("***** NO US Common Debit AID, A0000000980840 (VISA)")

cancel()
DL.ShowMessageBox("Card", "Remove the card", 0)

if (Result):
	DL.SetWindowText("black", "*** cmd 60-10")
	Data = start_transaction("60 10 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 15 00")
	Result = checked('DF EE 25 02 00 10' in Data, "cmd 60-10, transaction result (DFEE25 = 0010)")
	if (Result):
		Result = '84 07 A0 00 00 00 98 08 40' in Data
		if (Result):
			DL.SetWindowText("green", "***** GET US Common Debit AID, A0000000980840 (VISA)")
		else:
			fail("***** NO US Common Debit AID, A0000000980840 (VISA)")

cancel()
######################################################################################################
DL.SendIOCommand("IDG", "04 09", 32000, 1)
time.sleep(2)

if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )
