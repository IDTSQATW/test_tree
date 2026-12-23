# applepay2: converted from applepay2.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_EXT": "56 50 33 33 30 30 20 45 58 54 20 4E 45 4F 20 76 31 2E",
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "Get Merchant 1 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2B B2",
    "Get Merchant 2 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CE 94",
    "Get Merchant 3 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 62 69",
    "Get Merchant 4 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 14 F9",
    "Get Merchant 5 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B8 04",
    "Get Merchant 6 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5D 22",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 1D FF EE 06 82 00 12 9A 03 01 01 01 9F 21 03 00 00 00 DF 02 04 80 00 00 00 DF EE 26 01 01 8A 30",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? 6A 82",
    "Merchant 1 - pass.com.apple.wallet.vas.prodtest response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 76 DA",
    "Merchant 1 - pass.com.apple.wallet.vas.prodtest w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 16 77 77 77 2E 69 64 74 65 63 68 70 72 6F 64 75 63 74 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CB 6E",
    "Merchant 2 - pass.com.apple.test1_Hello_My_Name_Is response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 01 15 33 EE 11 6D 43 0B 88 C4 5A CE 01 D3 D0 D9 71 6B F5 DB AF 04 7C B3 C1 97 70 23 15 42 57 7F E5 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5B 1E",
    "Merchant 3 - pass.com.apple.wallet.vas.test_Starbucks response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 C7 F9",
    "Merchant 3 - pass.com.apple.wallet.vas.test Starbucks w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 01 3D F3 E8 AF 26 98 2A 42 79 72 88 66 4D 56 42 AB 48 C8 0F 99 91 90 A5 1B E0 97 C1 CF 86 E4 CF DF 11 77 77 77 2E 73 74 61 72 62 75 63 6B 73 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 28 3A",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Merchant 4 - pass.com.apple.wallet.dev_Panera response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Merchant 4 - pass.com.apple.wallet.panera w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "Merchant 5 - pass.com.coke.mycokerewards.test1 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6B 8C",
    "Merchant 5 - pass.com.coke.mycokerewards.test1 w/URL response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 01 8C 8D B0 87 07 5C 9F 87 79 F6 14 E9 F6 1E 98 74 F3 8A BF BA 0E BB F5 74 3F 46 59 A7 70 DB 40 AF 0C 77 77 77 2E 63 6F 6B 65 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CB 0E",
    "Merchant 6 - pass.com.apple.wallet.vas.prodtest response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4A",
    "Panera Bread card VAS Only": "56 69 56 4F 74 65 63 68 32 00 02 57 00 80 FF EE 06 82 00 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? DF EE 26 01 01",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 9F 2A 00 9F 27 3E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 9F 2A 00 9F 27 3E",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF 02 04 20 6A 80 04 ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF EE 02 04 20 6A 80",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 20 6A 80 ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7",
    "IDTECH ENCRYPTION NO card response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 ?? FF EE 06 ** ** 3A 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 9F 2A 00 9F 27 06 49 44 54 45 43 48 9F 39 01 07 FF EE 01 04 DF 30 01 00",
    "Android pay again": "56 69 56 4F 74 65 63 68 32 00 02 00 00 6D 00 00 00 FF EE 06 82 00 12 9A 03 01 01 01 9F 21 03 00 00 00 DF 02 04 20 6A 82 02 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 4F C7",
    "nopay Android pay again": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 58 20 6A 82 01 FF EE 06 82 00 3C 9A 03 01 01 01 9F 21 03 00 00 00 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF 02 04 20 6A 80 04 DF 02 04 20 6A 80 04 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01 9A 5C",
    "ACT 11 response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 51 20 6A 82 01 FF EE 06 82 00 35 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF 02 04 20 6A 80 04 FF EE 02 09 DF 49 06 00 00 20 02 6A 82 DF EE 26 01 01",
    "Android Act-Test7  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 6D 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 ?? ?? 02 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "Android Act-Test8  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 69 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 ?? ?? 02 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "Android Act-Test9  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 86 00 00 00 FF EE 06 82 00 07 DF 02 04 82 ?? ?? 02 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "Android Act-Test10  response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 D9 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 ?? 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 ?? DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 07 DF 02 04 82 ?? ?? 02 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 11",
    "Android Act-Test11  response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 ?? 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 ?? DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 ?? ?? 02 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 11",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    read_status()


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def read_status():
    # Status byte (12th byte) of every known reply
    global v2StsCode
    for reply in replies:
        if any(matches(reply, pattern) for pattern in RX.values()):
            data = reply.split()
            v2StsCode = int(data[11], 16) if len(data) > 11 else 0
            log("v2StsCode = %s" % v2StsCode)


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


result = 1
countf = 0
i = 0
liteoncheck = 0
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt15 = ""
prompt21 = ""
prompt22 = ""
prompt23 = ""
prompt24 = ""
prompt25 = ""
prompt26 = ""
prompt27 = ""
prompt28 = ""
prompt29 = ""
prompt30 = ""
prompt50 = ""
prompt51 = ""
prompt52 = ""
prompt53 = ""
prompt54 = ""
prompt60 = ""
prompt61 = ""
prompt62 = ""
prompt63 = ""
prompt64 = ""
prompt70 = ""
prompt71 = ""
prompt72 = ""
prompt73 = ""
prompt74 = ""
smarttap = 0
v2StsCode = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay2")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
v2StsCode = 255
countf = 0

if result:
    pause(500)
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    pause(500)
    log("--- Set Merchant 1 - Blank ")
    send("Set Merchant 1 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 2 - Blank ")
    send("Set Merchant 2 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 3 - Blank")
    send("Set Merchant 3 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 4 - Blank ")
    send("Set Merchant 4 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 5 - Blank ")
    send("Set Merchant 5 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Set Merchant 6 - Blank ")
    send("Set Merchant 6 - Blank")
    result = wait("Set Merchant blank response", 10000)

if result:
    log("--- Set Merchant 1 - pass.com.apple.wallet.vas.prodtest ")
    send("Set Merchant 1 - pass.com.apple.wallet.vas.prodtest")
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    log("--- Get Merchant 1  ")
    send("Get Merchant 1")
    result = wait("Merchant 1 - pass.com.apple.wallet.vas.prodtest response", 10000)
pause(500)
send("Raw 01 01 01")

if result:
    log("============================================================IDTECH ENCRYPTION YES card")
    pause(1000)
    prompt11 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt11
    DL.ShowMessageBox("Apple pay", prompt11, 0)
    result = 1
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS Only (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt12 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt12
    DL.ShowMessageBox("Apple pay", prompt12, 0)
    result = 1
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS OR Pay (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt13 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt13
    DL.ShowMessageBox("Apple pay", prompt13, 0)
    result = 1
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS AND Pay (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt14 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt14
    DL.ShowMessageBox("Apple pay", prompt14, 0)
    result = 1
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only")
    else:
        send("ACT - Pay Only (NEO2)")
    result = wait("request payment response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt15 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt15
    DL.ShowMessageBox("Apple pay", prompt15, 0)
    result = 1
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)")

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)
    else:
        send("ACT - VAS URL Only Protocol (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if smarttap == 1:
        pause(1000)
        prompt50 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt50
        DL.ShowMessageBox("Apple pay", prompt50, 0)
        result = 1
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt51 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt51
        DL.ShowMessageBox("Apple pay", prompt51, 0)
        result = 1
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt52 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt52
        DL.ShowMessageBox("Apple pay", prompt52, 0)
        result = 1
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt53 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt53
        DL.ShowMessageBox("Apple pay", prompt53, 0)
        result = 1
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt54 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt54
        DL.ShowMessageBox("Apple pay", prompt54, 0)
        result = 1
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11 response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
    log("============================================================IDTECH BALANCE $100.00 card")
    pause(1000)
    prompt21 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt21
    DL.ShowMessageBox("Apple pay", prompt21, 0)
    result = 1
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS Only (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt22 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt22
    DL.ShowMessageBox("Apple pay", prompt22, 0)
    result = 1
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS OR Pay (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt23 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt23
    DL.ShowMessageBox("Apple pay", prompt23, 0)
    result = 1
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS AND Pay (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt24 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt24
    DL.ShowMessageBox("Apple pay", prompt24, 0)
    result = 1
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only")
    else:
        send("ACT - Pay Only (NEO2)")
    result = wait("request payment response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt25 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt25
    DL.ShowMessageBox("Apple pay", prompt25, 0)
    result = 1
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)")

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)
    else:
        send("ACT - VAS URL Only Protocol (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt26 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt26
    DL.ShowMessageBox("Apple pay", prompt26, 0)
    result = 1
    log("--- ACT - VAS Only - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only - Beeps & Silent CommErr (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS Only - Beeps & Silent CommErr (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt27 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt27
    DL.ShowMessageBox("Apple pay", prompt27, 0)
    result = 1
    log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr (Liteon)")

        if readerType == "GR":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS OR Pay - Beeps & Silent CommErr (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt28 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt28
    DL.ShowMessageBox("Apple pay", prompt28, 0)
    result = 1
    log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr (Liteon)")

        if readerType == "GR":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        send("ACT - VAS AND Pay - Beeps & Silent CommErr (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt29 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt29
    DL.ShowMessageBox("Apple pay", prompt29, 0)
    result = 1
    log("--- ACT - Pay Only -  Beeps & Silent CommErr")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only - Beeps & Silent CommErr (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)
    else:
        send("ACT - Pay Only - Beeps & Silent CommErr (NEO2)")
        result = wait("request payment response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt30 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt30
    DL.ShowMessageBox("Apple pay", prompt30, 0)
    result = 1
    log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)
    else:
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr (NEO2)")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if smarttap == 1:
        pause(1000)
        prompt60 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt60
        DL.ShowMessageBox("Apple pay", prompt60, 0)
        result = 1
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt61 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt61
        DL.ShowMessageBox("Apple pay", prompt61, 0)
        result = 1
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt62 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt62
        DL.ShowMessageBox("Apple pay", prompt62, 0)
        result = 1
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt63 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt63
        DL.ShowMessageBox("Apple pay", prompt63, 0)
        result = 1
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt64 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt64
        DL.ShowMessageBox("Apple pay", prompt64, 0)
        result = 1
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11 response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")

    if smarttap == 1:
        pause(1000)
        prompt70 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt70
        DL.ShowMessageBox("Apple pay", prompt70, 0)
        result = 1
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt71 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt71
        DL.ShowMessageBox("Apple pay", prompt71, 0)
        result = 1
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt72 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt72
        DL.ShowMessageBox("Apple pay", prompt72, 0)
        result = 1
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt73 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt73
        DL.ShowMessageBox("Apple pay", prompt73, 0)
        result = 1
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        prompt74 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt74
        DL.ShowMessageBox("Apple pay", prompt74, 0)
        result = 1
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11 response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")

    if countf:
        result = 0
    else:
        result = 1
PrintMyResult(result)
summary()
