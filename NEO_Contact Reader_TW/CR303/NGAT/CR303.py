import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR303.txt, command body, original frame)
SEQ = {
    "01-01-----Poll on Demand": ("01-01-----Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "04-00-----Burst OFF": ("04-00-----Burst OFF", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "04-00-----Burst OFF (NEO2)": ("04-00-----Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "60-03 Contact Set Application Data (VISA)": ("60-03 Contact Set Application Data (VISA)", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 F3 97"),
    "60-0A Contact Set CA Public Key": ("60-0A Contact Set CA Public Key", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 8C E0"),
    "60-06 4C config - NEO3-15693 (FastEMV ON)": ("60-06 4C config - NEO3-15693 (FastEMV ON)", "60 06 1F 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 33 03 60 08 C8 9F 35 01 25 9F 40 05 60 00 00 50 01 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00 DF 10 02 65 6E DF 11 01 01 DF 26 01 01 DF 27 01 00 DF ED 46 01 0D DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1A 62 4F 50 56 57 5A 82 84 87 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 38 9F 39 9F 3C 9F 40 9F 41 9F 53 9F 6E 9F 7C 5F 20 5F 28 5F 2D 5F 56 DF EE 23 DF EE 26 FF EE 01 DF EE 1B 08 30 30 30 31 30 35 00 00 DF EE 1F 01 80 DF EE 22 03 32 3C 3C DF EF 4B 03 7F 00 00 DF EF 62 01 00 DF EF 7D 01 03 DF EF 7E 08 50 01 50 05 50 09 50 25", "56 69 56 4F 74 65 63 68 32 00 60 06 01 53 1F 00 5F 2A 02 08 40 5F 36 01 02 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 15 02 59 99 9F 16 0F 56 50 33 33 35 30 5F 57 50 5F 55 4E 41 00 00 9F 1A 02 08 40 9F 1B 04 00 00 00 00 9F 1C 08 57 50 00 00 00 00 00 00 9F 33 03 60 08 C8 9F 35 01 25 9F 40 05 60 00 00 50 01 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00 DF 10 02 65 6E DF 11 01 01 DF 26 01 01 DF 27 01 00 DF ED 46 01 0D DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1A 62 4F 50 56 57 5A 82 84 87 8A 95 9A 9B 9C 5F 24 5F 2A 5F 30 5F 34 9F 02 9F 03 9F 06 9F 07 9F 08 9F 09 9F 11 9F 0D 9F 0E 9F 0F 9F 10 9F 12 9F 1A 9F 1E 9F 21 9F 26 9F 27 9F 33 9F 34 9F 35 9F 36 9F 37 9F 38 9F 39 9F 3C 9F 40 9F 41 9F 53 9F 6E 9F 7C 5F 20 5F 28 5F 2D 5F 56 DF EE 23 DF EE 26 FF EE 01 DF EE 1B 08 30 30 30 31 30 35 00 00 DF EE 1F 01 80 DF EE 22 03 32 3C 3C DF EF 4B 03 7F 00 00 DF EF 62 01 00 DF EF 7D 01 03 DF EF 7E 08 50 01 50 05 50 09 50 25 B7 0C"),
    "02-40 (enable 3 interface ON)": ("02-40 (enable 3 interface ON)", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 07 DF EF 3C 03 01 00 60", "56 69 56 4F 74 65 63 68 32 00 02 40 00 21 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 07 DF EF 3C 03 01 00 60 E6 53"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
    "60-16 Set Terminal config_4C": ("60-16 Set Terminal config_4C", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
    "05-01 Cancel transaction": ("05-01 Cancel transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "60-06 4C config - DFED46 = 01": ("60-06 4C config - DFED46 = 01", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 01 00 00"),
    "60-06 4C config - DFED46 = 07": ("60-06 4C config - DFED46 = 07", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 07", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 07 00 00"),
    "First response control = Send First Response 0x63": ("First response control = Send First Response 0x63", "04 00 DF ED 59 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF ED 59 01 00 00 00"),
    "03-03": ("03-03", "03 03 00", "56 69 56 4F 74 65 63 68 32 00 03 03 00 01 00 1D 8D"),
    "60-03 Set AMEX AID": ("60-03 Set AMEX AID", "60 03 06 00 A0 00 00 00 25 01 0F 00 5F 2A 02 08 40 5F 36 01 02 5F 57 01 00 9F 01 06 56 50 00 00 00 00 9F 09 02 00 01 9F 1B 04 00 00 00 00 DF 13 05 DC 50 FC 98 00 DF 14 05 00 10 00 00 00 DF 15 05 DE 00 FC 98 00 DF 17 04 00 00 00 00 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", "56 69 56 4F 74 65 63 68 32 00 60 03 00 64 06 00 A0 00 00 00 25 01 0F 00 5F 2A 02 08 40 5F 36 01 02 5F 57 01 00 9F 01 06 56 50 00 00 00 00 9F 09 02 00 01 9F 1B 04 00 00 00 00 DF 13 05 DC 50 FC 98 00 DF 14 05 00 10 00 00 00 DF 15 05 DE 00 FC 98 00 DF 17 04 00 00 00 00 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 62 9F"),
    "60-03 Set Discover AID": ("60-03 Set Discover AID", "60 03 07 00 A0 00 00 01 52 30 10 0F 00 5F 2A 02 08 40 5F 36 01 02 5F 57 01 00 9F 01 06 56 50 00 00 00 00 9F 09 02 00 01 9F 1B 04 00 00 00 00 DF 13 05 DC 00 00 20 00 DF 14 05 00 10 00 00 00 DF 15 05 FC E0 9C F8 00 DF 17 04 00 00 00 00 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 01 52 30 10 0F 00 5F 2A 02 08 40 5F 36 01 02 5F 57 01 00 9F 01 06 56 50 00 00 00 00 9F 09 02 00 01 9F 1B 04 00 00 00 00 DF 13 05 DC 00 00 20 00 DF 14 05 00 10 00 00 00 DF 15 05 FC E0 9C F8 00 DF 17 04 00 00 00 00 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 F3 CD"),
    "60-0A 1": ("60-0A 1", "60 0A A0 00 00 00 03 89 01 01 71 70 85 0B 97 F8 39 52 04 5C F9 CA 8B 76 12 DF EB 69 E9 EF 00 00 00 03 C0 00 E5 E1 95 70 5C E6 1A 06 72 B8 36 7E 7A 51 71 39 27 A0 42 89 EA 30 83 28 FA D2 80 71 EC EA E8 89 B3 C4 F2 9A C3 BD E4 67 72 B0 0D 42 FD 05 F2 72 28 82 0F 26 93 99 0F 81 B0 F6 92 8E 24 0D 95 7E C4 48 43 54 CD 5E 5C A9 09 2B 44 47 41 A0 39 4D 34 76 65 12 32 47 4A 9B 87 A9 61 DA 8D D9 6D 90 F0 36 E9 B3 C5 2F B0 97 66 BD A4 D6 BC 3B DA DB C8 91 22 B7 40 68 F8 FA 04 02 6C 5F A8 EF 39 8B C3 AB 39 92 A8 7F 6A 78 5C C7 79 BA 99 F1 70 95 66 23 D6 7A 18 EB 83 24 26 3D 62 6B E8 5B FF 77 B8 B9 81 C0 A3 F7 84 9C 4F 3D 8E 20 54 29 55 D1 91 28 19 85 47 B4 7A E3 4D F6 7F 28 BE 43 3F 33", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 E2 A0 00 00 00 03 89 01 01 71 70 85 0B 97 F8 39 52 04 5C F9 CA 8B 76 12 DF EB 69 E9 EF 00 00 00 03 C0 00 E5 E1 95 70 5C E6 1A 06 72 B8 36 7E 7A 51 71 39 27 A0 42 89 EA 30 83 28 FA D2 80 71 EC EA E8 89 B3 C4 F2 9A C3 BD E4 67 72 B0 0D 42 FD 05 F2 72 28 82 0F 26 93 99 0F 81 B0 F6 92 8E 24 0D 95 7E C4 48 43 54 CD 5E 5C A9 09 2B 44 47 41 A0 39 4D 34 76 65 12 32 47 4A 9B 87 A9 61 DA 8D D9 6D 90 F0 36 E9 B3 C5 2F B0 97 66 BD A4 D6 BC 3B DA DB C8 91 22 B7 40 68 F8 FA 04 02 6C 5F A8 EF 39 8B C3 AB 39 92 A8 7F 6A 78 5C C7 79 BA 99 F1 70 95 66 23 D6 7A 18 EB 83 24 26 3D 62 6B E8 5B FF 77 B8 B9 81 C0 A3 F7 84 9C 4F 3D 8E 20 54 29 55 D1 91 28 19 85 47 B4 7A E3 4D F6 7F 28 BE 43 3F 33 EA 63"),
    "60-0A 2": ("60-0A 2", "60 0A A0 00 00 00 03 92 01 01 42 9C 95 4A 38 59 CE F9 12 95 F6 63 C9 63 E5 82 ED 6E B2 53 00 00 00 03 B0 00 99 6A F5 6F 56 91 87 D0 92 93 C1 48 10 45 0E D8 EE 33 57 39 7B 18 A2 45 8E FA A9 2D A3 B6 DF 65 14 EC 06 01 95 31 8F D4 3B E9 B8 F0 CC 66 9E 3F 84 40 57 CB DD F8 BD A1 91 BB 64 47 3B C8 DC 9A 73 0D B8 F6 B4 ED E3 92 41 86 FF D9 B8 C7 73 57 89 C2 3A 36 BA 0B 8A F6 53 72 EB 57 EA 5D 89 E7 D1 4E 9C 7B 6B 55 74 60 F1 08 85 DA 16 AC 92 3F 15 AF 37 58 F0 F0 3E BD 3C 5C 2C 94 9C BA 30 6D B4 4E 6A 2C 07 6C 5F 67 E2 81 D7 EF 56 78 5D C4 D7 59 45 E4 91 F0 19 18 80 0A 9E 2D C6 6F 60 08 05 66 CE 0D AF 8D 17 EA D4 6A D8 E3 0A 24 7C 9F", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 00 03 92 01 01 42 9C 95 4A 38 59 CE F9 12 95 F6 63 C9 63 E5 82 ED 6E B2 53 00 00 00 03 B0 00 99 6A F5 6F 56 91 87 D0 92 93 C1 48 10 45 0E D8 EE 33 57 39 7B 18 A2 45 8E FA A9 2D A3 B6 DF 65 14 EC 06 01 95 31 8F D4 3B E9 B8 F0 CC 66 9E 3F 84 40 57 CB DD F8 BD A1 91 BB 64 47 3B C8 DC 9A 73 0D B8 F6 B4 ED E3 92 41 86 FF D9 B8 C7 73 57 89 C2 3A 36 BA 0B 8A F6 53 72 EB 57 EA 5D 89 E7 D1 4E 9C 7B 6B 55 74 60 F1 08 85 DA 16 AC 92 3F 15 AF 37 58 F0 F0 3E BD 3C 5C 2C 94 9C BA 30 6D B4 4E 6A 2C 07 6C 5F 67 E2 81 D7 EF 56 78 5D C4 D7 59 45 E4 91 F0 19 18 80 0A 9E 2D C6 6F 60 08 05 66 CE 0D AF 8D 17 EA D4 6A D8 E3 0A 24 7C 9F 3B 12"),
    "60-0A 3": ("60-0A 3", "60 0A A0 00 00 00 03 94 01 01 C4 A3 C4 3C CF 87 32 7D 13 6B 80 41 60 E4 7D 43 B6 0E 6E 0F 00 00 00 03 F8 00 AC D2 B1 23 02 EE 64 4F 3F 83 5A BD 1F C7 A6 F6 2C CE 48 FF EC 62 2A A8 EF 06 2B EF 6F B8 BA 8B C6 8B BF 6A B5 87 0E ED 57 9B C3 97 3E 12 13 03 D3 48 41 A7 96 D6 DC BC 41 DB F9 E5 2C 46 09 79 5C 0C CF 7E E8 6F A1 D5 CB 04 10 71 ED 2C 51 D2 20 2F 63 F1 15 6C 58 A9 2D 38 BC 60 BD F4 24 E1 77 6E 2B C9 64 80 78 A0 3B 36 FB 55 43 75 FC 53 D5 7C 73 F5 16 0E A5 9F 3A FC 53 98 EC 7B 67 75 8D 65 C9 BF F7 82 8B 6B 82 D4 BE 12 4A 41 6A B7 30 19 14 31 1E A4 62 C1 9F 77 1F 31 B3 B5 73 36 00 0D FF 73 2D 3B 83 DE 07 05 2D 73 03 54 D2 97 BE C7 28 71 DC CF 0E 19 3F 17 1A BA 27 EE 46 4C 6A 97 69 09 43 D5 9B DA BB 2A 27 EB 71 CE EB DA FA 11 76 04 64 78 FD 62 FE C4 52 D5 CA 39 32 96 53 0A A3 F4 19 27 AD FE 43 4A 2D F2 AE 30 54 F8 84 06 57 A2 6E 0F C6 17", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 00 03 94 01 01 C4 A3 C4 3C CF 87 32 7D 13 6B 80 41 60 E4 7D 43 B6 0E 6E 0F 00 00 00 03 F8 00 AC D2 B1 23 02 EE 64 4F 3F 83 5A BD 1F C7 A6 F6 2C CE 48 FF EC 62 2A A8 EF 06 2B EF 6F B8 BA 8B C6 8B BF 6A B5 87 0E ED 57 9B C3 97 3E 12 13 03 D3 48 41 A7 96 D6 DC BC 41 DB F9 E5 2C 46 09 79 5C 0C CF 7E E8 6F A1 D5 CB 04 10 71 ED 2C 51 D2 20 2F 63 F1 15 6C 58 A9 2D 38 BC 60 BD F4 24 E1 77 6E 2B C9 64 80 78 A0 3B 36 FB 55 43 75 FC 53 D5 7C 73 F5 16 0E A5 9F 3A FC 53 98 EC 7B 67 75 8D 65 C9 BF F7 82 8B 6B 82 D4 BE 12 4A 41 6A B7 30 19 14 31 1E A4 62 C1 9F 77 1F 31 B3 B5 73 36 00 0D FF 73 2D 3B 83 DE 07 05 2D 73 03 54 D2 97 BE C7 28 71 DC CF 0E 19 3F 17 1A BA 27 EE 46 4C 6A 97 69 09 43 D5 9B DA BB 2A 27 EB 71 CE EB DA FA 11 76 04 64 78 FD 62 FE C4 52 D5 CA 39 32 96 53 0A A3 F4 19 27 AD FE 43 4A 2D F2 AE 30 54 F8 84 06 57 A2 6E 0F C6 17 47 9C"),
    "60-0A 4": ("60-0A 4", "60 0A A0 00 00 00 04 EF 01 01 21 76 6E BB 0E E1 22 AF B6 5D 78 45 B7 3D B4 6B AB 65 42 7A 00 00 00 03 F8 00 A1 91 CB 87 47 3F 29 34 9B 5D 60 A8 8B 3E AE E0 97 3A A6 F1 A0 82 F3 58 D8 49 FD DF F9 C0 91 F8 99 ED A9 79 2C AF 09 EF 28 F5 D2 24 04 B8 8A 22 93 EE BB C1 94 9C 43 BE A4 D6 0C FD 87 9A 15 39 54 4E 09 E0 F0 9F 60 F0 65 B2 BF 2A 13 EC C7 05 F3 D4 68 B9 D3 3A E7 7A D9 D3 F1 9C A4 0F 23 DC F5 EB 7C 04 DC 8F 69 EB A5 65 B1 EB CB 46 86 CD 27 47 85 53 0F F6 F6 E9 EE 43 AA 43 FD B0 2C E0 0D AE C1 5C 7B 8F D6 A9 B3 94 BA BA 41 9D 3F 6D C8 5E 16 56 9B E8 E7 69 89 68 8E FE A2 DF 22 FF 7D 35 C0 43 33 8D EA A9 82 A0 2B 86 6D E5 32 85 19 EB BC D6 F0 3C DD 68 66 73 84 7F 84 DB 65 1A B8 6C 28 CF 14 62 56 2C 57 7B 85 35 64 A2 90 C8 55 6D 81 85 31 26 8D 25 CC 98 A4 CC 6A 0B DF FF DA 2D CC A3 A9 4C 99 85 59 E3 07 FD DF 91 50 06 D9 A9 87 B0 7D DA EB 3B", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 00 04 EF 01 01 21 76 6E BB 0E E1 22 AF B6 5D 78 45 B7 3D B4 6B AB 65 42 7A 00 00 00 03 F8 00 A1 91 CB 87 47 3F 29 34 9B 5D 60 A8 8B 3E AE E0 97 3A A6 F1 A0 82 F3 58 D8 49 FD DF F9 C0 91 F8 99 ED A9 79 2C AF 09 EF 28 F5 D2 24 04 B8 8A 22 93 EE BB C1 94 9C 43 BE A4 D6 0C FD 87 9A 15 39 54 4E 09 E0 F0 9F 60 F0 65 B2 BF 2A 13 EC C7 05 F3 D4 68 B9 D3 3A E7 7A D9 D3 F1 9C A4 0F 23 DC F5 EB 7C 04 DC 8F 69 EB A5 65 B1 EB CB 46 86 CD 27 47 85 53 0F F6 F6 E9 EE 43 AA 43 FD B0 2C E0 0D AE C1 5C 7B 8F D6 A9 B3 94 BA BA 41 9D 3F 6D C8 5E 16 56 9B E8 E7 69 89 68 8E FE A2 DF 22 FF 7D 35 C0 43 33 8D EA A9 82 A0 2B 86 6D E5 32 85 19 EB BC D6 F0 3C DD 68 66 73 84 7F 84 DB 65 1A B8 6C 28 CF 14 62 56 2C 57 7B 85 35 64 A2 90 C8 55 6D 81 85 31 26 8D 25 CC 98 A4 CC 6A 0B DF FF DA 2D CC A3 A9 4C 99 85 59 E3 07 FD DF 91 50 06 D9 A9 87 B0 7D DA EB 3B 9A B8"),
    "60-0A 5": ("60-0A 5", "60 0A A0 00 00 00 04 F1 01 01 D8 E6 8D A1 67 AB 5A 85 D8 C3 D5 5E CB 9B 05 17 A1 A5 B4 BB 00 00 00 03 B0 00 A0 DC F4 BD E1 9C 35 46 B4 B6 F0 41 4D 17 4D DE 29 4A AB BB 82 8C 5A 83 4D 73 AA E2 7C 99 B0 B0 53 A9 02 78 00 72 39 B6 45 9F F0 BB CD 7B 4B 9C 6C 50 AC 02 CE 91 36 8D A1 BD 21 AA EA DB C6 53 47 33 7D 89 B6 8F 5C 99 A0 9D 05 BE 02 DD 1F 8C 5B A2 0E 2F 13 FB 2A 27 C4 1D 3F 85 CA D5 CF 66 68 E7 58 51 EC 66 ED BF 98 85 1F D4 E4 2C 44 C1 D5 9F 59 84 70 3B 27 D5 B9 F2 1B 8F A0 D9 32 79 FB BF 69 E0 90 64 29 09 C9 EA 27 F8 98 95 95 41 AA 67 57 F5 F6 24 10 4F 6E 1D 3A 95 32 F2 A6 E5 15 15 AE AD 1B 43 B3 D7 83 50 88 A2 FA FA 7B E7", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 00 04 F1 01 01 D8 E6 8D A1 67 AB 5A 85 D8 C3 D5 5E CB 9B 05 17 A1 A5 B4 BB 00 00 00 03 B0 00 A0 DC F4 BD E1 9C 35 46 B4 B6 F0 41 4D 17 4D DE 29 4A AB BB 82 8C 5A 83 4D 73 AA E2 7C 99 B0 B0 53 A9 02 78 00 72 39 B6 45 9F F0 BB CD 7B 4B 9C 6C 50 AC 02 CE 91 36 8D A1 BD 21 AA EA DB C6 53 47 33 7D 89 B6 8F 5C 99 A0 9D 05 BE 02 DD 1F 8C 5B A2 0E 2F 13 FB 2A 27 C4 1D 3F 85 CA D5 CF 66 68 E7 58 51 EC 66 ED BF 98 85 1F D4 E4 2C 44 C1 D5 9F 59 84 70 3B 27 D5 B9 F2 1B 8F A0 D9 32 79 FB BF 69 E0 90 64 29 09 C9 EA 27 F8 98 95 95 41 AA 67 57 F5 F6 24 10 4F 6E 1D 3A 95 32 F2 A6 E5 15 15 AE AD 1B 43 B3 D7 83 50 88 A2 FA FA 7B E7 0E 1D"),
    "60-0A 6": ("60-0A 6", "60 0A A0 00 00 00 25 C3 01 01 12 F1 79 0C B0 27 3D C7 3C 6E 70 78 4B C2 4C 12 E8 DB 71 F6 00 00 00 03 F8 00 B9 31 82 AB E3 43 DF BF 38 8C 71 C4 D6 74 7D CD EC 60 36 7F E6 3C FA A9 42 D7 D3 23 E6 88 D0 83 28 36 54 8B F0 ED FF 1E DE EB 88 2C 75 09 9F F8 1A 93 FA 52 5C 32 42 5B 36 02 3E A0 2A 88 99 B9 BF 7D 79 34 E8 6F 99 78 91 82 30 06 CE AA 93 09 1A 73 C1 FD E1 8A BD 4F 87 A2 23 08 64 0C 06 4C 8C 02 76 85 F1 B2 DB 7B 74 1B 67 AB 0D E0 5E 87 04 81 C5 F9 72 50 8C 17 F5 7E 4F 83 3D 63 22 0F 6E A2 CF BB 87 87 28 AA 58 87 DE 40 7D 10 C6 B8 F5 8D 46 77 9E CE C1 E2 15 54 87 D5 2C 78 A5 C0 38 97 F2 BB 58 0E 0A 2B BD E8 EA 2E 1C 18 F6 AA F3 EB 3D 04 C3 47 7D EA B8 8F 15 0C 88 10 FD 1E F8 EB 05 96 86 63 36 FE 2C 1F BC 6B EC 22 B4 FE 5D 88 56 47 72 6D B5 97 09 A5 05 F7 5C 49 E0 D8 D7 1B F5 1E 41 81 21 2B E2 14 2A B2 A1 E8 C0 D3 B7 13 6C D7 B7 70 8E 4D", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 00 25 C3 01 01 12 F1 79 0C B0 27 3D C7 3C 6E 70 78 4B C2 4C 12 E8 DB 71 F6 00 00 00 03 F8 00 B9 31 82 AB E3 43 DF BF 38 8C 71 C4 D6 74 7D CD EC 60 36 7F E6 3C FA A9 42 D7 D3 23 E6 88 D0 83 28 36 54 8B F0 ED FF 1E DE EB 88 2C 75 09 9F F8 1A 93 FA 52 5C 32 42 5B 36 02 3E A0 2A 88 99 B9 BF 7D 79 34 E8 6F 99 78 91 82 30 06 CE AA 93 09 1A 73 C1 FD E1 8A BD 4F 87 A2 23 08 64 0C 06 4C 8C 02 76 85 F1 B2 DB 7B 74 1B 67 AB 0D E0 5E 87 04 81 C5 F9 72 50 8C 17 F5 7E 4F 83 3D 63 22 0F 6E A2 CF BB 87 87 28 AA 58 87 DE 40 7D 10 C6 B8 F5 8D 46 77 9E CE C1 E2 15 54 87 D5 2C 78 A5 C0 38 97 F2 BB 58 0E 0A 2B BD E8 EA 2E 1C 18 F6 AA F3 EB 3D 04 C3 47 7D EA B8 8F 15 0C 88 10 FD 1E F8 EB 05 96 86 63 36 FE 2C 1F BC 6B EC 22 B4 FE 5D 88 56 47 72 6D B5 97 09 A5 05 F7 5C 49 E0 D8 D7 1B F5 1E 41 81 21 2B E2 14 2A B2 A1 E8 C0 D3 B7 13 6C D7 B7 70 8E 4D 58 27"),
    "60-0A 7": ("60-0A 7", "60 0A A0 00 00 00 25 C9 01 01 8E 8D FF 44 3D 78 CD 91 DE 88 82 1D 70 C9 8F 06 38 E5 1E 49 00 00 00 03 B0 00 B3 62 DB 57 33 C1 5B 87 97 B8 EC EE 55 CB 1A 37 1F 76 0E 0B ED D3 71 5B B2 70 42 4F D4 EA 26 06 2C 38 C3 F4 AA A3 73 2A 83 D3 6E A8 E9 60 2F 66 83 EE CC 6B AF F6 3D D2 D4 90 14 BD E4 D6 D6 03 CD 74 42 06 B0 5B 4B AD 0C 64 C6 3A B3 97 6B 5C 8C AA F8 53 95 49 F5 92 1C 0B 70 0D 5B 0F 83 C4 E7 E9 46 06 8B AA AB 54 63 54 4D B1 8C 63 80 11 18 F2 18 2E FC C8 A1 E8 5E 53 C2 A7 AE 83 9A 5C 6A 3C AB E7 37 62 B7 0D 17 0A B6 4A FC 6C A4 82 94 49 02 61 1F B0 06 1E 09 A6 7A CB 77 E4 93 D9 98 A0 CC F9 3D 81 A4 F6 C0 DC 6B 7D F2 2E 62 DB", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 00 25 C9 01 01 8E 8D FF 44 3D 78 CD 91 DE 88 82 1D 70 C9 8F 06 38 E5 1E 49 00 00 00 03 B0 00 B3 62 DB 57 33 C1 5B 87 97 B8 EC EE 55 CB 1A 37 1F 76 0E 0B ED D3 71 5B B2 70 42 4F D4 EA 26 06 2C 38 C3 F4 AA A3 73 2A 83 D3 6E A8 E9 60 2F 66 83 EE CC 6B AF F6 3D D2 D4 90 14 BD E4 D6 D6 03 CD 74 42 06 B0 5B 4B AD 0C 64 C6 3A B3 97 6B 5C 8C AA F8 53 95 49 F5 92 1C 0B 70 0D 5B 0F 83 C4 E7 E9 46 06 8B AA AB 54 63 54 4D B1 8C 63 80 11 18 F2 18 2E FC C8 A1 E8 5E 53 C2 A7 AE 83 9A 5C 6A 3C AB E7 37 62 B7 0D 17 0A B6 4A FC 6C A4 82 94 49 02 61 1F B0 06 1E 09 A6 7A CB 77 E4 93 D9 98 A0 CC F9 3D 81 A4 F6 C0 DC 6B 7D F2 2E 62 DB 64 61"),
    "60-0A 8": ("60-0A 8", "60 0A A0 00 00 00 25 CA 01 01 6B DA 32 B1 AA 17 14 44 C7 E8 F8 80 75 A7 4F BF E8 45 76 5F 00 00 00 03 F8 00 C2 3E CB D7 11 9F 47 9C 2E E5 46 C1 23 A5 85 D6 97 A7 D1 0B 55 C2 D2 8B EF 0D 29 9C 01 DC 65 42 0A 03 FE 52 27 EC DE CB 80 25 FB C8 6E EB C1 93 52 98 C1 75 3A B8 49 93 67 49 71 95 91 75 8C 31 5F A1 50 40 07 89 BB 14 FA DD 6E AE 2A D6 17 DA 38 16 31 99 D1 BA D5 D3 F8 F6 A7 A2 0A EF 42 0A DF E2 40 4D 30 B2 19 35 9C 6A 49 52 56 5C CC A6 F1 1E C5 BE 56 4B 49 B0 EA 5B F5 B3 DC 8C 5C 64 01 20 8D 00 29 C3 95 7A 8C 59 22 CB DE 39 D3 A5 64 C6 DE BB 6B D2 AE F9 1F C2 7B B3 D3 89 2B EB 96 46 DC E2 E1 EF 85 81 EF FA 71 21 58 AA EC 54 1C 0B BB 4B 3E 27 9D 7D A5 4E 45 A0 AC C3 57 0E 71 2C 9F 7C DF 98 5C FA FD 38 2A E1 3A 3B 21 4A 9E 8E 1E 71 AB 1E A7 07 89 51 12 AB C3 A9 7D 0F CB 0A E2 EE 5C 85 49 2B 6C FD 54 88 5C DD 63 37 E8 95 CC 70 FB 32 55 E3", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 00 25 CA 01 01 6B DA 32 B1 AA 17 14 44 C7 E8 F8 80 75 A7 4F BF E8 45 76 5F 00 00 00 03 F8 00 C2 3E CB D7 11 9F 47 9C 2E E5 46 C1 23 A5 85 D6 97 A7 D1 0B 55 C2 D2 8B EF 0D 29 9C 01 DC 65 42 0A 03 FE 52 27 EC DE CB 80 25 FB C8 6E EB C1 93 52 98 C1 75 3A B8 49 93 67 49 71 95 91 75 8C 31 5F A1 50 40 07 89 BB 14 FA DD 6E AE 2A D6 17 DA 38 16 31 99 D1 BA D5 D3 F8 F6 A7 A2 0A EF 42 0A DF E2 40 4D 30 B2 19 35 9C 6A 49 52 56 5C CC A6 F1 1E C5 BE 56 4B 49 B0 EA 5B F5 B3 DC 8C 5C 64 01 20 8D 00 29 C3 95 7A 8C 59 22 CB DE 39 D3 A5 64 C6 DE BB 6B D2 AE F9 1F C2 7B B3 D3 89 2B EB 96 46 DC E2 E1 EF 85 81 EF FA 71 21 58 AA EC 54 1C 0B BB 4B 3E 27 9D 7D A5 4E 45 A0 AC C3 57 0E 71 2C 9F 7C DF 98 5C FA FD 38 2A E1 3A 3B 21 4A 9E 8E 1E 71 AB 1E A7 07 89 51 12 AB C3 A9 7D 0F CB 0A E2 EE 5C 85 49 2B 6C FD 54 88 5C DD 63 37 E8 95 CC 70 FB 32 55 E3 D6 36"),
    "60-0A 9": ("60-0A 9", "60 0A A0 00 00 01 52 5C 01 01 60 15 40 98 CB BA 35 0F 5F 48 6C A3 10 83 D1 FC 47 4E 31 F8 00 00 00 03 B0 00 83 3F 27 5F CF 5C A4 CB 6F 1B F8 80 E5 4D CF EB 72 1A 31 66 92 CA FE B2 8B 69 8C AE CA FA 2B 2D 2A D8 51 7B 1E FB 59 DD EF C3 9F 9C 3B 33 DD EE 40 E7 A6 3C 03 E9 0A 4D D2 61 BC 0F 28 B4 2E A6 E7 A1 F3 07 17 8E 2D 63 FA 16 49 15 5C 3A 5F 92 6B 4C 7D 7C 25 8B CA 98 EF 90 C7 F4 11 7C 20 5E 8E 32 C4 5D 10 E3 D4 94 05 9D 2F 29 33 89 1B 97 9C E4 A8 31 B3 01 B0 55 0C DA E9 B6 70 64 B3 1D 8B 48 1B 85 A5 B0 46 BE 8F FA 7B DB 58 DC 0D 70 32 52 52 97 F2 6F F6 19 AF 7F 15 BC EC 0C 92 BC DC BC 4F B2 07 D1 15 AA 65 CD 04 C1 CF 98 21 91", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 01 52 5C 01 01 60 15 40 98 CB BA 35 0F 5F 48 6C A3 10 83 D1 FC 47 4E 31 F8 00 00 00 03 B0 00 83 3F 27 5F CF 5C A4 CB 6F 1B F8 80 E5 4D CF EB 72 1A 31 66 92 CA FE B2 8B 69 8C AE CA FA 2B 2D 2A D8 51 7B 1E FB 59 DD EF C3 9F 9C 3B 33 DD EE 40 E7 A6 3C 03 E9 0A 4D D2 61 BC 0F 28 B4 2E A6 E7 A1 F3 07 17 8E 2D 63 FA 16 49 15 5C 3A 5F 92 6B 4C 7D 7C 25 8B CA 98 EF 90 C7 F4 11 7C 20 5E 8E 32 C4 5D 10 E3 D4 94 05 9D 2F 29 33 89 1B 97 9C E4 A8 31 B3 01 B0 55 0C DA E9 B6 70 64 B3 1D 8B 48 1B 85 A5 B0 46 BE 8F FA 7B DB 58 DC 0D 70 32 52 52 97 F2 6F F6 19 AF 7F 15 BC EC 0C 92 BC DC BC 4F B2 07 D1 15 AA 65 CD 04 C1 CF 98 21 91 F6 A4"),
    "60-0A 10": ("60-0A 10", "60 0A A0 00 00 01 52 5D 01 01 B5 1E C5 F7 DE 9B B6 D8 BC E8 FB 5F 69 BA 57 A0 42 21 F3 9B 00 00 00 03 F8 00 AD 93 8E A9 88 8E 51 55 F8 CD 27 27 49 17 2B 3A 8C 50 4C 17 46 0E FA 0B ED 7C BC 5F D3 2C 4A 80 FD 81 03 12 28 1B 5A 35 56 28 00 CD C3 25 35 8A 96 39 C5 01 A5 37 B7 AE 43 DF 26 3E 6D 23 2B 81 1A CD B6 DD E9 79 D5 5D 6C 91 11 73 48 39 93 A4 23 A0 A5 B1 E1 A7 02 37 88 5A 24 1B 8E EB B5 57 1E 2D 32 B4 1F 9C C5 51 4D F8 3F 0D 69 27 0E 10 9A F1 42 2F 98 5A 52 CC E0 4F 3D F2 69 B7 95 15 5A 68 AD 2D 6B 66 0D DC D7 59 F0 A5 DA 7B 64 10 4D 22 C2 77 1E CE 7A 5F FD 40 C7 74 E4 41 37 9D 11 32 FA F0 4C DF 55 B9 50 4C 6D CE 9F 61 77 6D 81 C7 C4 5F 19 B9 EF B3 74 9A C7 D4 86 A5 AD 2E 78 1F A9 D0 82 FB 26 77 66 5B 99 FA 5F 15 53 13 5A 1F D2 A2 A9 FB F6 25 CA 84 A7 D7 36 52 14 31 17 8F 13 10 0A 25 16 F9 A4 3C E0 95 B0 32 B8 86 C7 A6 AB 12 6E 20 3B E7", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 01 52 5D 01 01 B5 1E C5 F7 DE 9B B6 D8 BC E8 FB 5F 69 BA 57 A0 42 21 F3 9B 00 00 00 03 F8 00 AD 93 8E A9 88 8E 51 55 F8 CD 27 27 49 17 2B 3A 8C 50 4C 17 46 0E FA 0B ED 7C BC 5F D3 2C 4A 80 FD 81 03 12 28 1B 5A 35 56 28 00 CD C3 25 35 8A 96 39 C5 01 A5 37 B7 AE 43 DF 26 3E 6D 23 2B 81 1A CD B6 DD E9 79 D5 5D 6C 91 11 73 48 39 93 A4 23 A0 A5 B1 E1 A7 02 37 88 5A 24 1B 8E EB B5 57 1E 2D 32 B4 1F 9C C5 51 4D F8 3F 0D 69 27 0E 10 9A F1 42 2F 98 5A 52 CC E0 4F 3D F2 69 B7 95 15 5A 68 AD 2D 6B 66 0D DC D7 59 F0 A5 DA 7B 64 10 4D 22 C2 77 1E CE 7A 5F FD 40 C7 74 E4 41 37 9D 11 32 FA F0 4C DF 55 B9 50 4C 6D CE 9F 61 77 6D 81 C7 C4 5F 19 B9 EF B3 74 9A C7 D4 86 A5 AD 2E 78 1F A9 D0 82 FB 26 77 66 5B 99 FA 5F 15 53 13 5A 1F D2 A2 A9 FB F6 25 CA 84 A7 D7 36 52 14 31 17 8F 13 10 0A 25 16 F9 A4 3C E0 95 B0 32 B8 86 C7 A6 AB 12 6E 20 3B E7 D8 0F"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "60-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 02 63 00 00",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 00 B9 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 FF EE 01 04 DF 30 01 01",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 00 69 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 00 6E 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 9F 5B 00 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "dfee26": "DF EE 26 01 00",
    "60-10 00 10 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 00 04 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 04",
    "60-12 00 02 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 02",
    "60-12 00 03 FastEMV (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 25 02 00 03",
    "8A 02 5A 33": "8A 02 5A 33",
    "dfee26 (NEO2)": "DF EE 26 02 20 00",
    "dfef4c-4d": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F",
    "61-01_MSG_Insert_swipe card": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 0B 1C 02 00",
    "61-01_MSG_Please wait": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 11 1C 02 00",
    "61-01_MSG_PROCESSING": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 1A 1C 02 00",
    "61-01_MSG_APPROVE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 03 1C 02 00",
    "61-01_MSG_REMOVE CARD": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 27 1C 02 00",
    "61-01_MSG_Welcome": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 ?? 23 1C 02 00",
}
RX_ORDER = ["04 00", "01 00", "60-xx 00 status", "60-xx 63 status", "60-10 00 10", "60-11 00 04", "60-12 00 02", "dfee26", "60-10 00 10 (NEO2)", "60-11 00 04 (NEO2)", "60-12 00 02 (NEO2)", "60-12 00 03 FastEMV (NEO2)", "8A 02 5A 33", "dfee26 (NEO2)", "dfef4c-4d", "61-01_MSG_Insert_swipe card", "61-01_MSG_Please wait", "61-01_MSG_PROCESSING", "61-01_MSG_APPROVE", "61-01_MSG_REMOVE CARD", "61-01_MSG_Welcome"]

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
        ms = _last.get("ms")
        if tmo is not None and ms is not None:
            lim = vb_num(tmo)
            if ms > lim:
                DL.SetWindowText("Red", "[" + key + "] received in %d ms, limit %d ms => too slow" % (int(ms), int(lim)))
                return 0
            DL.SetWindowText("Green", "[" + key + "] received in %d ms (limit %d ms)" % (int(ms), int(lim)))
            return 1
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
#  Converted from CR303.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR303"
beepcheck = EMPTY
ctcmd = EMPTY
i = EMPTY
r1 = EMPTY
readercheck = EMPTY

def CTFastEMVTran():
    global beepcheck, r1, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-10 Contact Start Transaction")
        send(ctcmd, tmo=10000)
        result = wait("60-xx 63 status", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Click OK, insert card (UL test card 12, Amex)", 0)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                result = wait("60-10 00 10", 1, 10000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("60-12 00 03 FastEMV (NEO2)", 1, 10000)
            else:
                r1 = wait("60-10 00 10", 1, 10000)
        if vb_ne(result, 0):
            beepcheck = msgbox("The reader keep beeping?", 4)
            if vb_eq(beepcheck, 7):
                result = 0
            if vb_eq(beepcheck, 6):
                reset()
                log("\r\n")
                log("--- 03-03")
                send("03-03")
                pause(3000)
            msgbox("Remove the card --> Click OK", 0)
            if vb_ne(result, 0):
                beepcheck = msgbox("The reader stop beeping?", 4)
                if vb_eq(beepcheck, 7):
                    result = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR303")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Does reader support FastEMV?", 4)
    if vb_eq(readercheck, 6):
        if vb_ne(result, 0):
            reset()
            log("--- 04-00-----Burst OFF")
            if truthy(vb_or(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1")), vb_eq(readerType, "USAT"))):
                send("04-00-----Burst OFF")
            elif vb_eq(readerType, "NEO2"):
                send("04-00-----Burst OFF (NEO2)")
            else:
                send("04-00-----Burst OFF", tmo=5000)
            result = wait("04 00", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 01-01-----Poll on Demand")
            send("01-01-----Poll on Demand", tmo=5000)
            result = wait("01 00", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 60-16 Set Terminal config_4C")
            send("60-16 Set Terminal config_4C", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 60-03 Set AMEX AID")
            send("60-03 Set AMEX AID", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            i = 1
            _t1_end = vb_num(10)
            _t1_step = vb_num(1)
            while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
                log(cat("--- 60-0A Contact Set CA Public Key ", "-- ", i))
                send(cat("60-0A ", i), tmo=5000)
                result = wait("60-xx 00 status", 1, 5000)
                i = vb_num(i) + _t1_step
        if vb_eq(readerType, "NEO2"):
            if vb_ne(result, 0):
                reset()
                log("\r\n")
                log("--- First response control = Send First Response 0x63")
                send("First response control = Send First Response 0x63", tmo=5000)
                result = wait("04 00", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 60-06 4C config - NEO3-15693 (FastEMV ON)")
            send("60-06 4C config - NEO3-15693 (FastEMV ON)", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
            ctcmd = "02-40 (enable 3 interface ON)"
            log("\r\n")
            log("--- 4C config (FastEMV ON) + cmd 60-10 (Normal)")
            if vb_ne(result, 0):
                CTFastEMVTran()
    else:
        log("The reader did not support FastEMV, please skip this case.")
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
