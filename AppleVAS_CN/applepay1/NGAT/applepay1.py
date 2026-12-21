import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in applepay1.txt, command body, original frame)
SEQ = {
    "ACT - VAS Only": ("ACT - VAS Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 CF 40"),
    "ACT - Pay Only": ("ACT - Pay Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 AC 05"),
    "ACT - VAS OR Pay": ("ACT - VAS OR Pay", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 09 CA"),
    "ACT - VAS AND Pay": ("ACT - VAS AND Pay", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 6A 8F"),
    "ACT - VAS URL Only Protocol": ("ACT - VAS URL Only Protocol", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 EE 50"),
    "ACT - VAS Only - Beeps & Silent CommErr": ("ACT - VAS Only - Beeps & Silent CommErr", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07 09 20"),
    "ACT - VAS OR Pay - Beeps & Silent CommErr": ("ACT - VAS OR Pay - Beeps & Silent CommErr", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03 EA 4B"),
    "ACT - Pay Only -  Beeps & Silent CommErr": ("ACT - Pay Only - Beeps & Silent CommErr", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 07", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 07 65 6A"),
    "ACT - VAS AND Pay - Beeps & Silent CommErr": ("ACT - VAS AND Pay - Beeps & Silent CommErr", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07 EF AC"),
    "ACT - VAS Only URL Protocol -  Beeps & Silent CommErr": ("ACT - VAS Only URL Protocol - Beeps & Silent CommErr", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 06", "56 69 56 4F 74 65 63 68 32 00 02 01 00 29 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 06 30 28"),
    "Set Merchant 1 - Blank": ("Set Merchant 1 - Blank", "04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4D EC"),
    "Set Merchant 2 - Blank": ("Set Merchant 2 - Blank", "04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6B 09"),
    "Set Merchant 3 - Blank": ("Set Merchant 3 - Blank", "04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 96 A5"),
    "Set Merchant 4 - Blank": ("Set Merchant 4 - Blank", "04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 06 D3"),
    "Set Merchant 5 - Blank": ("Set Merchant 5 - Blank", "04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 FB 7F"),
    "Set Merchant 6 - Blank": ("Set Merchant 6 - Blank", "04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DD 9A"),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest": ("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest", "04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 25 B1"),
    "Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL": ("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL", "04 11 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 91 0C"),
    "Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is": ("Set Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is", "04 11 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E1 9C"),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 E7 6F"),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 BD 5C"),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1": ("Set Merchant 5 - pass.com.coke.mycokerewards.test1", "04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 73 AC"),
    "Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL": ("Set Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL", "04 11 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 F1 0C"),
    "Set Merchant 6 - pass.com.apple.wallet.vas.prodtest": ("Set Merchant 6 - pass.com.apple.wallet.vas.prodtest", "04 11 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B5 C7"),
    "Get Merchant 1 ": ("Get Merchant 1", "03 11 01", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 01 F3 6B"),
    "Get Merchant 2 ": ("Get Merchant 2", "03 11 02", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 02 90 5B"),
    "Get Merchant 3 ": ("Get Merchant 3", "03 11 03", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 03 B1 4B"),
    "Get Merchant 4 ": ("Get Merchant 4", "03 11 04", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 04 56 3B"),
    "Get Merchant 5 ": ("Get Merchant 5", "03 11 05", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 05 77 2B"),
    "Get Merchant 6 ": ("Get Merchant 6", "03 11 06", "56 69 56 4F 74 65 63 68 32 00 03 11 00 01 06 14 1B"),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks": ("Set Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks", "04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 06 00"),
    "Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL": ("Set Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL", "04 11 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 11 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C5 EF"),
    "Set Poll Mode - Auto Poll": ("Set Poll Mode - Auto Poll", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Set Poll Mode - Poll On Demand": ("Set Poll Mode - Poll On Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY": ("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 03 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 41 05 70 02 00 00 01 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 80", "56 69 56 4F 74 65 63 68 32 00 02 01 00 5D 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 03 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 41 05 70 02 00 00 01 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 80 F6 A8"),
    "Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS": ("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 03 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 20", "56 69 56 4F 74 65 63 68 32 00 02 01 00 5D 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 03 FF EE 01 33 DF 50 04 17 02 01 00 DF 47 29 DF 31 04 99 99 99 99 DF 32 04 88 77 66 55 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 00 DF 33 01 20 5F 23"),
    "Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS": ("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 01 5B DF 50 04 17 02 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A0", "56 69 56 4F 74 65 63 68 32 00 02 01 00 85 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 01 5B DF 50 04 17 02 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A0 2B 3A"),
    "Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS": ("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "02 01 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 01 5B DF 50 04 17 05 00 01 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8", "56 69 56 4F 74 65 63 68 32 00 02 01 00 85 0A 9F 02 06 00 00 00 00 15 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 01 5B DF 50 04 17 05 00 01 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8 69 5D"),
    "ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS": ("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "02 01 0A 9F 02 06 00 00 00 00 00 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 FF EE 01 5B DF 50 04 17 03 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8", "56 69 56 4F 74 65 63 68 32 00 02 01 00 85 0A 9F 02 06 00 00 00 00 00 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00 FF EE 01 5B DF 50 04 17 03 01 00 DF 47 51 DF 31 08 99 99 99 99 88 88 88 88 DF 32 20 30 31 32 33 34 35 36 37 38 39 41 42 43 44 45 46 46 45 44 43 42 41 39 38 37 36 35 34 33 32 31 30 DF 41 05 70 02 00 00 01 DF 54 05 12 63 19 70 11 DF 11 07 20 11 09 28 12 00 30 DF 12 02 01 20 DF 33 01 A8 D6 02"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34": ("Raw 01 01 01", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 17 FF B9 2E": ("Raw 04 00 FF F3 02 17 FF", "04 00 FF F3 02 17 FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 17 FF B9 2E"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte)
RX = {
    "Get Merchant 1 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2B B2",
    "Get Merchant 2 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CE 94",
    "Get Merchant 3 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 62 69",
    "Get Merchant 4 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 14 F9",
    "Get Merchant 5 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B8 04",
    "Get Merchant 6 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5D 22",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 29 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 09 20 6A 82 01 DF EE 26 01 01 37 3E",
    "Android response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 67 00 00 00",
    "Master responseFFEE03": "56 69 56 4F 74 65 63 68 32 00 02 23 01 86 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Master responseFFEE02": "56 69 56 4F 74 65 63 68 32 00 02 23 01 86 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Android pay again": "",
    "apple pay Android pay fail": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 39 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "FF EE 03 NO PAYMENT apple pay Android pay": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 2E 20 6A 82 01 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "FF EE 02 NO PAYMENT apple pay Android pay": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 2E 20 6A 82 01 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 ?? ??",
    "Test7 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 6D 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test8 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 69 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test9 Android res": "56 69 56 4F 74 65 63 68 32 00 02 00 00 91 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Test10 Android res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "Test11 Android res": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 80 00 00 00 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "Master response": "56 69 56 4F 74 65 63 68 32 00 02 23 01",
}
RX_ORDER = ["Get Merchant 1 blank response", "Get Merchant 2 blank response", "Get Merchant 3 blank response", "Get Merchant 4 blank response", "Get Merchant 5 blank response", "Get Merchant 6 blank response", "Set Merchant blank response", "VAS fail response", "request payment response", "Android response", "Master responseFFEE03", "Master responseFFEE02", "Android pay again", "apple pay Android pay fail", "FF EE 03 NO PAYMENT apple pay Android pay", "FF EE 02 NO PAYMENT apple pay Android pay", "Test7 Android res", "Test8 Android res", "Test9 Android res", "Test10 Android res", "Test11 Android res", "Master response"]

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

# ---------------- step failure tracking (NGAT addition) ----------------
failed_steps = []

def step_fail(step, card):
    # Docklight stops at the first failed step (every step is gated by "If result <> 0");
    # name the failed step and card in red so the operator sees where it stopped
    txt = "[" + step + "]"
    if card:
        txt = txt + " (" + card + ")"
    failed_steps.append(txt)
    DL.SetWindowText("Red", "***** FAIL ***** " + txt + " - remaining steps skipped")

# =====================================================================
#  Converted from applepay1.pts (AppleVAS_CN)
#  Modelled on AppleVAS_TW\applepay1-1\NGAT\applepay1-1.py
#  Every step is gated by 'If result <> 0' in Docklight: the test stops at the first failure.
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
ProjectName = "applepay1"
i = EMPTY
v2StsCode = EMPTY
prompt1 = EMPTY
prompt2 = EMPTY
prompt3 = EMPTY
prompt4 = EMPTY
prompt5 = EMPTY
prompt6 = EMPTY
prompt7 = EMPTY
prompt8 = EMPTY
prompt9 = EMPTY
prompt10 = EMPTY
prompt11 = EMPTY
prompt12 = EMPTY
prompt13 = EMPTY
prompt14 = EMPTY
prompt15 = EMPTY
prompt16 = EMPTY
prompt17 = EMPTY
prompt18 = EMPTY
prompt19 = EMPTY
prompt20 = EMPTY
prompt21 = EMPTY
prompt22 = EMPTY
prompt23 = EMPTY
prompt24 = EMPTY
prompt25 = EMPTY
prompt26 = EMPTY
prompt27 = EMPTY
prompt28 = EMPTY
prompt29 = EMPTY
prompt30 = EMPTY
prompt31 = EMPTY
prompt32 = EMPTY
prompt33 = EMPTY
prompt34 = EMPTY
prompt35 = EMPTY
prompt36 = EMPTY
prompt37 = EMPTY
prompt38 = EMPTY
prompt39 = EMPTY
prompt40 = EMPTY
prompt41 = EMPTY
prompt42 = EMPTY
prompt43 = EMPTY
prompt44 = EMPTY
prompt45 = EMPTY
prompt46 = EMPTY
prompt47 = EMPTY
prompt48 = EMPTY
prompt49 = EMPTY
prompt50 = EMPTY
prompt51 = EMPTY
prompt52 = EMPTY
prompt53 = EMPTY
prompt54 = EMPTY
prompt55 = EMPTY
prompt56 = EMPTY
prompt57 = EMPTY
prompt58 = EMPTY
prompt59 = EMPTY
prompt60 = EMPTY
prompt70 = EMPTY
prompt71 = EMPTY
prompt72 = EMPTY
prompt73 = EMPTY
prompt74 = EMPTY
prompt75 = EMPTY
prompt76 = EMPTY
prompt77 = EMPTY
prompt78 = EMPTY
prompt79 = EMPTY
prompt90 = EMPTY
prompt91 = EMPTY
prompt92 = EMPTY
prompt93 = EMPTY
prompt94 = EMPTY
prompt95 = EMPTY
prompt96 = EMPTY
prompt97 = EMPTY
prompt98 = EMPTY
prompt99 = EMPTY
prompt100 = EMPTY
prompt101 = EMPTY
prompt102 = EMPTY
prompt103 = EMPTY
prompt104 = EMPTY
prompt112 = EMPTY
prompt113 = EMPTY
prompt114 = EMPTY
prompt115 = EMPTY
prompt116 = EMPTY
prompt124 = EMPTY
prompt125 = EMPTY
prompt126 = EMPTY
prompt127 = EMPTY
prompt128 = EMPTY
prompt136 = EMPTY
prompt137 = EMPTY
prompt138 = EMPTY
prompt139 = EMPTY
prompt140 = EMPTY
prompt148 = EMPTY
prompt149 = EMPTY
prompt150 = EMPTY
prompt151 = EMPTY
prompt159 = EMPTY
prompt160 = EMPTY
prompt161 = EMPTY
prompt162 = EMPTY
prompt163 = EMPTY
prompt164 = EMPTY
prompt166 = EMPTY
prompt167 = EMPTY
prompt168 = EMPTY
prompt169 = EMPTY
prompt170 = EMPTY
prompt266 = EMPTY
prompt267 = EMPTY
prompt268 = EMPTY
prompt269 = EMPTY
prompt270 = EMPTY

def DL_OnReceive():
    global v2StsCode
    v2StsCode = rx_peek(12, "H")
    log(cat("\r\n", "v2StsCode = ", v2StsCode, "\r\n"))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay1")
try:
    v2StsCode = 255
    pause(500)
    send("", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34", "H")
    pause(500)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 1 - Blank ")
        send("Set Merchant 1 - Blank", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 1 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 2 - Blank ")
        send(" Set Merchant 2 - Blank ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 2 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 3 - Blank")
        send(" Set Merchant 3 - Blank", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 3 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 4 - Blank ")
        send(" Set Merchant 4 - Blank ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 4 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 5 - Blank ")
        send(" Set Merchant 5 - Blank ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 5 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Set Merchant 6 - Blank ")
        send(" Set Merchant 6 - Blank ", tmo=10000)
        result = wait("Set Merchant blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Set Merchant 6 - Blank", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 1  ")
        send(" Get Merchant 1  ", tmo=10000)
        result = wait("Get Merchant 1 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 1", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 2  ")
        send(" Get Merchant 2  ", tmo=10000)
        result = wait("Get Merchant 2 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 2", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 3  ")
        send(" Get Merchant 3  ", tmo=10000)
        result = wait("Get Merchant 3 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 3", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 4  ")
        send(" Get Merchant 4  ", tmo=10000)
        result = wait("Get Merchant 4 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 4", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 5  ")
        send(" Get Merchant 5  ", tmo=10000)
        result = wait("Get Merchant 5 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 5", "Setup")
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("--- Get Merchant 6  ")
        send(" Get Merchant 6  ", tmo=10000)
        result = wait("Get Merchant 6 blank response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Get Merchant 6", "Setup")
    pause(500)
    send("", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34", "H")
    pause(500)
    send("", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 17 FF B9 2E", "H")
    # Panera Bread card
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt1 = cat(prompt1, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt1, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt2 = cat(prompt2, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt2, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt3 = cat(prompt3, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt3, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt4 = cat(prompt4, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt4, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt5 = cat(prompt5, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt5, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt6 = cat(prompt6, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt6, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt7 = cat(prompt7, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt7, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt8 = cat(prompt8, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt8, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt9 = cat(prompt9, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt9, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt10 = cat(prompt10, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt10, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt100 = cat(prompt100, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt100, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt101 = cat(prompt101, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt101, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt102 = cat(prompt102, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt102, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt103 = cat(prompt103, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt103, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Panera Bread card")
    pause(4000)
    if vb_ne(result, 0):
        prompt104 = cat(prompt104, "place iphone and choose Panera Bread card after press ok.")
        result = msgbox(prompt104, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Panera Bread card")
    # IDTECH ENCRYPTION YES card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt11 = cat(prompt11, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt11, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt12 = cat(prompt12, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt12, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt13 = cat(prompt13, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt13, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt14 = cat(prompt14, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt14, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt15 = cat(prompt15, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt15, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt16 = cat(prompt16, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt16, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt17 = cat(prompt17, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt17, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt18 = cat(prompt18, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt18, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt19 = cat(prompt19, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt19, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt20 = cat(prompt20, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt20, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt112 = cat(prompt112, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt112, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt113 = cat(prompt113, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt113, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt114 = cat(prompt114, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt102, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt115 = cat(prompt115, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt103, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)
    if vb_ne(result, 0):
        prompt116 = cat(prompt116, "place iphone and choose IDTECH ENCRYPTION YES card after press ok.")
        result = msgbox(prompt104, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    # IDTECH BALANCE $100.00 card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt21 = cat(prompt21, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt21, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt22 = cat(prompt22, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt22, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt23 = cat(prompt23, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt23, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt24 = cat(prompt24, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt24, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt25 = cat(prompt25, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt25, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt26 = cat(prompt26, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt26, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt27 = cat(prompt27, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt27, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt28 = cat(prompt28, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt28, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt29 = cat(prompt29, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt29, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt30 = cat(prompt30, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt30, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt124 = cat(prompt124, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt124, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt125 = cat(prompt125, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt125, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt126 = cat(prompt126, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt126, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt127 = cat(prompt127, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt127, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(4000)
    if vb_ne(result, 0):
        prompt128 = cat(prompt128, "place iphone and choose IDTECH BALANCE $100.00 card after press ok.")
        result = msgbox(prompt128, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    # IDTECH ENCRYPTION NO card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt31 = cat(prompt31, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt31, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt32 = cat(prompt32, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt32, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt33 = cat(prompt33, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt33, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt34 = cat(prompt34, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt34, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt35 = cat(prompt35, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt35, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt36 = cat(prompt36, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt36, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt37 = cat(prompt37, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt37, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt38 = cat(prompt38, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt38, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt39 = cat(prompt39, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt39, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt40 = cat(prompt40, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt40, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt136 = cat(prompt136, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt136, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt137 = cat(prompt137, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt137, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt138 = cat(prompt138, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt138, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt139 = cat(prompt139, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt139, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)
    if vb_ne(result, 0):
        prompt140 = cat(prompt140, "place iphone and choose IDTECH ENCRYPTION NO card after press ok.")
        result = msgbox(prompt140, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    # My Coke Rewards card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt41 = cat(prompt41, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt41, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt42 = cat(prompt42, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt42, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt43 = cat(prompt43, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt43, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt44 = cat(prompt44, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt44, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt45 = cat(prompt45, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt45, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt46 = cat(prompt46, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt46, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt47 = cat(prompt47, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt47, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt48 = cat(prompt48, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt48, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt49 = cat(prompt49, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt49, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt50 = cat(prompt50, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt50, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt159 = cat(prompt159, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt159, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt148 = cat(prompt148, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt148, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt149 = cat(prompt149, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt149, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt150 = cat(prompt150, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt150, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "My Coke Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt151 = cat(prompt151, "place iphone and choose My Coke Rewards card after press ok.")
        result = msgbox(prompt151, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "My Coke Rewards card")
    # Unencrypted Rewards card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt51 = cat(prompt51, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt51, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt52 = cat(prompt52, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt52, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt53 = cat(prompt53, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt53, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt54 = cat(prompt54, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt54, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt55 = cat(prompt55, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt55, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt56 = cat(prompt56, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt56, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt57 = cat(prompt57, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt57, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt58 = cat(prompt58, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt58, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt59 = cat(prompt59, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt59, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("request payment response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt60 = cat(prompt60, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt60, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt160 = cat(prompt160, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt160, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt161 = cat(prompt161, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt161, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt162 = cat(prompt162, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt162, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt163 = cat(prompt163, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt163, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 03 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    pause(4000)
    if vb_ne(result, 0):
        prompt164 = cat(prompt164, "place iphone and choose Unencrypted Rewards card after press ok.")
        result = msgbox(prompt164, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("FF EE 02 NO PAYMENT apple pay Android pay", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Unencrypted Rewards card")
    # Master card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt91 = cat(prompt91, "place Master card after press ok.")
        result = msgbox(prompt91, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt92 = cat(prompt92, "place Master card after press ok.")
        result = msgbox(prompt92, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt93 = cat(prompt93, "place Master card after press ok.")
        result = msgbox(prompt93, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt94 = cat(prompt94, "place Master card after press ok.")
        result = msgbox(prompt94, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("Master response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt95 = cat(prompt95, "place Master card after press ok.")
        result = msgbox(prompt95, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt96 = cat(prompt96, "place Master card after press ok.")
        result = msgbox(prompt96, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt97 = cat(prompt97, "place Master card after press ok.")
        result = msgbox(prompt97, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt98 = cat(prompt98, "place Master card after press ok.")
        result = msgbox(prompt98, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt99 = cat(prompt99, "place Master card after press ok.")
        result = msgbox(prompt99, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("Master response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt90 = cat(prompt90, "place Master card after press ok.")
        result = msgbox(prompt90, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt166 = cat(prompt166, "place Master card after press ok.")
        result = msgbox(prompt166, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt167 = cat(prompt167, "place Master card after press ok.")
        result = msgbox(prompt167, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt168 = cat(prompt168, "place Master card after press ok.")
        result = msgbox(prompt168, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("apple pay Android pay fail", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt169 = cat(prompt169, "place Master card after press ok.")
        result = msgbox(prompt169, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("Master responseFFEE03", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "Master card")
    pause(4000)
    if vb_ne(result, 0):
        prompt170 = cat(prompt170, "place Master card after press ok.")
        result = msgbox(prompt170, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("Master responseFFEE02", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "Master card")
    # Android card1
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if vb_ne(result, 0):
        prompt71 = cat(prompt71, "place Android card1 after press ok.")
        result = msgbox(prompt71, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt72 = cat(prompt72, "place Android card1 after press ok.")
        result = msgbox(prompt72, 0, "Apple pay")
    if vb_ne(result, 0):
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt73 = cat(prompt73, "place Android card1 after press ok.")
        result = msgbox(prompt73, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt74 = cat(prompt74, "place Android card1 after press ok.")
        result = msgbox(prompt74, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only", i, "D", tmo=10000)
        result = wait("Android response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt75 = cat(prompt75, "place Android card1 after press ok.")
        result = msgbox(prompt75, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS URL Only Protocol", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt76 = cat(prompt76, "place Android card1 after press ok.")
        result = msgbox(prompt76, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt77 = cat(prompt77, "place Android card1 after press ok.")
        result = msgbox(prompt77, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt78 = cat(prompt78, "place Android card1 after press ok.")
        result = msgbox(prompt78, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt79 = cat(prompt79, "place Android card1 after press ok.")
        result = msgbox(prompt79, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("Android response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt70 = cat(prompt70, "place Android card1 after press ok.")
        result = msgbox(prompt70, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", i, "D", tmo=10000)
        result = wait("VAS fail response", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Android card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt266 = cat(prompt266, "place Android choose card1 after press ok.")
        result = msgbox(prompt266, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", i, "D", tmo=10000)
        result = wait("Test7 Android res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt267 = cat(prompt267, "place Android choose card1 after press ok.")
        result = msgbox(prompt267, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", i, "D", tmo=10000)
        result = wait("Test8 Android res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt268 = cat(prompt268, "place Android choose card1 after press ok.")
        result = msgbox(prompt268, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("Test9 Android res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt269 = cat(prompt269, "place Android choose card1 after press ok.")
        result = msgbox(prompt269, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("Test10 Android res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "card1")
    pause(4000)
    if vb_ne(result, 0):
        prompt270 = cat(prompt270, "place Android choose card1 after press ok.")
        result = msgbox(prompt270, 0, "Apple pay")
    if vb_ne(result, 0):
        reset()
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", i, "D", tmo=10000)
        result = wait("Test11 Android res", 1, 10000)
        if vb_eq(result, 0):
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "card1")
    log("\r\n")
    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except SystemExit:
    pass
except Exception as ex:
    fail("Script error: " + str(ex))
summary()
