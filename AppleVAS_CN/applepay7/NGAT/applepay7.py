# applepay7: converted from applepay7.pts (AppleVAS_CN)
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Get Merchant 1 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2B B2",
    "Get Merchant 2 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CE 94",
    "Get Merchant 3 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 62 69",
    "Get Merchant 4 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 14 F9",
    "Get Merchant 5 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B8 04",
    "Get Merchant 6 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5D 22",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 09 20 6A 82 01 DF EE 26 01 01 37 3E",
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
    "Panera Bread card VAS Only": "56 69 56 4F 74 65 63 68 32 00 02 57 00 7B FF EE 06 82 00 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ??",
    "ACT 11-response": "56 69 56 4F 74 65 63 68 32 00 02 0A 00 51 20 6A 82 01 FF EE 06 82 00 35 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF 02 04 20 6A 80 04 FF EE 02 09 DF 49 06 00 00 ?? ?? ?? ?? DF EE 26 01 01 ?? ??",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 89 FF EE 06 82 00 72 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 9F 2A 00 9F 27 3E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 4C FF EE 06 82 00 35 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 DF 02 04 20 6A 80 04 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Get Merchant 6 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 01 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 4A",
    "IDTECH ENCRYPTION NO card response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 51 FF EE 06 82 00 3A 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 3C C7 0E D8 9A 9D 43 54 BE 98 30 AB 58 D8 9C 6F E7 E6 2B AC A9 39 D2 A6 85 1D FC 60 2E A7 98 F7 9F 2A 00 9F 27 06 49 44 54 45 43 48 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 00 29 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 6A 82 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "only payAndroid response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 67 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 DF EE 26 01 01 ?? ??",
    "Master response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 6E 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 07 DF 02 04 82 6A 82 02 DF EE 26 01 01 ?? ??",
    "Android Act-Test7  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 6D 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 6A 82 02 FF EE 02 3D DF 49 3A 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Android Act-Test8  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 69 00 00 00 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 6A 82 02 FF EE 02 39 DF 49 36 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "Android Act-Test9  response": "56 69 56 4F 74 65 63 68 32 00 02 00 00 86 00 00 00 FF EE 06 82 00 07 DF 02 04 82 6A 82 02 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "Android Act-Test10  response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 D9 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 07 DF 02 04 82 6A 82 02 FF EE 03 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "Android Act-Test11  response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E4 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 99 ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 12 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 20 6A 82 02 FF EE 02 61 DF 49 5E 00 00 00 00 90 00 DF 21 09 00 11 22 33 44 55 66 77 88 DF 51 07 11 22 33 44 55 66 01 DF 53 05 01 90 30 51 24 DF 41 07 58 68 50 05 86 85 00 DF 43 06 01 70 02 00 00 01 DF 41 09 51 02 03 04 05 06 07 08 09 DF 43 06 01 70 02 00 00 02 DF 51 07 11 22 33 44 55 66 02 DF 53 05 01 90 30 51 25 DF EE 26 01 01 ?? ??",
    "only payMaster response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 61 00 00 00 82 02 59 80 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 6E 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 6D 02 00 01 56 3C 42 35 34 31 33 33 33 39 30 30 30 30 30 31 35 31 33 5E 53 4D 49 54 48 2F 4A 4F 48 4E 5E 31 32 30 37 32 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 33 90 00 00 15 13 D1 20 72 01 ?? ?? ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 DF EE 26 01 01 ?? ??",
    "Android response": "56 69 56 4F 74 65 63 68 32 00 02 23 01 74 00 00 00 82 02 00 00 95 05 00 00 00 00 00 9A 03 ?? ?? ?? 9C 01 00 5F 2A 02 08 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 06 07 A0 00 00 00 04 10 10 9F 09 02 00 02 9F 1A 02 08 40 9F 1E 08 30 30 30 30 30 30 30 30 9F 21 03 ?? ?? ?? 9F 33 03 00 00 E8 9F 34 03 00 00 00 9F 35 01 22 9F 36 02 ?? ?? 9F 37 04 ?? ?? ?? ?? 9F 39 01 91 9F 53 01 01 DF 81 29 08 30 F0 F0 00 30 F0 FF 00 FF 81 06 31 DF 81 2A 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 81 2B 07 90 00 99 00 00 00 0F DF 81 15 06 00 00 00 00 00 FF FF 81 05 74 50 0A 4D 61 73 74 65 72 43 61 72 64 84 07 A0 00 00 00 04 10 10 9F 11 01 01 9F 6D 02 00 01 56 3E 42 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 30 39 30 36 31 30 31 33 33 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B 13 54 13 12 34 56 78 48 00 D0 90 61 01 90 00 ?? ?? ?? ?? ?? FF EE 01 2F DF 30 01 00 DF 31 18 33 33 30 30 30 33 33 33 30 30 30 32 32 32 32 32 30 30 30 31 31 31 31 30 DF 32 0D 39 30 30 30 39 39 30 30 30 30 30 30 30 FF EE 06 82 00 07 DF 02 04 82 6A 82 02 DF EE 26 01 01 ?? ??",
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


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def step_fail(step, card):
    # Docklight stops at the first failed step (every step is gated by "If result <> 0");
    # name the failed step and card in red so the operator sees where it stopped
    txt = "[" + step + "]"
    if card:
        txt = txt + " (" + card + ")"
    failed_steps.append(txt)
    DL.SetWindowText("Red", "***** FAIL ***** " + txt + " - remaining steps skipped")


failed_steps = []
#  Modelled on AppleVAS_TW\applepay7\NGAT\applepay7.py
#  Every step is gated by 'If result <> 0' in Docklight: the test stops at the first failure.
# =====================================================================
result = 1
i = 0
v2StsCode = 0
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt15 = ""
prompt16 = ""
prompt17 = ""
prompt18 = ""
prompt19 = ""
prompt20 = ""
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
prompt31 = ""
prompt32 = ""
prompt33 = ""
prompt34 = ""
prompt35 = ""
prompt36 = ""
prompt37 = ""
prompt38 = ""
prompt39 = ""
prompt40 = ""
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
prompt75 = ""
prompt76 = ""
prompt77 = ""
prompt78 = ""
prompt79 = ""
prompt90 = ""
prompt91 = ""
prompt92 = ""
prompt93 = ""
prompt94 = ""
prompt95 = ""
prompt96 = ""
prompt97 = ""
prompt98 = ""
prompt99 = ""
prompt112 = ""
prompt113 = ""
prompt114 = ""
prompt115 = ""
prompt116 = ""
prompt136 = ""
prompt137 = ""
prompt138 = ""
prompt139 = ""
prompt140 = ""
prompt167 = ""
prompt168 = ""
prompt169 = ""
prompt170 = ""
prompt199 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay7")

try:
    v2StsCode = 255
    log("--- Set Merchant 5 - Blank ")
    send("Set Merchant 5 - Blank")
    result = wait("Set Merchant blank response", 10000)

    if not result:
        step_fail("Set Merchant 5 - Blank", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 5  ")
        send("Get Merchant 5")
        result = wait("Get Merchant 5 blank response", 10000)

        if not result:
            step_fail("Get Merchant 5", "Setup")

    if result:
        pause(500)
        log("--- Set Merchant 6 - pass.com.apple.wallet.vas.prodtest  ")
        send("Set Merchant 6 - pass.com.apple.wallet.vas.prodtest")
        result = wait("Set Merchant blank response", 10000)

        if not result:
            step_fail("Set Merchant 6 - pass.com.apple.wallet.vas.prodtest", "Setup")

    if result:
        pause(500)
        log("--- Get Merchant 6  ")
        send("Get Merchant 6")
        result = wait("Get Merchant 6 response", 10000)

        if not result:
            step_fail("Get Merchant 6", "Setup")
    # IDTECH ENCRYPTION YES card
    pause(4000)

    if result:
        prompt11 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt11
        DL.ShowMessageBox("Apple pay", prompt11, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt12 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt12
        DL.ShowMessageBox("Apple pay", prompt12, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt13 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt13
        DL.ShowMessageBox("Apple pay", prompt13, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt14 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt14
        DL.ShowMessageBox("Apple pay", prompt14, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt15 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt15
        DL.ShowMessageBox("Apple pay", prompt15, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt16 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt16
        DL.ShowMessageBox("Apple pay", prompt16, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt17 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt17
        DL.ShowMessageBox("Apple pay", prompt17, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt18 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt18
        DL.ShowMessageBox("Apple pay", prompt18, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt19 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt19
        DL.ShowMessageBox("Apple pay", prompt19, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt20 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt20
        DL.ShowMessageBox("Apple pay", prompt20, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt112 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt112
        DL.ShowMessageBox("Apple pay", prompt112, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt113 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt113
        DL.ShowMessageBox("Apple pay", prompt113, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt114 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt114
        DL.ShowMessageBox("Apple pay", prompt114, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt115 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt115
        DL.ShowMessageBox("Apple pay", prompt115, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    pause(4000)

    if result:
        prompt116 = "%splace iphone and choose IDTECH ENCRYPTION YES card after press ok." % prompt116
        DL.ShowMessageBox("Apple pay", prompt116, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11-response", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION YES card")
    # IDTECH BALANCE $100.00 card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt21 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt21
        DL.ShowMessageBox("Apple pay", prompt21, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt22 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt22
        DL.ShowMessageBox("Apple pay", prompt22, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt23 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt23
        DL.ShowMessageBox("Apple pay", prompt23, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt24 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt24
        DL.ShowMessageBox("Apple pay", prompt24, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt25 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt25
        DL.ShowMessageBox("Apple pay", prompt25, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt26 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt26
        DL.ShowMessageBox("Apple pay", prompt26, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt27 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt27
        DL.ShowMessageBox("Apple pay", prompt27, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt28 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt28
        DL.ShowMessageBox("Apple pay", prompt28, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt29 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt29
        DL.ShowMessageBox("Apple pay", prompt29, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(4000)

    if result:
        prompt30 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt30
        DL.ShowMessageBox("Apple pay", prompt30, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH BALANCE $100.00 card")
    pause(400)

    if result:
        prompt60 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt60
        DL.ShowMessageBox("Apple pay", prompt60, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH BALANCE $100.00 card")
    pause(400)

    if result:
        prompt61 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt61
        DL.ShowMessageBox("Apple pay", prompt61, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH BALANCE $100.00 card")
    pause(400)

    if result:
        prompt62 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt62
        DL.ShowMessageBox("Apple pay", prompt62, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(400)

    if result:
        prompt63 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt63
        DL.ShowMessageBox("Apple pay", prompt63, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    pause(400)

    if result:
        prompt64 = "%splace iphone and choose IDTECH BALANCE $100.00 card after press ok." % prompt64
        DL.ShowMessageBox("Apple pay", prompt64, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11-response", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH BALANCE $100.00 card")
    # IDTECH ENCRYPTION NO card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt31 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt31
        DL.ShowMessageBox("Apple pay", prompt31, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt32 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt32
        DL.ShowMessageBox("Apple pay", prompt32, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt33 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt33
        DL.ShowMessageBox("Apple pay", prompt33, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt34 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt34
        DL.ShowMessageBox("Apple pay", prompt34, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt35 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt35
        DL.ShowMessageBox("Apple pay", prompt35, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt36 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt36
        DL.ShowMessageBox("Apple pay", prompt36, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt37 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt37
        DL.ShowMessageBox("Apple pay", prompt37, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt38 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt38
        DL.ShowMessageBox("Apple pay", prompt38, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt39 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt39
        DL.ShowMessageBox("Apple pay", prompt39, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("request payment response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt40 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt40
        DL.ShowMessageBox("Apple pay", prompt40, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt136 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt136
        DL.ShowMessageBox("Apple pay", prompt136, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt137 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt137
        DL.ShowMessageBox("Apple pay", prompt137, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt138 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt138
        DL.ShowMessageBox("Apple pay", prompt138, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt139 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt139
        DL.ShowMessageBox("Apple pay", prompt139, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("IDTECH ENCRYPTION NO card response", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    pause(4000)

    if result:
        prompt140 = "%splace iphone and choose IDTECH ENCRYPTION NO card after press ok." % prompt140
        DL.ShowMessageBox("Apple pay", prompt140, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("ACT 11-response", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "IDTECH ENCRYPTION NO card")
    # Master card
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt91 = "%splace Master card after press ok." % prompt91
        DL.ShowMessageBox("Apple pay", prompt91, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Master card")
    pause(4000)

    if result:
        prompt92 = "%splace Master card after press ok." % prompt92
        DL.ShowMessageBox("Apple pay", prompt92, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Master card")
    pause(4000)

    if result:
        prompt93 = "%splace Master card after press ok." % prompt93
        DL.ShowMessageBox("Apple pay", prompt93, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Master card")
    pause(4000)

    if result:
        prompt94 = "%splace Master card after press ok." % prompt94
        DL.ShowMessageBox("Apple pay", prompt94, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("only payMaster response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Master card")
    pause(4000)

    if result:
        prompt95 = "%splace Master card after press ok." % prompt95
        DL.ShowMessageBox("Apple pay", prompt95, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Master card")
    pause(4000)

    if result:
        prompt96 = "%splace Master card after press ok." % prompt96
        DL.ShowMessageBox("Apple pay", prompt96, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt97 = "%splace Master card after press ok." % prompt97
        DL.ShowMessageBox("Apple pay", prompt97, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt98 = "%splace Master card after press ok." % prompt98
        DL.ShowMessageBox("Apple pay", prompt98, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("Master response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt99 = "%splace Master card after press ok." % prompt99
        DL.ShowMessageBox("Apple pay", prompt99, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("only payMaster response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Master card")
    pause(4000)

    if result:
        prompt90 = "%splace Master card after press ok." % prompt90
        DL.ShowMessageBox("Apple pay", prompt90, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Master card")
    # Android card1
    pause(4000)
    # DL.ClearCommWindows: not needed in NGAT
    if result:
        prompt71 = "%splace Android card1 after press ok." % prompt71
        DL.ShowMessageBox("Apple pay", prompt71, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only ")
        send("ACT - VAS Only")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only", "Android card1")
    pause(4000)

    if result:
        prompt72 = "%splace Android card1 after press ok." % prompt72
        DL.ShowMessageBox("Apple pay", prompt72, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay ")
        send("ACT - VAS OR Pay")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay", "Android card1")
    pause(4000)

    if result:
        prompt73 = "%splace Android card1 after press ok." % prompt73
        DL.ShowMessageBox("Apple pay", prompt73, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay ")
        send("ACT - VAS AND Pay")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay", "Android card1")
    pause(4000)

    if result:
        prompt74 = "%splace Android card1 after press ok." % prompt74
        DL.ShowMessageBox("Apple pay", prompt74, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only ")
        send("ACT - Pay Only")
        result = wait("only payAndroid response", 10000)

        if not result:
            step_fail("ACT - Pay Only", "Android card1")
    pause(4000)

    if result:
        prompt75 = "%splace Android card1 after press ok." % prompt75
        DL.ShowMessageBox("Apple pay", prompt75, 0)
        result = 1

    if result:
        log("--- ACT - VAS URL Only Protocol ")
        send("ACT - VAS URL Only Protocol")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS URL Only Protocol", "Android card1")
    pause(4000)

    if result:
        prompt76 = "%splace Android card1 after press ok." % prompt76
        DL.ShowMessageBox("Apple pay", prompt76, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only - Beeps & Silent CommErr ")
        send("ACT - VAS Only - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt77 = "%splace Android card1 after press ok." % prompt77
        DL.ShowMessageBox("Apple pay", prompt77, 0)
        result = 1

    if result:
        log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")
        send("ACT - VAS OR Pay - Beeps & Silent CommErr")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - VAS OR Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt78 = "%splace Android card1 after press ok." % prompt78
        DL.ShowMessageBox("Apple pay", prompt78, 0)
        result = 1

    if result:
        log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")
        send("ACT - VAS AND Pay - Beeps & Silent CommErr")
        result = wait("Android response", 10000)

        if not result:
            step_fail("ACT - VAS AND Pay - Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt79 = "%splace Android card1 after press ok." % prompt79
        DL.ShowMessageBox("Apple pay", prompt79, 0)
        result = 1

    if result:
        log("--- ACT - Pay Only -  Beeps & Silent CommErr")
        send("ACT - Pay Only - Beeps & Silent CommErr")
        result = wait("only payAndroid response", 10000)

        if not result:
            step_fail("ACT - Pay Only -  Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt70 = "%splace Android card1 after press ok." % prompt70
        DL.ShowMessageBox("Apple pay", prompt70, 0)
        result = 1

    if result:
        log("--- ACT - VAS Only URL Protocol -  Beeps & Silent CommErr")
        send("ACT - VAS Only URL Protocol - Beeps & Silent CommErr")
        result = wait("VAS fail response", 10000)

        if not result:
            step_fail("ACT - VAS Only URL Protocol -  Beeps & Silent CommErr", "Android card1")
    pause(4000)

    if result:
        prompt199 = "%splace Android card1 after press ok." % prompt199
        DL.ShowMessageBox("Apple pay", prompt199, 0)
        result = 1

    if result:
        log("--- Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        send("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY")
        result = wait("Android Act-Test7  response", 10000)

        if not result:
            step_fail("Act-Test7 Apple VAS Only, Beep + SmartTap PrePPSE read, NoPay, LOYALTY", "Android card1")
    pause(4000)

    if result:
        prompt167 = "%splace Android choose card1 after press ok." % prompt167
        DL.ShowMessageBox("Apple pay", prompt167, 0)
        result = 1

    if result:
        log("--- Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        send("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS")
        result = wait("Android Act-Test8  response", 10000)

        if not result:
            step_fail("Act-Test8 Apple VAS Only + SmartTap PrePPSE read, Pay, OFFERS", "card1")
    pause(4000)

    if result:
        prompt168 = "%splace Android choose card1 after press ok." % prompt168
        DL.ShowMessageBox("Apple pay", prompt168, 0)
        result = 1

    if result:
        log("--- Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        send("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS")
        result = wait("Android Act-Test9  response", 10000)

        if not result:
            step_fail("Act-Test9 Apple VAS or Pay + SmartTap PrePPSE read, NoPay, LOYALTY & OFFERS", "card1")
    pause(4000)

    if result:
        prompt169 = "%splace Android choose card1 after press ok." % prompt169
        DL.ShowMessageBox("Apple pay", prompt169, 0)
        result = 1

    if result:
        log("--- Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        send("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Android Act-Test10  response", 10000)

        if not result:
            step_fail("Act-Test10 Apple VAS & Pay + SmartTap PostPPSE read, Pay, LOYALTY & OFFERS", "card1")
    pause(4000)

    if result:
        prompt170 = "%splace Android choose card1 after press ok." % prompt170
        DL.ShowMessageBox("Apple pay", prompt170, 0)
        result = 1

    if result:
        log("--- ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        send("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS")
        result = wait("Android Act-Test11  response", 10000)

        if not result:
            step_fail("ACT 11- VAS Only URL Protocol + SmartTap PrePPSE read, Pay, LOYALTY & OFFERS", "card1")

    if failed_steps:
        DL.SetWindowText("Red", "Failed step: " + ", ".join(failed_steps))
    PrintMyResult(result)
except Exception as ex:
    fail("Script error: %s" % str(ex))
summary()
