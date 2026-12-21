import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ST104.txt, command body, original frame)
SEQ = {
    "04-F0": ("04-F0", "04 F0", "56 69 56 4F 74 65 63 68 32 00 04 F0 00 00 44 4D"),
    "MC CAPK_Real card": ("MC CAPK_Real card", "D0 03 A0 00 00 00 04 06 01 01 F9 10 A1 50 4D 5F FB 79 3D 94 F3 B5 00 76 5E 1A BC AD 72 D9 00 00 00 03 00 F8 CB 26 FC 83 0B 43 78 5B 2B CE 37 C8 1E D3 34 62 2F 96 22 F4 C8 9A AE 64 10 46 B2 35 34 33 88 3F 30 7F B7 C9 74 16 2D A7 2F 7A 4E C7 5D 9D 65 73 36 86 5B 8D 30 23 D3 D6 45 66 76 25 C9 A0 7A 6B 7A 13 7C F0 C6 41 98 AE 38 FC 23 80 06 FB 26 03 F4 1F 4F 3B B9 DA 13 47 27 0F 2F 5D 8C 60 6E 42 09 58 C5 F7 D5 0A 71 DE 30 14 2F 70 DE 46 88 89 B5 E3 A0 86 95 B9 38 A5 0F C9 80 39 3A 9C BC E4 4A D2 D6 4F 63 0B B3 3A D3 F5 F5 FD 49 5D 31 F3 78 18 C1 D9 40 71 34 2E 07 F1 BE C2 19 4F 60 35 BA 5D ED 39 36 50 0E B8 2D FD A6 E8 AF B6 55 B1 EF 3D 0D 7E BF 86 B6 6D D9 F2 9F 6B 1D 32 4F E8 B2 6C E3 8A B2 01 3D D1 3F 61 1E 7A 59 4D 67 5C 44 32 35 0E A2 44 CC 34 F3 87 3C BA 06 59 29 87 A1 D7 E8 52 AD C2 2E F5 A2 EE 28 13 20 31 E4 8F 74 03 7E 3B 34 AB 74 7F", "56 69 56 4F 74 65 63 68 32 00 D0 03 01 1A A0 00 00 00 04 06 01 01 F9 10 A1 50 4D 5F FB 79 3D 94 F3 B5 00 76 5E 1A BC AD 72 D9 00 00 00 03 00 F8 CB 26 FC 83 0B 43 78 5B 2B CE 37 C8 1E D3 34 62 2F 96 22 F4 C8 9A AE 64 10 46 B2 35 34 33 88 3F 30 7F B7 C9 74 16 2D A7 2F 7A 4E C7 5D 9D 65 73 36 86 5B 8D 30 23 D3 D6 45 66 76 25 C9 A0 7A 6B 7A 13 7C F0 C6 41 98 AE 38 FC 23 80 06 FB 26 03 F4 1F 4F 3B B9 DA 13 47 27 0F 2F 5D 8C 60 6E 42 09 58 C5 F7 D5 0A 71 DE 30 14 2F 70 DE 46 88 89 B5 E3 A0 86 95 B9 38 A5 0F C9 80 39 3A 9C BC E4 4A D2 D6 4F 63 0B B3 3A D3 F5 F5 FD 49 5D 31 F3 78 18 C1 D9 40 71 34 2E 07 F1 BE C2 19 4F 60 35 BA 5D ED 39 36 50 0E B8 2D FD A6 E8 AF B6 55 B1 EF 3D 0D 7E BF 86 B6 6D D9 F2 9F 6B 1D 32 4F E8 B2 6C E3 8A B2 01 3D D1 3F 61 1E 7A 59 4D 67 5C 44 32 35 0E A2 44 CC 34 F3 87 3C BA 06 59 29 87 A1 D7 E8 52 AD C2 2E F5 A2 EE 28 13 20 31 E4 8F 74 03 7E 3B 34 AB 74 7F 87 FE"),
    "C7-65 set private key": ("C7-65 set private key", "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", "56 69 56 4F 74 65 63 68 32 00 C7 65 00 24 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D 00 00"),
    "poll on demand": ("poll on demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "burst mode off": ("burst mode off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "burst mode off (NEO2)": ("burst mode off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "02-01 Get VAS Only": ("02-01 Get VAS Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00 00 00"),
    "02-40 Get VAS Only": ("02-40 Get VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00 00 00"),
    "02-01 Secure Get VAS Only": ("02-01 Secure Get VAS Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 00 00"),
    "02-40 Secure Get VAS Only": ("02-40 Secure Get VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 00 00"),
    "02-01 Get VAS AND Payment": ("02-01 Get VAS AND Payment", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00 00 00"),
    "02-40 Get VAS AND Payment": ("02-40 Get VAS AND Payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00 00 00"),
    "02-01 Secure Get VAS AND Payment": ("02-01 Secure Get VAS AND Payment", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00 00 00"),
    "02-40 Secure Get VAS AND Payment": ("02-40 Secure Get VAS AND Payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00 00 00"),
    "02-01 Get VAS OR Payment": ("02-01 Get VAS OR Payment", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00 00 00"),
    "02-40 Get VAS OR Payment": ("02-40 Get VAS OR Payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00 00 00"),
    "02-01 Secure Get VAS OR Payment": ("02-01 Secure Get VAS OR Payment", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00 00 00"),
    "02-40 Secure Get VAS OR Payment": ("02-40 Secure Get VAS OR Payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00 00 00"),
    "02-01 Push VAS Only": ("02-01 Push VAS Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", "56 69 56 4F 74 65 63 68 32 00 02 01 00 66 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65 00 00"),
    "02-40 Push VAS Only": ("02-40 Push VAS Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", "56 69 56 4F 74 65 63 68 32 00 02 40 00 66 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65 00 00"),
    "02-01 Push VAS AND Payment": ("02-01 Push VAS AND Payment", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", "56 69 56 4F 74 65 63 68 32 00 02 01 00 FD 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 00 00"),
    "02-40 Push VAS AND Payment": ("02-40 Push VAS AND Payment", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", "56 69 56 4F 74 65 63 68 32 00 02 40 00 FD 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 00 00"),
    "02-01 Payment Only": ("02-01 Payment Only", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03", "56 69 56 4F 74 65 63 68 32 00 02 01 00 21 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03 00 00"),
    "02-40 Payment Only": ("02-40 Payment Only", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 21 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-01 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 ?? FF EE 1F 04",
    "02-01 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "02-40 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04",
    "02-40 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "D0 xx": "56 69 56 4F 74 65 63 68 32 00 D0",
}
RX_ORDER = ["C7 00", "01-01 resp 00", "04-00 resp 00", "02 23", "02-01 0a resp", "02-01 0a resp (NEO2)", "02-40 0a resp", "02-40 0a resp (NEO2)", "D0 xx"]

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
#  Converted from ST104.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ST104"
at = EMPTY
card = EMPTY
k = EMPTY
platformcheck = EMPTY
readercheck = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST104")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    platformcheck = msgbox("Is this NEO3/4 project?", 4)
    readercheck = msgbox("Is data enryption ON?", 4)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on demand")
        send("poll on demand", tmo=3000)
        result = wait("01-01 resp 00", 1, 3000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst mode off")
        if vb_ne(readerType, "NEO2"):
            send("burst mode off", tmo=3000)
        if vb_eq(readerType, "NEO2"):
            send("burst mode off (NEO2)", tmo=3000)
        result = wait("04-00 resp 00", 1, 3000)
    if vb_ne(result, 0):
        pause(500)
        reset()
        log("\r\n")
        log("--- Set MC CAPK_Real card")
        send("MC CAPK_Real card", tmo=10000)
        result = wait("D0 xx", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- C7-65 set private key")
        send("C7-65 set private key", tmo=3000)
        result = wait("C7 00", 1, 3000)
        pause(1000)
    if vb_ne(result, 0):
        k = 1
        _t1_end = vb_num(13)
        _t1_step = vb_num(1)
        while (vb_num(k) <= _t1_end) if _t1_step >= 0 else (vb_num(k) >= _t1_end):
            if vb_ne(result, 0):
                if truthy(vb_or(vb_eq(k, 1), vb_eq(k, 7))):
                    at = "Get VAS Only"
                if truthy(vb_or(vb_eq(k, 2), vb_eq(k, 8))):
                    at = "Get VAS AND Payment"
                if truthy(vb_or(vb_eq(k, 3), vb_eq(k, 9))):
                    at = "Get VAS OR Payment"
                if truthy(vb_or(vb_eq(k, 4), vb_eq(k, 10))):
                    at = "Push VAS Only"
                if truthy(vb_or(vb_eq(k, 5), vb_eq(k, 11))):
                    at = "Push VAS AND Payment"
                if truthy(vb_or(vb_eq(k, 6), vb_eq(k, 12))):
                    at = "Payment Only"
                if vb_le(k, 6):
                    card = "VISA qVSDC card"
                if vb_ge(k, 7):
                    card = "MasterCard MChip card"
                if vb_eq(k, 13):
                    card = "Phone (via AndroidPay)"
                    at = "Payment Only"
                if vb_eq(readercheck, 7):
                    if vb_ne(result, 0):
                        reset()
                        log(cat("\r\n", ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> ", at))
                        log(cat("--- 02-01 ", at, " w/ ", card))
                        msgbox(cat("Click OK --> Tap ", card), 0)
                        send(cat("02-01 ", at), tmo=10000)
                        if vb_ne(readerType, "NEO2"):
                            if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(k, 2), vb_eq(k, 3)), vb_eq(k, 6)), vb_eq(k, 8)), vb_eq(k, 9)), vb_eq(k, 12)), vb_eq(k, 13))):
                                result = wait("02 23", 1, 10000)
                                pause(1000)
                            else:
                                result = wait("02-01 0a resp", 1, 6000)
                                pause(1000)
                        elif vb_eq(readerType, "NEO2"):
                            if vb_eq(platformcheck, 7):
                                result = wait("02 23", 1, 10000)
                            if vb_eq(platformcheck, 6):
                                if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(k, 2), vb_eq(k, 3)), vb_eq(k, 5)), vb_eq(k, 6)), vb_eq(k, 8)), vb_eq(k, 9)), vb_eq(k, 11)), vb_eq(k, 12)), vb_eq(k, 13))):
                                    result = wait("02 23", 1, 10000)
                                    pause(1000)
                                else:
                                    result = wait("02-01 0a resp (NEO2)", 1, 6000)
                                    pause(1000)
                            pause(1000)
                if vb_ne(result, 0):
                    reset()
                    log("\r\n")
                    log(cat("--- 02-40 ", at, " w/ ", card))
                    msgbox(cat("Click OK --> Tap ", card), 0)
                    send(cat("02-40 ", at), tmo=10000)
                    if vb_ne(readerType, "NEO2"):
                        if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(k, 2), vb_eq(k, 3)), vb_eq(k, 6)), vb_eq(k, 8)), vb_eq(k, 9)), vb_eq(k, 12)), vb_eq(k, 13))):
                            result = wait("02 23", 1, 10000)
                            pause(1000)
                        else:
                            result = wait("02-40 0a resp", 1, 6000)
                            pause(1000)
                    elif vb_eq(readerType, "NEO2"):
                        if vb_eq(platformcheck, 7):
                            result = wait("02 23", 1, 10000)
                        if vb_eq(platformcheck, 6):
                            if truthy(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_or(vb_eq(k, 2), vb_eq(k, 3)), vb_eq(k, 5)), vb_eq(k, 6)), vb_eq(k, 8)), vb_eq(k, 9)), vb_eq(k, 11)), vb_eq(k, 12)), vb_eq(k, 13))):
                                result = wait("02 23", 1, 10000)
                                pause(1000)
                            else:
                                result = wait("02-40 0a resp (NEO2)", 1, 6000)
                                pause(1000)
                        pause(1000)
            k = vb_num(k) + _t1_step
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
