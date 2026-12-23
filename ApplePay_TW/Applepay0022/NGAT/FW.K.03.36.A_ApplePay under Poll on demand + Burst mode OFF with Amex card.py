# FW.K.03.36.A_ApplePay under Poll on demand + Burst mode OFF with Amex card: converted from Applepay0022.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in FW.K.03.36.A_ApplePay under Poll on demand + Burst mode OFF with Amex card.txt)
COMMANDS = {
    "Poll on demand": "01 01 01",
    "Burst Off": "04 00 FF F7 01 00",
    "Burst Off (NEO2)": "04 00 DF EE 7E 01 00",
    "ACT (02-01)": "02 01 1E 9F 02 06 00 00 00 00 02 00",
    "ACT (02-40)": "02 40 0A 9F 02 06 00 00 00 00 02 00",
    "Set group 2": "04 03 FF E4 01 02 9F 03 06 00 00 00 00 00 00 9A 03 FF FF FF 9F 21 03 FF FF FF 9C 01 00 5F 2A 02 08 40 9F 1A 02 08 40 9F 33 03 00 08 E8 9F 09 02 00 01 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 6E 04 48 E0 00 00 9F 6D 01 C0 DF EE 5C 04 00 00 00 3C 9F 1B 04 00 00 17 70 FF F1 06 00 00 00 01 50 00 FF F5 06 00 00 00 00 50 00 9F 35 01 22",
    "1": "04 F1",
    "2": "04 F2",
    "3": "04 00 FF F8 01 03 DF EE 38 01 00 8B 05 00 01 02 00 01 DF EE 44 02 FF FF",
    "4": "04 03 DF EE 2D 01 08 5F 57 00 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 01 DF 81 17 01 00 DF 81 18 01 08 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 41 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 84 40 00 00 00 DF 81 22 05 FC 50 80 88 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 08 00 80 80 00 00 00 00 9F 35 01 22 DF 26 01 01 DF EC 2A 2C 57 5F 20 5F 34 82 84 95 9A 9B 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 21 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9F 39 8F",
    "5": "04 02 DF EE 2D 01 08 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 08 02 01 08 02 09 08 02 17 08 02 20 08 DF EE 59 01 02 DF EE 4D 01 74",
    "6": "04 03 DF EE 2D 01 04 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9F 1A 02 08 40 5F 2A 02 08 40 5F 36 01 02 9C 01 00 DF 81 22 05 F8 50 AC F8 00 DF 81 20 05 F8 50 AC A0 00 DF 81 21 05 00 00 00 00 00 9F 35 01 15 9F 33 03 E0 08 C8 9F 66 04 27 00 40 00 DF EE 67 03 02 00 00 DF EE 35 03 FF 00 00 DF EE 34 06 00 00 00 01 00 00 9F 1B 04 00 00 1F 40 DF 81 26 06 00 00 00 00 60 00 DF EC 2E 01 61 DF 5B 01 05 9F 40 05 80 00 00 00 00 DF EC 2A 34 57 5F 20 5F 34 82 84 95 9A 9B 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 21 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9F 39 8F 9F 66 DF EF 7F DF ED 6D",
    "7": "04 02 DF EE 2D 01 04 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 03 00 04 03 01 04 03 20 04 03 09 04 DF EE 59 01 03",
    "8": "04 03 DF EE 2D 01 10 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 9C 01 00 9F 1A 02 06 20 5F 2A 02 06 20 9F 09 02 00 01 9F 1B 04 00 00 27 10 DF 81 23 06 00 00 00 01 00 00 DF 81 26 06 00 00 00 00 50 00 DF EE 34 06 00 00 00 01 50 00 DF 81 21 05 00 00 00 00 00 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 15 02 41 12 9F 4E 10 52 61 69 6C 77 61 79 20 4F 70 65 72 61 74 6F 72 9F 33 03 20 08 88 9F 40 05 7F 00 F0 00 01 9F 6D 01 C0 9F 6E 04 58 00 00 60 5F 36 01 02 9F 35 01 22 DF EE 0F 01 01 DF EE 5C 04 01 50 00 00 DF EC 2A 2C 57 5F 20 5F 34 82 84 95 9A 9B 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 21 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9F 39 8F",
    "9": "04 02 DF EE 2D 01 10 9F 06 06 A0 00 00 00 25 01 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 0C 04 00 10 04 01 10 04 09 10 04 20 10 DF EE 59 01 04 DF EF 2C 01 01",
    "10": "04 03 DF EE 2D 01 14 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 20 05 00 00 00 00 00 5F 36 01 02 9F 1A 02 08 40 9F 09 02 00 01 DF EE 34 06 00 00 00 03 00 00 DF 81 23 06 00 00 00 01 50 00 DF 81 26 06 00 00 00 00 20 00 9F 1B 04 00 00 3A 98 DF EC 22 01 01 9F 33 03 A0 68 08 9F 4E 14 54 65 73 74 20 4D 65 72 63 68 61 6E 74 00 00 00 00 00 00 00 9F 15 02 41 11 9F 66 04 27 0C 00 00 DF EC 23 01 01 DF EC 2A 2F 57 5F 20 5F 34 82 84 95 9A 9B 9C 9F 02 9F 03 9F 06 9F 07 9F 09 9F 10 9F 1A 9F 1F 9F 21 9F 26 9F 27 9F 33 9F 35 9F 36 9F 37 9F 39 9F 41 9F 66 DF EC 2B 09 DF 3A DF 3B DF 3D DF EC 22 9F 35 01 25 9F 40 05 F0 00 00 00 00 DF EE 74 01 79",
    "11": "04 02 DF EE 2D 01 14 9F 06 07 A0 00 00 01 52 30 10 DF EE 54 0C 06 20 14 06 09 14 06 01 14 06 00 14 DF EE 59 01 06 DF EF 2C 01 00 DF EE 4B 01 01 DF EE 2E 01 10",
    "12": "04 03 DF EE 2D 01 24 9F 1E 08 54 65 72 6D 69 6E 61 6C FF F5 06 00 00 00 01 00 00 FF F1 06 00 00 00 03 00 00 9F 1B 04 00 00 00 00 9F 66 04 26 00 40 80 9F 33 03 00 68 C8 9F 40 05 F0 00 B0 10 01 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 DF 2C 01 00 DF 2A 06 00 00 00 00 50 00 DF 2B 01 00 DF EE 3F 00 DF EF 2F 04 FF BF 03 00 9F 03 06 00 00 00 00 00 00 9F 4E 0E 54 72 61 6E 73 69 74 2D 74 69 63 6B 65 74 9F 09 02 00 30 9F 1A 02 01 56 5F 2A 02 01 56 9F 16 0F 31 32 33 34 35 36 37 38 39 30 31 32 33 34 35 9F 35 01 25 9C 01 00 9F 15 02 12 34 DF EC 2A 01 8F",
    "13": "04 02 DF EE 2D 01 24 9F 06 07 A0 00 00 03 33 01 01 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 59 01 07 DF EE 54 0C 07 00 24 07 01 24 07 09 24 07 20 24 DF EF 2C 01 00",
    "14": "04 03 DF EE 2D 01 1C DF EF 44 02 7B 00 DF 81 23 06 00 00 00 00 45 00 DF EE 34 06 00 00 00 02 00 00 DF EC 3B 06 00 00 00 02 50 00 DF 81 26 06 00 00 00 01 00 00 DF EE 2B 01 00 DF EF 45 02 10 00 DF EE 2C 01 00 DF 81 20 05 90 40 00 80 00 DF 81 21 05 04 00 01 00 00 DF 81 22 05 90 60 00 90 00 9F 53 03 14 00 00 DF EE 2A 06 00 00 00 00 20 00 9F 01 06 00 00 00 00 00 10 9F 15 02 41 11 9F 4E 17 58 58 20 4D 45 52 43 48 41 4E 54 20 59 59 20 4C 4F 43 41 54 49 4F 4E 9F 1A 02 03 92 9F 35 01 22 5F 2A 02 03 92 5F 36 01 02 9F 40 05 F0 00 F0 30 01 DF EF 19 04 00 00 00 3C DF EC 22 01 01",
    "15": "04 02 DF EE 2D 01 1C 9F 06 07 A0 00 00 00 65 10 10 DF EE 53 01 02 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 0C 05 00 1C 05 01 1C 05 09 1C 05 20 1C DF EE 59 01 05 DF EE 4D 01 54",
    "16": "D0 05",
    "17": "D0 03 A0 00 00 00 25 10 01 01 C7 29 CF 2F D2 62 39 4A BC 4C C1 73 50 65 02 44 6A A9 B9 FD 00 00 00 03 00 F8 CF 98 DF ED B3 D3 72 79 65 EE 77 97 72 33 55 E0 75 1C 81 D2 D3 DF 4D 18 EB AB 9F B9 D4 9F 38 C8 C4 A8 26 B9 9D C9 DE A3 F0 10 43 D4 BF 22 AC 35 50 E2 96 2A 59 63 9B 13 32 15 64 22 F7 88 B9 C1 6D 40 13 5E FD 1B A9 41 47 75 05 75 E6 36 B6 EB C6 18 73 4C 91 C1 D1 BF 3E DC 2A 46 A4 39 01 66 8E 0F FC 13 67 74 08 0E 88 80 44 F6 A1 E6 5D C9 AA A8 92 8D AC BE B0 DB 55 EA 35 14 68 6C 6A 73 2C EF 55 EE 27 CF 87 7F 11 06 52 69 4A 0E 34 84 C8 55 D8 82 AE 19 16 74 E2 5C 29 62 05 BB B5 99 45 51 76 FD D7 BB C5 49 F2 7B A5 FE 35 33 6F 7E 29 E6 8D 78 39 73 19 94 36 63 3C 67 EE 5A 68 0F 05 16 0E D1 2D 16 65 EC 83 D1 99 7F 10 FD 05 BB DB F9 43 3E 8F 79 7A EE 3E 9F 02 A3 42 28 AC E9 27 AB E6 2B 8B 92 81 AD 08 D3 DF 5C 73 79 68 50 45 D7 BA 5F CD E5 86 37",
    "18": "D0 03 A0 00 00 00 25 0E 01 01 A7 26 6A BA E6 4B 42 A3 66 88 51 19 1D 49 85 6E 17 F8 FB CD 00 00 00 03 00 90 AA 94 A8 C6 DA D2 4F 9B A5 6A 27 C0 9B 01 02 08 19 56 8B 81 A0 26 BE 9F D0 A3 41 6C A9 A7 11 66 ED 50 84 ED 91 CE D4 7D D4 57 DB 7E 6C BC D5 3E 56 0B C5 DF 48 AB C3 80 99 3B 6D 54 9F 51 96 CF A7 7D FB 20 A0 29 61 88 E9 69 A2 77 2E 8C 41 41 66 5F 8B B2 51 6B A2 C7 B5 FC 91 F8 DA 04 E8 D5 12 EB 0F 64 11 51 6F B8 6F C0 21 CE 7E 96 9D A9 4D 33 93 79 09 A5 3A 57 F9 07 C4 0C 22 00 9D A7 53 2C B3 BE 50 9A E1 73 B3 9A D6 A0 1B A5 BB 85",
    "19": "D0 03 A0 00 00 00 25 0F 01 01 A7 34 72 B3 AB 55 74 93 A9 BC 21 79 CC 80 14 05 3B 12 BA B4 00 00 00 03 00 B0 C8 D5 AC 27 A5 E1 FB 89 97 8C 7C 64 79 AF 99 3A B3 80 0E B2 43 99 6F BB 2A E2 6B 67 B2 3A C4 82 C4 B7 46 00 5A 51 AF A7 D2 D8 3E 89 4F 59 1A 23 57 B3 0F 85 B8 56 27 FF 15 DA 12 29 0F 70 F0 57 66 55 2B A1 1A D3 4B 71 09 FA 49 DE 29 DC B0 10 96 70 87 5A 17 EA 95 54 9E 92 34 7B 94 8A A1 F0 45 75 6D E5 6B 70 7E 38 63 E5 9A 6C BE 99 C1 27 2E F6 5F B6 6C BB 4C FF 07 0F 36 02 9D D7 62 18 B2 12 42 64 5B 51 CA 75 2A F3 7E 70 BE 1A 84 FF 31 07 9D C0 04 8E 92 88 83 EC 4F AD D4 97 A7 19 38 5C 2B BB EB C5 A6 6A A5 E5 65 5D 18 03 4E C5",
    "20": "D0 03 A0 00 00 00 25 68 01 01 41 5E 5F E9 EC 96 6C 83 5F BB 3E 6F 76 6A 9B 1A 4B 86 74 C3 00 00 00 03 00 F8 F4 D1 98 F2 F0 CF 14 0E 4D 2D 81 B7 65 EB 4E 24 CE D4 C0 83 48 22 76 98 54 D0 E9 7E 80 66 CB E4 65 02 9B 3F 41 0E 35 0F 62 96 38 1A 25 3B E7 1A 4B BA BB D5 16 62 5D AE 67 D0 73 D0 01 13 AA B9 EA 4D CE CA 29 F3 BB 7A 5D 46 C0 D8 B9 83 E2 48 2C 2A D7 59 73 5A 5A B9 AA AE FB 31 D3 E7 18 B8 CA 66 C0 19 EC A0 A8 BE 31 2E 24 3E B4 7A 62 30 06 20 BD 51 CF 16 9A 91 94 C1 7A 42 E5 1B 34 D8 37 75 A9 8E 80 B2 D6 6F 4F 98 08 4A 44 8F E0 50 7E A2 7C 90 5A EE 72 B6 2A 8A 29 43 8B 6A 44 80 FF F7 2F 93 28 04 32 A5 5F DD 64 8A D9 3D 82 B9 EC F0 12 75 C0 91 4B AD 8E B3 AA F4 6B 12 9F 87 49 FE A4 25 A2 DC DD 7E 81 3A 08 FC 0C A7 84 1E DD 49 98 5C D8 BC 6D 5D 56 F1 7A B9 C6 7C EC 50 BA 42 24 40 56 3E CC E2 16 99 E4 35 C8 68 2B 62 66 39 36 72 C6 93 D8 B7",
    "21": "D0 03 A0 00 00 00 04 00 01 01 8B B9 9A DD F7 B5 60 11 09 55 01 45 05 FB 6B 5F 83 08 CE 27 00 00 00 03 00 60 9E 15 21 42 12 F6 30 8A CA 78 B8 0B D9 86 AC 28 75 16 84 6C 8D 54 8A 9E D0 A4 2E 7D 99 7C 90 2C 3E 12 2D 1B 9D C3 09 95 F4 E2 5C 75 DD 7E E0 A0 CE 29 3B 8C C0 2B 97 72 78 EF 25 6D 76 11 94 92 47 64 94 2F E7 14 FA 02 E4 D5 7F 28 2B A3 B2 B6 2C 9E 38 EF 65 17 82 3F 2C A8 31 BD DF 6D 36 3D",
    "22": "D0 03 A0 00 00 00 04 01 01 01 EA 95 0D D4 23 4F EB 7C 90 0C 0B E8 17 F6 4D E6 6E EE F7 C4 00 00 00 03 00 60 D2 01 07 16 C9 FB 52 64 D8 C9 1A 14 F4 F3 2F 89 81 EE 95 4F 20 08 7E D7 7C DC 58 68 43 17 28 D3 63 7C 63 2C CF 27 18 A4 F5 D9 2E A8 AB 16 6A B9 92 D2 DE 24 E9 FB DC 7C AB 97 29 40 1E 91 C5 02 D7 2B 39 F6 86 6F 5C 09 8B 12 43 B1 32 AF EE 65 F5 03 6E 16 83 23 11 63 38 F8 04 08 34 B9 87 25",
    "23": "D0 03 A0 00 00 00 04 02 01 01 AF 1C C1 FD 1C 1B C9 BC A0 7E 78 DA 6C BA 21 63 F1 69 CB B7 00 00 00 03 00 70 CF 42 64 E1 70 2D 34 CA 89 7D 1F 9B 66 C5 D6 36 91 EA CC 61 2C 8F 14 71 16 BB 22 D0 C4 63 49 5B D5 BA 70 FB 15 38 48 89 52 20 B8 AD EE C3 E7 BA B3 1E A2 2C 1D C9 97 2F A0 27 D5 42 65 BE BF 0A E3 A2 3A 8A 09 18 7F 21 C8 56 60 7B 98 BD A6 FC 90 81 16 81 6C 50 2B 3E 58 A1 45 25 4E EF EE 2A 33 35 11 02 24 02 8B 67 80 9D CB 80 58 E2 48 95",
    "24": "D0 03 A0 00 00 00 04 03 01 01 5A DD F2 1D 09 27 86 61 14 11 79 CB EF F2 72 EA 38 4B 13 BB 00 00 00 03 00 80 C2 49 07 47 FE 17 EB 05 84 C8 8D 47 B1 60 27 04 15 0A DC 88 C5 B9 98 BD 59 CE 04 3E DE BF 0F FE E3 09 3A C7 95 6A D3 B6 AD 45 54 C6 DE 19 A1 78 D6 DA 29 5B E1 5D 52 20 64 5E 3C 81 31 66 6F A4 BE 5B 84 FE 13 1E A4 4B 03 93 07 63 8B 9E 74 A8 C4 25 64 F8 92 A6 4D F1 CB 15 71 2B 73 6E 33 74 F1 BB B6 81 93 71 60 2D 89 70 E9 7B 90 07 93 C7 C2 A8 9A 4A 16 49 A5 9B E6 80 57 4D D0 B6 01 45",
    "25": "D0 03 A0 00 00 00 04 04 01 01 38 1A 03 5D A5 8B 48 2E E2 AF 75 F4 C3 F2 CA 46 9B A4 AA 6C 00 00 00 03 00 90 A6 DA 42 83 87 A5 02 D7 DD FB 7A 74 D3 F4 12 BE 76 26 27 19 7B 25 43 5B 7A 81 71 6A 70 01 57 DD D0 6F 7C C9 9D 6C A2 8C 24 70 52 7E 2C 03 61 6B 9C 59 21 73 57 C2 67 4F 58 3B 3B A5 C7 DC F2 83 86 92 D0 23 E3 56 24 20 B4 61 5C 43 9C A9 7C 44 DC 9A 24 9C FC E7 B3 BF B2 2F 68 22 8C 3A F1 33 29 AA 4A 61 3C F8 DD 85 35 02 37 3D 62 E4 9A B2 56 D2 BC 17 12 0E 54 AE DC ED 6D 96 A4 28 7A CC 5C 04 67 7D 4A 5A 32 0D B8 BE E2 F7 75 E5 FE C5",
    "26": "D0 03 A0 00 00 00 04 05 01 01 EB FA 0D 5D 06 D8 CE 70 2D A3 EA E8 90 70 1D 45 E2 74 C8 45 00 00 00 03 00 B0 B8 04 8A BC 30 C9 0D 97 63 36 54 3E 3F D7 09 1C 8F E4 80 0D F8 20 ED 55 E7 E9 48 13 ED 00 55 5B 57 3F EC A3 D8 4A F6 13 1A 65 1D 66 CF F4 28 4F B1 3B 63 5E DD 0E E4 01 76 D8 BF 04 B7 FD 1C 7B AC F9 AC 73 27 DF AA 8A A7 2D 10 DB 3B 8E 70 B2 DD D8 11 CB 41 96 52 5E A3 86 AC C3 3C 0D 9D 45 75 91 64 69 C4 E4 F5 3E 8E 1C 91 2C C6 18 CB 22 DD E7 C3 56 8E 90 02 2E 6B BA 77 02 02 E4 52 2A 2D D6 23 D1 80 E2 15 BD 1D 15 07 FE 3D C9 0C A3 10 D2 7B 3E FC CD 8F 83 DE 30 52 CA D1 E4 89 38 C6 8D 09 5A AC 91 B5 F3 7E 28 BB 49 EC 7E D5 97",
    "27": "D0 03 A0 00 00 00 04 06 01 01 F9 10 A1 50 4D 5F FB 79 3D 94 F3 B5 00 76 5E 1A BC AD 72 D9 00 00 00 03 00 F8 CB 26 FC 83 0B 43 78 5B 2B CE 37 C8 1E D3 34 62 2F 96 22 F4 C8 9A AE 64 10 46 B2 35 34 33 88 3F 30 7F B7 C9 74 16 2D A7 2F 7A 4E C7 5D 9D 65 73 36 86 5B 8D 30 23 D3 D6 45 66 76 25 C9 A0 7A 6B 7A 13 7C F0 C6 41 98 AE 38 FC 23 80 06 FB 26 03 F4 1F 4F 3B B9 DA 13 47 27 0F 2F 5D 8C 60 6E 42 09 58 C5 F7 D5 0A 71 DE 30 14 2F 70 DE 46 88 89 B5 E3 A0 86 95 B9 38 A5 0F C9 80 39 3A 9C BC E4 4A D2 D6 4F 63 0B B3 3A D3 F5 F5 FD 49 5D 31 F3 78 18 C1 D9 40 71 34 2E 07 F1 BE C2 19 4F 60 35 BA 5D ED 39 36 50 0E B8 2D FD A6 E8 AF B6 55 B1 EF 3D 0D 7E BF 86 B6 6D D9 F2 9F 6B 1D 32 4F E8 B2 6C E3 8A B2 01 3D D1 3F 61 1E 7A 59 4D 67 5C 44 32 35 0E A2 44 CC 34 F3 87 3C BA 06 59 29 87 A1 D7 E8 52 AD C2 2E F5 A2 EE 28 13 20 31 E4 8F 74 03 7E 3B 34 AB 74 7F",
    "28": "D0 03 A0 00 00 00 04 EF 01 01 21 76 6E BB 0E E1 22 AF B6 5D 78 45 B7 3D B4 6B AB 65 42 7A 00 00 00 03 00 F8 A1 91 CB 87 47 3F 29 34 9B 5D 60 A8 8B 3E AE E0 97 3A A6 F1 A0 82 F3 58 D8 49 FD DF F9 C0 91 F8 99 ED A9 79 2C AF 09 EF 28 F5 D2 24 04 B8 8A 22 93 EE BB C1 94 9C 43 BE A4 D6 0C FD 87 9A 15 39 54 4E 09 E0 F0 9F 60 F0 65 B2 BF 2A 13 EC C7 05 F3 D4 68 B9 D3 3A E7 7A D9 D3 F1 9C A4 0F 23 DC F5 EB 7C 04 DC 8F 69 EB A5 65 B1 EB CB 46 86 CD 27 47 85 53 0F F6 F6 E9 EE 43 AA 43 FD B0 2C E0 0D AE C1 5C 7B 8F D6 A9 B3 94 BA BA 41 9D 3F 6D C8 5E 16 56 9B E8 E7 69 89 68 8E FE A2 DF 22 FF 7D 35 C0 43 33 8D EA A9 82 A0 2B 86 6D E5 32 85 19 EB BC D6 F0 3C DD 68 66 73 84 7F 84 DB 65 1A B8 6C 28 CF 14 62 56 2C 57 7B 85 35 64 A2 90 C8 55 6D 81 85 31 26 8D 25 CC 98 A4 CC 6A 0B DF FF DA 2D CC A3 A9 4C 99 85 59 E3 07 FD DF 91 50 06 D9 A9 87 B0 7D DA EB 3B",
    "29": "D0 03 A0 00 00 00 03 01 01 01 D3 4A 6A 77 60 11 C7 E7 CE 3A EC 5F 03 AD 2F 8C FC 55 03 CC 00 00 00 03 00 80 C6 96 03 42 13 D7 D8 54 69 84 57 9D 1D 0F 0E A5 19 CF F8 DE FF C4 29 35 4C F3 A8 71 A6 F7 18 3F 12 28 DA 5C 74 70 C0 55 38 71 00 CB 93 5A 71 2C 4E 28 64 DF 5D 64 BA 93 FE 7E 63 E7 1F 25 B1 E5 F5 29 85 75 EB E1 C6 3A A6 17 70 69 17 91 1D C2 A7 5A C2 8B 25 1C 7E F4 0F 23 65 91 24 90 B9 39 BC A2 12 4A 30 A2 8F 54 40 2C 34 AE CA 33 1A B6 7E 1E 79 B2 85 DD 57 71 B5 D9 FF 79 EA 63 0B 75",
    "30": "D0 03 A0 00 00 00 03 07 01 01 B4 BC 56 CC 4E 88 32 49 32 CB C6 43 D6 89 8F 6F E5 93 B1 72 00 00 00 03 00 90 A8 9F 25 A5 6F A6 DA 25 8C 8C A8 B4 04 27 D9 27 B4 A1 EB 4D 7E A3 26 BB B1 2F 97 DE D7 0A E5 E4 48 0F C9 C5 E8 A9 72 17 71 10 A1 CC 31 8D 06 D2 F8 F5 C4 84 4A C5 FA 79 A4 DC 47 0B B1 1E D6 35 69 9C 17 08 1B 90 F1 B9 84 F1 2E 92 C1 C5 29 27 6D 8A F8 EC 7F 28 49 20 97 D8 CD 5B EC EA 16 FE 40 88 F6 CF AB 4A 1B 42 32 8A 1B 99 6F 92 78 B0 B7 E3 31 1C A5 EF 85 6C 2F 88 84 74 B8 36 12 A8 2E 4E 00 D0 CD 40 69 A6 78 31 40 43 3D 50 72 5F",
    "31": "D0 03 A0 00 00 00 03 08 01 01 20 D2 13 12 69 55 DE 20 5A DC 2F D2 82 2B D2 2D E2 1C F9 A8 00 00 00 03 00 B0 D9 FD 6E D7 5D 51 D0 E3 06 64 BD 15 70 23 EA A1 FF A8 71 E4 DA 65 67 2B 86 3D 25 5E 81 E1 37 A5 1D E4 F7 2B CC 9E 44 AC E1 21 27 F8 7E 26 3D 3A F9 DD 9C F3 5C A4 A7 B0 1E 90 70 00 BA 85 D2 49 54 C2 FC A3 07 48 25 DD D4 C0 C8 F1 86 CB 02 0F 68 3E 02 F2 DE AD 39 69 13 3F 06 F7 84 51 66 AC EB 57 CA 0F C2 60 34 45 46 98 11 D2 93 BF EF BA FA B5 76 31 B3 DD 91 E7 96 BF 85 0A 25 01 2F 1A E3 8F 05 AA 5C 4D 6D 03 B1 DC 2E 56 86 12 78 59 38 BB C9 B3 CD 3A 91 0C 1D A5 5A 5A 92 18 AC E0 F7 A2 12 87 75 26 82 F1 58 32 A6 78 D6 E1 ED 0B",
    "32": "D0 03 A0 00 00 00 03 09 01 01 1F F8 0A 40 17 3F 52 D7 D2 7E 0F 26 A1 46 A1 C8 CC B2 90 46 00 00 00 03 00 F8 9D 91 22 48 DE 0A 4E 39 C1 A7 DD E3 F6 D2 58 89 92 C1 A4 09 5A FB D1 82 4D 1B A7 48 47 F2 BC 49 26 D2 EF D9 04 B4 B5 49 54 CD 18 9A 54 C5 D1 17 96 54 F8 F9 B0 D2 AB 5F 03 57 EB 64 2F ED A9 5D 39 12 C6 57 69 45 FA B8 97 E7 06 2C AA 44 A4 AA 06 B8 FE 6E 3D BA 18 AF 6A E3 73 8E 30 42 9E E9 BE 03 42 7C 9D 64 F6 95 FA 8C AB 4B FE 37 68 53 EA 34 AD 1D 76 BF CA D1 59 08 C0 77 FF E6 DC 55 21 EC EF 5D 27 8A 96 E2 6F 57 35 9F FA ED A1 94 34 B9 37 F1 AD 99 9D C5 C4 1E B1 19 35 B4 4C 18 10 0E 85 7F 43 1A 4A 5A 6B B6 51 14 F1 74 C2 D7 B5 9F DF 23 7D 6B B1 DD 09 16 E6 44 D7 09 DE D5 64 81 47 7C 75 D9 5C DD 68 25 46 15 F7 74 0E C0 7F 33 0A C5 D6 7B CD 75 BF 23 D2 8A 14 08 26 C0 26 DB DE 97 1A 37 CD 3E F9 B8 DF 64 4A C3 85 01 05 01 EF C6 50 9D 7A 41",
    "33": "D0 03 A0 00 00 00 03 10 01 01 83 3B 19 47 77 80 36 B6 D7 59 FC E3 F6 18 DD EB 27 49 37 2C 00 00 00 03 00 80 9F 27 01 C0 90 9C CB D8 C3 ED 3E 07 1C 69 F7 76 16 00 22 FF 32 99 80 7E D7 A0 35 ED 57 52 77 0E 23 2D 56 CC 3B E1 59 BD 8F 0C A8 B5 94 35 68 89 22 F4 06 F5 5C 75 63 94 57 BB AB EF E9 A8 6B 22 69 EF 22 3E 34 B9 1A A6 DF 2C CA D0 3B 4A D4 B4 43 D6 15 75 CA 96 08 45 E6 C6 90 40 10 1E 23 1D 9E F8 11 AD 99 B0 71 50 65 A0 E6 61 44 9C 41 B4 B0 23 B7 71 6D 1E 4A FF 1C 90 70 4E 55 AE 12 25",
    "34": "D0 03 A0 00 00 00 65 11 01 01 D9 FD 62 C9 DD 4E 6D E7 74 1E 9A 17 FB 1F F2 C5 DB 94 8B CB 00 00 00 03 00 B0 A2 58 3A A4 07 46 E3 A6 3C 22 47 8F 57 6D 1E FC 5F B0 46 13 5A 6F C7 39 E8 2B 55 03 5F 71 B0 9B EB 56 6E DB 99 68 DD 64 9B 94 B6 DE DC 03 38 99 88 4E 90 8C 27 BE 1C D2 91 E5 43 6F 76 25 53 29 77 63 DA A3 B8 90 D7 78 C0 F0 1E 33 44 CE CD FB 3B A7 0D 7E 05 5B 8C 76 0D 01 79 A4 03 D6 B5 5F 2B 3B 08 39 12 B1 83 AD B7 92 74 41 BE D3 39 5A 19 9E EF E0 DE BD 1F 5F C3 26 40 33 DA 85 6F 4A 8B 93 91 68 85 BD 42 F9 C1 F4 56 AA B8 CF A8 3A C5 74 83 3E B5 E8 7B B9 D4 C0 06 A4 B5 34 6B D9 E1 7E 13 9A B6 55 2D 9C 58 BC 04 11 95 33 64 85",
    "35": "D0 03 A0 00 00 00 65 13 01 01 54 CF AE 61 71 50 DF A0 9D 3F 90 1C 91 23 52 45 23 EB ED F3 00 00 00 03 00 F8 A3 27 08 68 36 7E 6E 29 34 9F C2 74 3E E5 45 AC 53 BD 30 29 78 24 88 99 76 50 10 85 24 FD 05 1E 3B 6E AC A6 A9 A6 C1 44 1D 28 88 9A 5F 46 41 3C 8F 62 F3 64 5A AE B3 0A 15 21 EE F4 1F D4 F3 44 5B FA 1A B2 9F 9A C1 A7 4D 9A 16 B9 32 93 29 6C B0 91 62 B1 49 BA C2 2F 88 AD 8F 32 2D 68 4D 6B 49 A1 24 13 FC 1B 6A C7 0E DE DB 18 EC 15 85 51 9A 89 B5 0B 3D 03 E1 40 63 C2 CA 58 B7 C2 BA 7F B2 27 99 A3 3B CD E6 AF CB EB 4A 7D 64 91 1D 08 D1 8C 47 F9 BD 14 A9 FA D8 80 5A 15 DE 5A 38 94 5A 97 91 9B 7A B8 8E FA 11 A8 8C 0C D9 2C 6E E7 DC 35 2A B0 74 6A BF 13 58 59 13 C8 A4 E0 44 64 B7 79 09 C6 BD 94 34 1A 89 76 C4 76 9E A6 C0 D3 0A 60 F4 EE 8F A1 9E 76 7B 17 0D F4 FA 80 31 2D BA 61 DB 64 5D 5D 15 60 87 3E 26 74 E1 F6 20 08 3F 30 18 0B D9 6C A5 89",
}

# Expected replies (?? = any byte)
RX = {
    "Change Poll Mode Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Configuration Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "0201_AMEX_2212": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 3C 42 33 37 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 56 41 4C 55 45 44 20 43 55 53 54 4F 4D 45 52 20 20 20 20 20 20 ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 25 33 37 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 00",
    "0201_AMEX_2212 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "0240_AMEX_2212": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? 11 FF EE 13 3C 42 33 37 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 5E 56 41 4C 55 45 44 20 43 55 53 54 4F 4D 45 52 20 20 20 20 20 20 ?? ?? ?? ?? ?? 5E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? FF EE 14 25 33 37 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3D ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ??",
    "0240_AMEX_2212 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00",
    "9f39": "9F 39 01",
    "df30": "FF EE 01 ?? DF 30 01 00",
    "df30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "dfee26": "DF EE 26 01 11",
    "dfee26 (NEO2)": "DF EE 26 02",
}

replies = []         # replies of the last command
sent_at = None       # time of the last send()
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and add its replies to the list
    global sent_at
    sent_at = now_ms()
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        ok = str(DL.Get_RXResponse(0) or "").strip() != ""
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps reading until limit_ms after the send (or after this call when nothing was sent before it).
    global sent_at
    end = (now_ms() if sent_at is None else sent_at) + limit_ms
    sent_at = None
    while True:
        if count_replies(RX[name]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() >= end:
            break
        if not read_more():
            time.sleep(0.01)
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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


def count_replies(pattern):
    n = len([r for r in replies if matches(r, pattern)])
    if n == 0 and matches(" ".join(replies), pattern):
        n = 1       # one reply that came in several pieces
    return n


def read_more():
    # Read data that arrived without a new command (card tap ...)
    try:
        reply = DL.GetResponse()
    except Exception:
        reply = ""
    if not reply:
        return False
    replies.append(spaced(reply))
    return True


def clear_replies():
    # Forget everything received before
    global sent_at
    del replies[:]
    sent_at = None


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


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


#  ApplePay under Poll on demand + Burst mode OFF with AMEX card
# =====================================================================
result = 1
result1 = result2 = result3 = result4 = result5 = result6 = 0
TIMEOUTS = {
    "Poll on demand": 3000,
    "Burst Off": 3000,
    "Burst Off (NEO2)": 3000,
    "Set group 2": 3000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Applepay0022")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    if result:
        pause(400)
        clear_replies()
        log("--- Poll on demand")
        send("Poll on demand")
        result = wait("Change Poll Mode Response", 3000)

    if result:
        pause(400)
        clear_replies()
        log("--- Burst Off *** %s" % readerType)

        if readerType != "NEO2":
            send("Burst Off")
        else:
            send("Burst Off (NEO2)")
        result = wait("Configuration Change Response", 3000)

    if readerType == "NEO2":
        if result:
            clear_replies()
            log("--- Set group/ AID/ CA Public key")
            # Docklight sends sequences "1" .. "35" without checking the responses
            for i in range(1, 36):
                send(str(i))
                pause(200)
    else:
        if result:
            clear_replies()
            log("--- Set group 2")
            send("Set group 2")
            result = wait("Configuration Change Response", 3000)
    # ------------------------------------------------------------ AT 02-01
    if result:
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap Applepay AMEX card", 0)
        log("--- ACT (02-01)")
        send("ACT (02-01)")

        if readerType != "NEO2":
            result1 = wait("0201_AMEX_2212", 5000)
        else:
            result1 = wait("0201_AMEX_2212 (NEO2)", 5000)

        if readerType != "NEO2":
            result2 = wait("dfee26", 3000)
        else:
            result2 = wait("dfee26 (NEO2)", 3000)
        result3 = wait("9f39", 3000)

        if readerType != "NEO2":
            result4 = wait("df30", 3000)
        else:
            result4 = wait("df30 (NEO2)", 3000)

        if not result1 or not result2 or not result3 or not result4:
            result = 0

            if not result1: log("Data: incorrect!")

            if not result2: log("Tag DFEE26: incorrect!")

            if not result3: log("Tag 9F39: incorrect!")

            if not result4: log("Tag DF30: incorrect!")
        # -------------------------------------------------------- AT 02-40
        # (inside the same block as in the .pts: 02-40 runs even if the 02-01 checks failed)
        clear_replies()
        DL.ShowMessageBox("", "Click OK --> Tap Applepay AMEX card", 0)
        log("--- ACT (02-40)")
        send("ACT (02-40)")
        pause(2000)
        # Docklight counts the next wait from the WaitForSequence call (after the 2 s pause)
        sent_at = None

        if readerType != "NEO2":
            result1 = wait("0240_AMEX_2212", 5000)
        else:
            result1 = wait("0240_AMEX_2212 (NEO2)", 5000)

        if readerType != "NEO2":
            result2 = wait("dfee26", 3000)
        else:
            result2 = wait("dfee26 (NEO2)", 3000)
        result5 = wait("9f39", 3000)

        if readerType != "NEO2":
            result6 = wait("df30", 3000)
        else:
            result6 = wait("df30 (NEO2)", 3000)

        if not result1 or not result2 or not result5 or not result6:
            result = 0

            if not result1: log("Data: incorrect!")

            if not result2: log("Tag DFEE26: incorrect!")

            if not result5: log("Tag 9F39: incorrect!")

            if not result6: log("Tag DF30: incorrect!")
    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
