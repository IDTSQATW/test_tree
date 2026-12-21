import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in applepay5-1-T.txt, command body, original frame)
SEQ = {
    "Get FW ver (29-00)": ("Get FW ver (29-00)", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "C7-33": ("C7-33", "C7 33", "56 69 56 4F 74 65 63 68 32 00 C7 33 00 00 1A 9B"),
    "ACT - VAS Only": ("ACT - VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 33 FE"),
    "ACT - VAS Only (Liteon)": ("ACT - VAS Only (Liteon)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 33 FE"),
    "ACT - VAS Only (Liteon) 00": ("ACT - VAS Only (Liteon) 00", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS OR Pay": ("ACT - VAS OR Pay", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS OR Pay (Liteon)": ("ACT - VAS OR Pay (Liteon)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS OR Pay (Liteon) 00": ("ACT - VAS OR Pay (Liteon) 00", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS AND Pay": ("ACT - VAS AND Pay", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS AND Pay (Liteon) DFEC40 = 01": ("ACT - VAS AND Pay (Liteon) DFEC40 = 01", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS AND Pay (Liteon) DFEC40 = 00": ("ACT - VAS AND Pay (Liteon) DFEC40 = 00", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - Pay Only": ("ACT - Pay Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - Pay Only (Liteon)": ("ACT - Pay Only (Liteon)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 00 00"),
    "ACT - VAS URL Only Protocol": ("ACT - VAS URL Only Protocol", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 00 00"),
    "ACT - VAS URL Only Protocol (Liteon)": ("ACT - VAS URL Only Protocol (Liteon)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2E 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 00 00"),
    "ACT - VAS Only (NEO2)": ("ACT - VAS Only (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 00 00"),
    "ACT - VAS OR Pay (NEO2)": ("ACT - VAS OR Pay (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 00 00"),
    "ACT - VAS AND Pay (NEO2)": ("ACT - VAS AND Pay (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 00 00"),
    "ACT - Pay Only (NEO2)": ("ACT - Pay Only (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 00 00"),
    "ACT - VAS URL Only Protocol (NEO2)": ("ACT - VAS URL Only Protocol (NEO2)", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 2A 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00 00 00"),
    "Set Merchant 1 - Blank": ("Set Merchant 1 - Blank", "04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D EC"),
    "Set Merchant 2 - Blank": ("Set Merchant 2 - Blank", "04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6B 09"),
    "Set Merchant 3 - Blank": ("Set Merchant 3 - Blank", "04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 96 A5"),
    "Set Merchant 4 - Blank": ("Set Merchant 4 - Blank", "04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 06 D3"),
    "Set Merchant 5 - Blank": ("Set Merchant 5 - Blank", "04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FB 7F"),
    "Set Merchant 6 - Blank": ("Set Merchant 6 - Blank", "04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DD 9A"),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E7 6F"),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 BD 5C"),
    "Get Merchant 4 ": ("Get Merchant 4", "03 11 04", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 04 56 3B"),
    "Set Poll Mode - Auto Poll": ("Set Poll Mode - Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Set Poll Mode - Poll On Demand": ("Set Poll Mode - Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "C7-A3 (KeySlot 00)": ("C7-A3 (KeySlot 00)", "C7 A3 01 00", "56 69 56 4F 74 65 63 68 32 00 C7 A3 00 02 01 00 B1 A5"),
    "C7-36 = 03": ("C7-36 = 03", "C7 36 03", "56 69 56 4F 74 65 63 68 32 00 C7 36 00 01 03 6C 97"),
    "60-16 Contact Set ICS Identification (02 = Default)": ("60-16 Contact Set ICS Identification (02 = Default)", "60 16 02", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 02 B3 FD"),
    "60-16 Contact Set ICS Identification (04)": ("60-16 Contact Set ICS Identification (04)", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
    "60-03 Contact Set Application Data (VISA)": ("60-03 Contact Set Application Data (VISA)", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 F3 97"),
    "60-06 Contact Set Terminal Data 2C": ("60-06 Contact Set Terminal Data 2C", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C C3 41"),
    "60-06 4C config": ("60-06 4C config", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C D4 28"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "VP3300_EXT": "56 50 33 33 30 30 20 45 58 54 20 4E 45 4F 20 76 31 2E",
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7 00 TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7 00 TDES (NEO2)": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Merchant 4 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get Merchant 4 response again": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04",
    "request payment response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 ?? 6A 82",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF 02 04 20 6A 80 04",
    "2 IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "2 IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 2A 00",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF EE 02 04 20 6A 80",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 20 6A 80 ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "2 IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 2A 00",
    "2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? ** ** ** ** ** ** ** ** 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
}
RX_ORDER = ["VP3300_EXT", "VP3300_liteon", "C7 00", "C7 00 TDES", "C7 00 TDES (NEO2)", "Set Merchant blank response", "Get Merchant 4 response", "Get Merchant 4 response again", "request payment response", "request payment response (NEO2)", "IDTECH ENCRYPTION YES card VAS response", "IDTECH ENCRYPTION YES card VAS URL response", "2 IDTECH ENCRYPTION YES card VAS response", "2 IDTECH ENCRYPTION YES card VAS URL response", "IDTECH ENCRYPTION YES card VAS response (NEO2)", "IDTECH ENCRYPTION YES card VAS response (NEO2)-2", "IDTECH ENCRYPTION YES card VAS URL response (NEO2)", "IDTECH ENCRYPTION YES card VAS URL response (NEO2)-2", "2 IDTECH ENCRYPTION YES card VAS response (NEO2)", "2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", "2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)"]

# =====================================================================
#  Docklight -> NGAT helper functions (auto generated, do not edit)
# =====================================================================
class _EmptyT(object):
    def __str__(self): return ""
    def __repr__(self): return "Empty"
    def __nonzero__(self): return False
    def __bool__(self): return False
    def __int__(self): return 0
    def __float__(self): return 0.0
EMPTY = _EmptyT()

def vb_isempty(x): return x is EMPTY

def vb_num(x):
    if x is EMPTY or x is None or x == "": return 0
    if x is True: return -1
    if x is False: return 0
    if isinstance(x, (int, long, float)): return x
    s = str(x).strip()
    try:
        if s.lower().startswith("&h"): return int(s[2:], 16)
        if "." in s: return float(s)
        return int(s)
    except Exception:
        return x

def _isnum(x):
    if isinstance(x, bool): return True
    if isinstance(x, (int, long, float)): return True
    return False

def _cmpv(a, b):
    if a is EMPTY: a = 0 if _isnum(b) else ""
    if b is EMPTY: b = 0 if _isnum(a) else ""
    if _isnum(a) and not _isnum(b):
        try: b = float(str(b))
        except Exception: a = str(a)
    elif _isnum(b) and not _isnum(a):
        try: a = float(str(a))
        except Exception: b = str(b)
    if a is True: a = -1
    if b is True: b = -1
    if a is False: a = 0
    if b is False: b = 0
    return a, b

def vb_eq(a, b): a, b = _cmpv(a, b); return a == b
def vb_ne(a, b): a, b = _cmpv(a, b); return a != b
def vb_lt(a, b): a, b = _cmpv(a, b); return a < b
def vb_gt(a, b): a, b = _cmpv(a, b); return a > b
def vb_le(a, b): a, b = _cmpv(a, b); return a <= b
def vb_ge(a, b): a, b = _cmpv(a, b); return a >= b

def truthy(x):
    if x is EMPTY or x is None: return False
    if isinstance(x, basestring):
        n = vb_num(x)
        if isinstance(n, basestring): return len(n) > 0
        return n != 0
    return bool(x)

def vb_and(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) and truthy(b)
    try: return int(vb_num(a)) & int(vb_num(b))
    except Exception: return truthy(a) and truthy(b)

def vb_or(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) or truthy(b)
    try: return int(vb_num(a)) | int(vb_num(b))
    except Exception: return truthy(a) or truthy(b)

def vb_add(a, b):
    if isinstance(a, basestring) and isinstance(b, basestring): return a + b
    return vb_num(a) + vb_num(b)

def vb_sub(a, b): return vb_num(a) - vb_num(b)

def vb_str(x):
    if x is True: return "True"
    if x is False: return "False"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return str(x)

def cat(*a): return "".join(vb_str(x) for x in a)
def vb_int(x): return int(vb_num(x))
def vb_fix(x): return int(vb_num(x))
def vb_float(x): return float(vb_num(x))
def vb_asc(x): return ord(str(x)[0])
def vb_len(x): return len(vb_str(x))
def vb_left(s, n): return vb_str(s)[:int(vb_num(n))]
def vb_right(s, n):
    n = int(vb_num(n)); s = vb_str(s)
    return s[-n:] if n > 0 else ""
def vb_mid(s, st, n=None):
    s = vb_str(s); st = int(vb_num(st)) - 1
    return s[st:] if n is None else s[st:st + int(vb_num(n))]
def vb_hex(x): return "%X" % int(vb_num(x))
def vb_trim(x): return vb_str(x).strip()
def vb_ltrim(x): return vb_str(x).lstrip()
def vb_rtrim(x): return vb_str(x).rstrip()
def vb_ucase(x): return vb_str(x).upper()
def vb_lcase(x): return vb_str(x).lower()
def vb_instr(a, b, c=None):
    if c is None: return vb_str(a).find(vb_str(b)) + 1
    return vb_str(b).find(vb_str(c), int(vb_num(a)) - 1) + 1
def vb_replace(s, a, b): return vb_str(s).replace(vb_str(a), vb_str(b))
def vb_split(s, d=" "): return vb_str(s).split(vb_str(d))
def vb_join(a, d=" "): return vb_str(d).join(vb_str(x) for x in a)
def vb_isnumeric(x): return not isinstance(vb_num(x), basestring)
def vb_rnd(*a):
    import random
    return random.random()
def vb_noop(*a): return None
def vb_timer():
    t = time.localtime()
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec + (time.time() % 1)
def vb_array(*a): return list(a)
def vb_ubound(a): return len(a) - 1
def vb_lbound(a): return 0
def vb_space(n): return " " * int(vb_num(n))
def vb_now(): return time.strftime("%Y/%m/%d %H:%M:%S")
def vb_sqr(x): return vb_num(x) ** 0.5
def vb_strreverse(x): return vb_str(x)[::-1]
def vb_dim(*n):
    if not n: return []
    if len(n) == 1: return [EMPTY] * (int(vb_num(n[0])) + 1)
    return [vb_dim(*n[1:]) for i in range(int(vb_num(n[0])) + 1)]
def vb_quit(*a): raise SystemExit()
def vb_unsupported(txt):
    warn("Docklight statement not converted: " + txt)
    return 0

# ---------------- log / dialogs ----------------
def log(*a):
    txt = "".join(vb_str(x) for x in a)
    for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Black", ln)

def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + vb_str(msg))

def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + vb_str(msg))

def pause(ms=0):
    time.sleep(vb_num(ms) / 1000.0)

def msgbox(text, flags=0, title=""):
    flags = int(vb_num(flags)) & 7
    text = vb_str(text)
    r = DL.ShowMessageBox(vb_str(title), text, 0)
    ok = (r == 1)
    if flags == 0: return 1
    if flags == 1: return 1 if ok else 2
    if flags in (3, 4): return 6 if ok else 7
    if flags == 5: return 4 if ok else 2
    return 1 if ok else 2

def inputbox(prompt, title="", default=""):
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(vb_str(prompt), vb_str(title), vb_str(default), -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + vb_str(default))
        return default

def StepPrompt(txt):
    log(txt)
    msgbox(txt, 0, "Test Step")

def MyDebug(txt):
    log(txt, " = ", result)

def ReverseResult(x):
    global result
    if vb_eq(x, 1): result = 0
    elif vb_eq(x, 0): result = 1

_step = [0]
def PrintMyResult(x):
    _step[0] = _step[0] + 1
    if (not truthy(x)) or vb_ne(errCnt, 0):
        fail("Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- Docklight send / receive emulation ----------------
_last = {"tid": None, "name": "", "rsp": [], "tx": [], "rxname": "", "rx": [], "ms": None}

try:
    import clr
    from System.Diagnostics import Stopwatch as _SW
    _sw = _SW.StartNew()
    def _now_ms(): return _sw.Elapsed.TotalMilliseconds
except Exception:
    def _now_ms(): return time.time() * 1000.0

def _norm(name):
    return " ".join(vb_str(name).split()).lower()

def _find_seq(name):
    name = vb_str(name)
    if name in SEQ: return name
    n = _norm(name)
    for k in SEQ:
        if _norm(k) == n: return k
    return None

def _find_rx(name):
    name = vb_str(name)
    if name in RX: return name
    n = _norm(name)
    for k in RX:
        if _norm(k) == n: return k
    return None

def _param_bytes(param, fmt):
    fmt = vb_str(fmt).upper() if fmt is not None else "A"
    p = vb_str(param)
    if fmt == "D":
        return ["%02X" % (int(x) & 0xFF) for x in p.split()]
    if fmt == "H":
        return [x.upper().zfill(2) for x in p.split()]
    return ["%02X" % ord(c) for c in p]

def _resp_list():
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            break
        out.append(" ".join(vb_str(r).upper().split()))
    return out

def _bytes(r):
    h = "".join(vb_str(r).split())
    return [h[i:i + 2] for i in range(0, len(h), 2)]

def _match(resp, pat):
    import re
    rx = ""
    for tk in pat.split():
        if tk == "??": rx += "[0-9A-F]{2} ?"
        elif tk == "**": rx += "(?:[0-9A-F]{2} ?)?"
        else: rx += re.escape(tk) + " ?"
    return re.search(rx, resp + " ") is not None

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = None
    if (name is None or vb_str(name).strip() == "") and param is not None:
        key = "RAW " + " ".join(vb_str(param).upper().split())
        if key not in SEQ: key = None
    else:
        key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, tmpl, frame = SEQ[key]
    body = tmpl
    if "??" in tmpl and key[:4] != "RAW ":
        pb = _param_bytes(param, fmt) if param is not None else []
        out = []
        for b in tmpl.split():
            if b == "??":
                out.append(pb.pop(0) if pb else "00")
            else:
                out.append(b)
        body = " ".join(out)
    hdr = "56 69 56 4F 74 65 63 68 32 00".split()
    bb = body.split()
    ln = len(bb) - 2
    _last["tx"] = hdr + bb[:2] + ["%02X" % (ln >> 8), "%02X" % (ln & 0xFF)] + bb[2:] + ["00", "00"]
    _last["txname"] = key
    if "DL_OnSend" in globals():
        try: DL_OnSend()
        except Exception as e: warn("DL_OnSend: " + str(e))
    t0 = _now_ms()
    if body != tmpl:
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, ms=ms)
    if "DL_OnReceive" in globals():
        for r in rsp:
            nm = ""
            for k in RX_ORDER:
                if _match(r, RX[k]):
                    nm = k
                    break
            if nm:
                _last["rxname"] = nm
                _last["rx"] = _bytes(r)
                try: DL_OnReceive()
                except Exception as e: warn("DL_OnReceive: " + str(e))
    return ok

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: checks the responses of the last sent TID"""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    if _last["tid"] is None:
        DL.SetWindowText("Orange", "No command sent before waiting for [" + key + "]")
        return 0
    rsp = _last["rsp"]
    hit = [i for i, r in enumerate(rsp) if _match(r, pat)]
    idx = hit[0] if hit else 0
    ok = DL.Check_RXResponse(idx, pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        # response time is NOT enforced (only the data is checked)
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

def reset(*a):
    return None

def rx_peek(pos, fmt=None):
    b = _last.get("rx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0

def rx_name(): return _last.get("rxname", "")
def rx_data(fmt=None): return " ".join(_last.get("rx", []))
def tx_peek(pos, fmt=None):
    b = _last.get("tx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0
def tx_name(): return _last.get("txname", "")
def tx_data(fmt=None): return " ".join(_last.get("tx", []))
def rx_count(*a): return len(_last.get("rsp", []))

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from applepay5-1-T.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "applepay5-1-T"
countf = EMPTY
liteoncheck = EMPTY
nsredcheck = EMPTY
TD = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay5-1-T")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    nsredcheck = msgbox("Is this NSRED project?", 4)
    countf = 0
    send("Set Poll Mode - Poll On Demand")
    pause(200)
    TD = inputbox(cat("Which CT terminal data do u want to load?", "\r\n", "1 -- 2C", "\r\n", "2 -- 4C"), 0)
    if vb_eq(TD, 1):
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification = 02")
        send("60-16 Contact Set ICS Identification (02 = Default)")
        pause(200)
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data: 2C")
        send("60-06 Contact Set Terminal Data 2C")
        pause(200)
    elif vb_eq(TD, 2):
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification = 04")
        send("60-16 Contact Set ICS Identification (04)")
        pause(200)
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data: 4C")
        send("60-06 4C config")
        pause(200)
    log("\r\n")
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    pause(200)
    if vb_eq(nsredcheck, 6):
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- C7-36 = 03")
            send("C7-36 = 03", tmo=2000)
            result = wait("C7 00", 1, 2000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- data key type = TDES")
        send("C7-33", tmo=1000)
        result = wait("C7 00 TDES", 1, 1000)
        if vb_eq(result, 0):
            send("C7-A3 (KeySlot 00)", tmo=1500)
            result = wait("C7 00 TDES (NEO2)", 1, 1500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get FW ver (29-00)")
        send("Get FW ver (29-00)", tmo=600)
        liteoncheck = wait("VP3300_liteon", 1, 600)
        if vb_eq(liteoncheck, 1):
            readerType = "VP3300_liteon"
            log("Reader for VP3300 Liteon")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
        send(" Set Merchant 4 - pass.com.apple.wallet.dev_Panera ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
    else:
        log(cat("\r\n", "\r\n"))
        log("*** Please load data key (TDES type) and enabled encryption (03) by manual first...")
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get Merchant 4  ")
        send(" Get Merchant 4  ", tmo=10000)
        result = wait("Get Merchant 4 response", 1, 10000)
    if vb_ne(result, 0):
        log(cat("\r\n", "============================================================Panera Bread card", "\r\n"))
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS Only")
        if vb_ne(readerType, "NEO2"):
            send("ACT - VAS Only", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS Only (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        if vb_eq(readerType, "VP3300_liteon"):
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS Only *** DFEC40 = 01 (normal)")
            send("ACT - VAS Only (Liteon)", tmo=10000)
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS Only *** DFEC40 = 00 (Payment Continue)")
            send("ACT - VAS Only (Liteon) 00", tmo=10000)
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS OR Pay ")
        if vb_ne(readerType, "NEO2"):
            send("ACT - VAS OR Pay", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS OR Pay (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        if vb_eq(readerType, "VP3300_liteon"):
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS OR Pay *** DFEC40 = 01 (normal)")
            send("ACT - VAS OR Pay (Liteon)", tmo=10000)
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS OR Pay *** DFEC40 = 00 (Payment Continue)")
            send("ACT - VAS OR Pay (Liteon) 00", tmo=10000)
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS AND Pay ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS AND Pay (Liteon) DFEC40 = 01", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS AND Pay", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS AND Pay (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        if vb_eq(readerType, "VP3300_liteon"):
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS AND Pay ***  DFEC40 = 00 (Payment Continue)")
            send("ACT - VAS AND Pay (Liteon) DFEC40 = 00", tmo=10000)
            result = wait("request payment response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
            pause(1000)
            msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
            reset()
            log("\r\n")
            log("--- ACT - VAS AND Pay ***  w/o DFEC40 (deafult = Payment Continue)")
            send("ACT - VAS AND Pay", tmo=10000)
            result = wait("request payment response", 1, 10000)
            if vb_eq(result, 0):
                countf = vb_add(countf, 1)
                log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - Pay Only ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - Pay Only (Liteon)", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - Pay Only", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - Pay Only (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("request payment response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("request payment response (NEO2)", 1, 10000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS URL Only Protocol ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS URL Only Protocol (Liteon)", tmo=3000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS URL Only Protocol", tmo=3000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS URL Only Protocol (NEO2)", tmo=3000)
        if vb_ne(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS URL response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 1, 1500)
            if vb_eq(result, 0):
                result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        reset()
        log("\r\n")
        log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
        send(" Set Merchant 4 - pass.com.apple.wallet.panera w/URL ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        reset()
        log("\r\n")
        log("--- Get Merchant 4  ")
        send(" Get Merchant 4  ", tmo=10000)
        result = wait("Get Merchant 4 response again", 1, 10000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        log(cat("\r\n", "============================================================Panera Bread card", "\r\n"))
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS Only ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS Only (Liteon)", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS Only", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS Only (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS OR Pay ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS OR Pay (Liteon)", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS OR Pay", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS OR Pay (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS AND Pay ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS AND Pay (Liteon) DFEC40 = 01", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS AND Pay", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS AND Pay (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - Pay Only ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - Pay Only (Liteon)", tmo=10000)
            if vb_eq(readerType, "GR"):
                send("ACT - Pay Only", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - Pay Only (NEO2)", tmo=10000)
        if vb_ne(readerType, "NEO2"):
            result = wait("request payment response", 1, 10000)
        if vb_eq(readerType, "NEO2"):
            result = wait("request payment response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        pause(1000)
        msgbox("Click OK --> Tap iPhone (Panera Bread card)", 0)
        reset()
        log("\r\n")
        log("--- ACT - VAS URL Only Protocol ")
        if vb_ne(readerType, "NEO2"):
            if vb_eq(readerType, "VP3300_liteon"):
                send("ACT - VAS URL Only Protocol (Liteon)", tmo=2000)
            if vb_eq(readerType, "GR"):
                send("ACT - VAS URL Only Protocol", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("ACT - VAS URL Only Protocol (NEO2)", tmo=2000)
        if vb_ne(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS URL response", 1, 2000)
        if vb_eq(readerType, "NEO2"):
            result = wait("2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 1, 10000)
        if vb_eq(result, 0):
            countf = vb_add(countf, 1)
            log(cat("\r\n", "** FAIL **"))
        if vb_ne(countf, 0):
            result = 0
        else:
            result = 1
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
