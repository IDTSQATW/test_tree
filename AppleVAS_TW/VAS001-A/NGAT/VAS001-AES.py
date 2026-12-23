# VAS001-AES: converted from VAS001-AES.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in VAS001-AES.txt
TIDS = {
    "Get Data Encryption (C7-37)": "Get Data Encryption (C7-37)",
    "Erase All Keys": "Erase All Keys",
    "1-use AES to encrypt (C7-32)": "1-use AES to encrypt (C7-32)",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "Data Encryption Enable (C7-36)": "Data Encryption Enable (C7-36)",
    "Set AID (ISIS)": "Set AID (ISIS)",
    "Get AID (ISIS)": "Get AID (ISIS)",
    "Turn On ISIS": "Turn On ISIS",
    "------- Misc -----------------------": "------- Misc -----------------------",
    "reset to default": "reset to default",
    "Ping": "Ping",
    "One beep all led on": "One beep all led on",
    "Cancel Transaction": "Cancel Transaction",
    "Get Transaction Result": "Get Transaction Result",
    "ACT- VAS Only, Non Ex": "ACT- VAS Only, Non Ex",
    "ACT- VAS and Pay, Non Ex": "ACT- VAS and Pay, Non Ex",
    "ACT- VAS or Pay, Non Ex": "ACT- VAS or Pay, Non Ex",
    "ACT- Pay only, Non Ex": "ACT- Pay only, Non Ex (2)",
    "ACT- VAS Only, Ex set": "ACT- VAS Only, Ex set",
    "ACT- VAS and Pay,  Ex set": "ACT- VAS and Pay, Ex set",
    "ACT- VAS or Pay, Ex set": "ACT- VAS or Pay, Ex set",
    "ACT- Pay only, Ex set": "ACT- Pay only, Ex set",
    "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment": "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment",
    "E-ACT- VAS Only ": "E-ACT- VAS Only",
    "E-ACT (SMART TAP only)": "E-ACT (SMART TAP only)",
    "E-ACT (SMART TAP only, NO Pay)": "E-ACT (SMART TAP only, NO Pay)",
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.",
    "--------------------------------------------------------------------------------------------------------------": "--------------------------------------------------------------------------------------------------------------",
    "-----------------------------------------------Apple Vas-----------------------------------------------": "-----------------------------------------------Apple Vas-----------------------------------------------",
    "Activate Transaction w/ Amt Auth = 0.01": "Activate Transaction w/ Amt Auth = 0.01",
    "ACTAmt= 0.01 FFEE06 9F22 9F26": "ACTAmt= 0.01 FFEE06 9F22 9F26",
    "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B": "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B",
    "ACT - VAS Only": "ACT - VAS Only",
    "ACT - VAS Only (NEO2)": "ACT - VAS Only (NEO2)",
    "ACT - VAS OR Pay": "ACT - VAS OR Pay",
    "ACT - VAS AND Pay": "ACT - VAS AND Pay",
    "ACT - Pay Only": "ACT - Pay Only",
    "ACT - VAS URL Only Protocol": "ACT - VAS URL Only Protocol",
    "ACT - VAS Only - Beeps & Silent CommErr": "ACT - VAS Only - Beeps & Silent CommErr",
    "ACT - VAS OR Pay - Beeps & Silent CommErr": "ACT - VAS OR Pay - Beeps & Silent CommErr",
    "ACT - VAS AND Pay - Beeps & Silent CommErr": "ACT - VAS AND Pay - Beeps & Silent CommErr",
    "ACT - Pay Only -  Beeps & Silent CommErr": "ACT - Pay Only - Beeps & Silent CommErr",
    "ACT - VAS Only URL Protocol -  Beeps & Silent CommErr": "ACT - VAS Only URL Protocol - Beeps & Silent CommErr",
    "Clear Merchant 1": "Clear Merchant 1",
    "Clear Merchant 2": "Clear Merchant 2",
    "Clear Merchant 3": "Clear Merchant 3",
    "Clear Merchant 4": "Clear Merchant 4",
    "Clear Merchant 5": "Clear Merchant 5",
    "Clear Merchant 6": "Clear Merchant 6",
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest",
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL": "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL",
    "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is": "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is",
    "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks": "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks",
    "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL": "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "Set Merchant 4 - pass.com.apple.wallet.dev_Panera",
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": "Set Merchant 4 - pass.com.apple.wallet.panera w/URL",
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1": "Set Merchant 5 - pass.com.coke.mycokerewards.test1",
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL": "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL",
    "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest": "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest",
    "Get Merchant 1 ": "Get Merchant 1",
    "Get Merchant 2 ": "Get Merchant 2",
    "Get Merchant 3 ": "Get Merchant 3",
    "Get Merchant 4 ": "Get Merchant 4",
    "Get Merchant 5 ": "Get Merchant 5",
    "Get Merchant 6 ": "Get Merchant 6",
    "Set Baudrate to 115200": "Set Baudrate to 115200",
    "BC Enable": "BC Enable",
    "BC Disable": "BC Disable",
    "Get ViVOpay Module Version ": "Get ViVOpay Module Version",
    "Reset All Parameters Default (04-09)": "Reset All Parameters Default (04-09)",
    "Set Poll Mode - Auto Poll": "Set Poll Mode - Auto Poll",
    "Set Poll Mode - Poll On Demand": "Set Poll Mode - Poll On Demand",
    "Set EMV Parameters - Disable Burst FF F7 01 00": "Set EMV Parameters - Disable Burst FF F7 01 00",
    "Set EMV Parameters - Enable Burst FF F7 01 01": "Set EMV Parameters - Enable Burst FF F7 01 01",
    "Get Parameters": "Get Parameters",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Generic 04-xx + resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get pass.com.apple.wallet.vas.test_Starbucks resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
    "Get pass.com.apple.wallet.panera resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get pass.com.apple.wallet.panera w/URL resp": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "Vas only resp": "56 69 56 4F 74 65 63 68 32 00 02 57",
    "9F25 - Panera Bread": "9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "9F27 - Vas data generic resp": "9F 27",
    "Payment resp": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Amazon visa pan in track 1 resp": "42 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Amazon visa pan in track 2 resp": "25 34 30 35 34 34 38 30 31 33 30 36 36 35 30 32 30",
    "Visa AID resp": "84 07 A0 00 00 00 03 10 10",
    "9F39 CL MSD resp": "9F 39 01 91",
    "Payment AID tag 84 generic resp": "84 ?? A0 00 00",
    "DFEE26": "DF EE 26 01 C3",
    "DFEE26 (NEO2)": "DF EE 26",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in VAS001-AES.txt
COMMANDS = {
    "Get Data Encryption (C7-37)": ("C7 37", 2000),
    "Erase All Keys": ("83 00", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 5000),
    "Set AID (ISIS)": ("04 02 FF E4 01 00 9F 06 09 A0 00 00 04 85 10 01 01 01 FF E1 01 00 FF E5 01 10 FF E2 01 17 FF E7 01 00 FF E8 01 03", 5000),
    "Get AID (ISIS)": ("03 04 9F 06 09 A0 00 00 04 85 10 01 01 01", 5000),
    "Turn On ISIS": ("04 00 FF F3 02 1B FF", 5000),
    "------- Misc -----------------------": ("18 01", 5000),
    "reset to default": ("04 09", 5000),
    "Ping": ("18 01", 5000),
    "One beep all led on": ("01 02 FF 01 FF 01", 5000),
    "Cancel Transaction": ("05 01", 5000),
    "Get Transaction Result": ("03 00", 5000),
    "ACT- VAS Only, Non Ex": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", 5000),
    "ACT- VAS and Pay, Non Ex": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01", 5000),
    "ACT- VAS or Pay, Non Ex": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00", 5000),
    "ACT- Pay only, Non Ex": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03", 5000),
    "ACT- Pay only, Non Ex (2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03", 5000),
    "ACT- VAS Only, Ex set": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", 5000),
    "ACT- VAS and Pay, Ex set": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01", 5000),
    "ACT- VAS or Pay, Ex set": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00", 5000),
    "ACT- Pay only, Ex set": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 0B 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 03", 5000),
    "ACT- VAS Only, Ex set + smartPay pre PPSE w/o payment": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 3F DF 50 08 18 0B 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 21 DF 11 07 20 11 05 19 08 00 30 DF 12 02 01 00 DF 31 04 55 66 77 01 DF 32 04 88 77 66 55 DF 33 01 F0", 5000),
    "E-ACT- VAS Only": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 17 DF 50 04 18 03 00 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", 5000),
    "E-ACT (SMART TAP only)": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 03 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "E-ACT (SMART TAP only, NO Pay)": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 32 DF 50 04 17 02 01 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 0B 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "E-ACT- VAS & AndroidPay (VAS Only), Ex, Pay disabled, Ex means the Exclusive bit is set in DF50.": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0A 00 00 17 02 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "E-ACT- VAS & AndroidPay (VAS or Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 00 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "E-ACT- VAS & AndroidPay (VAS&Pay), Ex, Pay Enabled, Ex means the Exclusive bit is set in DF50.": ("02 20 2E E0 07 00 00 01 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 01 46 DF 50 08 18 0B 00 00 17 03 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 01 DF 47 28 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 31 04 99 68 39 61 DF 32 04 88 77 66 55 DF 54 04 12 63 19 70 DF 33 01 F0", 5000),
    "--------------------------------------------------------------------------------------------------------------": ("18 01", 5000),
    "-----------------------------------------------Apple Vas-----------------------------------------------": ("18 01", 5000),
    "Activate Transaction w/ Amt Auth = 0.01": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00", 5000),
    "ACTAmt= 0.01 FFEE06 9F22 9F26": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 0C 9F 22 02 01 00 9F 26 04 00 00 00 02", 5000),
    "ACTAmt= 0.01 FFEE06 9F22 9F26 9F2B": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 14 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00", 5000),
    "ACT - VAS Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 32000),
    "ACT - VAS Only (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 32000),
    "ACT - VAS OR Pay": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS AND Pay": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - Pay Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS URL Only Protocol": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 5000),
    "ACT - VAS Only - Beeps & Silent CommErr": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07", 5000),
    "ACT - VAS OR Pay - Beeps & Silent CommErr": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS AND Pay - Beeps & Silent CommErr": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - Pay Only - Beeps & Silent CommErr": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 5000),
    "ACT - VAS Only URL Protocol - Beeps & Silent CommErr": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 5000),
    "Clear Merchant 1": ("04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 2": ("04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 3": ("04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 4": ("04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 5": ("04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Clear Merchant 6": ("04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": ("04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL": ("04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is": ("04 11 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks": ("04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL": ("04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1": ("04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL": ("04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest": ("04 11 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "Get Merchant 1": ("03 11 01", 5000),
    "Get Merchant 2": ("03 11 02", 5000),
    "Get Merchant 3": ("03 11 03", 10000),
    "Get Merchant 4": ("03 11 04", 10000),
    "Get Merchant 5": ("03 11 05", 5000),
    "Get Merchant 6": ("03 11 06", 5000),
    "Set Baudrate to 115200": ("30 01 05", 5000),
    "BC Enable": ("04 00 DF 59 01 01", 5000),
    "BC Disable": ("04 00 DF 59 01 00", 5000),
    "Get ViVOpay Module Version": ("09 20", 5000),
    "Reset All Parameters Default (04-09)": ("04 09", 5000),
    "Set Poll Mode - Auto Poll": ("01 01 00", 5000),
    "Set Poll Mode - Poll On Demand": ("01 01 01", 5000),
    "Set EMV Parameters - Disable Burst FF F7 01 00": ("04 00 FF F7 01 00", 5000),
    "Set EMV Parameters - Enable Burst FF F7 01 01": ("04 00 FF F7 01 01", 5000),
    "Get Parameters": ("03 02", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


result = 1
errCnt = 0
countf = 0
errFlg = 0
prompt2 = ""

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("get dukpt type", 2000)
            pause(500)

            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")

def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VAS001-AES")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    precondition()

    if result:
        loadkey_D()

    if result:
        log("--- Get DUKPT Key Encryption Type... (AES)")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("get dukpt type", 1000)

if result:
    log("--- Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("C7-37 resp", 2000)
else:
    countf = countf + 1
errFlg = 0

if result:
    log("--- Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks ")
    send("Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks")
    result = wait("Generic 04-xx + resp", 10000)

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
    send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL")
    result = wait("Generic 04-xx + resp", 10000)

if result:
    log("--- Get Merchant 3  ")
    send("Get Merchant 3 ")
    result = wait("Get pass.com.apple.wallet.vas.test_Starbucks resp", 10000)

if result:
    log("--- Get Merchant 4  ")
    send("Get Merchant 4 ")
    result = wait("Get pass.com.apple.wallet.panera w/URL resp", 10000)

if result:
    prompt2 = "Click OK --> Present iPhone w/ pass for Panera Bread..."
    result = message(prompt2, "Acivate Transaction")

if result:
    log("--- ACT - VAS Only *** %s" % readerType)

    if readerType != "NEO2":
        send(" ACT - VAS Only")

    if readerType == "NEO2":
        send(" ACT - VAS Only (NEO2)")
    result = wait("Vas only resp", 32000)
    pause(1000)

    if result:
        result = wait("9F25 - Panera Bread", 2000)

        if not result:
            log("9F25 is either missing or having a wrong value")
            errFlg = errFlg + 1
            result = 1

    if result:
        result = wait("9F27 - Vas data generic resp", 2000)

        if not result:
            log("9F27 is either missing or having a wrong value")
            errFlg = errFlg + 1
            result = 1

    if result:
        if readerType != "NEO2":
            result = wait("DFEE26", 2000)

        if readerType == "NEO2":
            result = wait("DFEE26 (NEO2)", 2000)

        if not result:
            log("DFEE26 is either missing or having a wrong value")
            errFlg = errFlg + 1
            result = 1

    if result:
        result = wait("Payment AID tag 84 generic resp", 1000)

        if result:
            log("Unexpected payment data may come up! Please analyze the data log for conclusion.")
            errFlg = errFlg + 1
        else:
            result = 1

if not result or errFlg:
    result = 0
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
