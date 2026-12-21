import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR300.txt, command body, original frame)
SEQ = {
    "01-01-----Poll on Demand": ("01-01-----Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "04-00-----Burst OFF": ("04-00-----Burst OFF", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "04-00-----Burst OFF (NEO2)": ("04-00-----Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "60-03 Contact Set Application Data (VISA)": ("60-03 Contact Set Application Data (VISA)", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 F3 97"),
    "60-0A Contact Set CA Public Key": ("60-0A Contact Set CA Public Key", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 8C E0"),
    "60-06 4C config - DFED46 = 0F (FastEMV ON)": ("60-06 4C config - DFED46 = 0F (FastEMV ON)", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 0F", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 0F 00 00"),
    "60-06 4C config - DFED46 = 0E (FastEMV OFF)": ("60-06 4C config - DFED46 = 0E (FastEMV OFF)", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 0E", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 0E 00 00"),
    "1. 60-10 Normal": ("1. 60-10 Normal", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", "56 69 56 4F 74 65 63 68 32 00 60 10 00 23 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 8F F0"),
    "2. 60-10 FastEMV ON": ("2. 60-10 FastEMV ON", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF ED 46 01 0F", "56 69 56 4F 74 65 63 68 32 00 60 10 00 28 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF ED 46 01 0F 00 00"),
    "3. 60-10 FastEMV OFF": ("3. 60-10 FastEMV OFF", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF ED 46 01 0E", "56 69 56 4F 74 65 63 68 32 00 60 10 00 28 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40 DF ED 46 01 0E 00 00"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "60-12": ("60-12", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 1C F3"),
    "60-16 Set Terminal config_4C": ("60-16 Set Terminal config_4C", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
    "05-01 Cancel transaction": ("05-01 Cancel transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "1. 02-40 Normal": ("1. 02-40 Normal", "02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60", "56 69 56 4F 74 65 63 68 32 00 02 40 00 16 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60 BE 59"),
    "2. 02-40 FastEMV ON": ("2. 02-40 FastEMV ON", "02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60 DF ED 46 01 0F", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1B 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60 DF ED 46 01 0F 00 00"),
    "2. 02-40 FastEMV OFF": ("2. 02-40 FastEMV OFF", "02 40 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60 DF ED 46 01 0E", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1B 3C 9F 02 06 00 00 00 00 10 00 DF EF 37 01 04 DF EF 3C 03 01 00 60 DF ED 46 01 0E 00 00"),
    "60-06 4C config - DFED46 = 01": ("60-06 4C config - DFED46 = 01", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 01", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 01 00 00"),
    "60-06 4C config - DFED46 = 07": ("60-06 4C config - DFED46 = 07", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 07", "56 69 56 4F 74 65 63 68 32 00 60 06 00 CD 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C DF ED 46 01 07 00 00"),
    "First response control = Send First Response 0x63": ("First response control = Send First Response 0x63", "04 00 DF ED 59 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF ED 59 01 00 00 00"),
    "03-03": ("03-03", "03 03 00", "56 69 56 4F 74 65 63 68 32 00 03 03 00 01 00 1D 8D"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "60-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 00 B9 00 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07 FF EE 01 04 DF 30 01 01",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 00 69 00 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 00 6E 00 DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 9F 5B 00 FF EE 01 04 DF 30 01 01 DF EE 26 01 00",
    "dfee26": "DF EE 26 01 00",
    "60-10 00 10 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 10",
    "60-11 00 04 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 04",
    "60-12 00 02 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 02",
    "60-12 00 03 FastEMV (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? 20 ** ** ** ** ** ** DF EE 25 02 00 03",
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
#  Converted from CR300.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR300"
behaviorcheck = EMPTY
ctcmd = EMPTY
r1 = EMPTY
r2 = EMPTY
r3 = EMPTY
r4 = EMPTY
readercheck = EMPTY

def CTNormalTran():
    global behaviorcheck, r1, r2, r3, result
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log(cat("--- 60-10 Contact Start Transaction *** ", readerType))
        send(ctcmd, tmo=10000)
        result = wait("60-xx 63 status", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Click OK, insert card (EMV Test Card, T=0)", 0)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r1 = wait("60-10 00 10", 1, 10000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r1 = wait("60-10 00 10 (NEO2)", 1, 10000)
            else:
                r1 = wait("60-10 00 10", 1, 10000)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r2 = wait("dfee26", 1, 2000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r2 = wait("dfee26 (NEO2)", 1, 2000)
            else:
                r2 = wait("dfee26", 1, 2000)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r3 = wait("dfef4c-4d", 1, 2000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r3 = 1
            else:
                r3 = wait("dfef4c-4d", 1, 2000)
            if truthy(vb_or(vb_or(vb_eq(r1, 0), vb_eq(r2, 0)), vb_eq(r3, 0))):
                result = 0
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-11 Contact Authenticate Transaction")
        send("60-11", tmo=10000)
        result = wait("60-xx 63 status", 1, 10000)
        if vb_ne(result, 0):
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                result = wait("60-11 00 04", 1, 10000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                result = wait("60-11 00 04 (NEO2)", 1, 10000)
            else:
                result = wait("60-11 00 04", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-12 Contact Apply Host Response")
        send("60-12", tmo=10000)
        result = wait("60-xx 63 status", 1, 10000)
        if vb_ne(result, 0):
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                result = wait("60-12 00 02", 1, 10000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                result = wait("60-12 00 02 (NEO2)", 1, 10000)
            else:
                result = wait("60-12 00 02", 1, 10000)
    if vb_ne(result, 0):
        behaviorcheck = msgbox("Is reader behavior correct (LCD/ Buzzer)?", 4)
        pause(1000)
        if vb_eq(behaviorcheck, 7):
            result = 0
    else:
        send("05-01 Cancel transaction")
        pause(3000)

def CTFastEMVTran():
    global behaviorcheck, r1, r2, r3, r4, result
    if vb_ne(result, 0):
        msgbox("Please notice LCD/ Buzzer, correct processes should be: (LCD) please wait/ processing/ approved (4 sec) -> (LCD) remove card + (Buzzer) persist to beep -> (User remove the card) -> (LCD) welcome", 0)
        log(cat("\r\n", "\r\n", "Please notice LCD/ Buzzer, correct processes should be: (LCD) please wait/ processing/ approved (4 sec) -> (LCD) remove card + (Buzzer) persist to beep -> (User remove the card) -> (LCD) welcome"))
        reset()
        log("\r\n")
        log("--- 60-10 Contact Start Transaction")
        send(ctcmd, tmo=10000)
        result = wait("60-xx 63 status", 1, 10000)
        if vb_ne(result, 0):
            msgbox("Click OK, insert card (EMV Test Card, T=0)", 0)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r1 = wait("60-10 00 10", 1, 10000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r1 = wait("60-12 00 03 FastEMV (NEO2)", 1, 10000)
            else:
                r1 = wait("60-10 00 10", 1, 10000)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r2 = wait("dfee26", 1, 2000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r2 = wait("dfee26 (NEO2)", 1, 2000)
            else:
                r2 = wait("dfee26", 1, 2000)
            if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
                r3 = wait("dfef4c-4d", 1, 2000)
            elif truthy(vb_or(vb_eq(readerType, "NEO2"), vb_eq(readerType, "USAT"))):
                r3 = 1
            else:
                r3 = wait("dfef4c-4d", 1, 2000)
            r4 = wait("8A 02 5A 33", 1, 2000)
            if truthy(vb_or(vb_or(vb_or(vb_eq(r1, 0), vb_eq(r2, 0)), vb_eq(r3, 0)), vb_eq(r4, 0))):
                result = 0
    if vb_ne(result, 0):
        behaviorcheck = msgbox("Is reader behavior correct (LCD/ Buzzer)?", 4)
        pause(1000)
        if vb_eq(behaviorcheck, 7):
            result = 0
    else:
        send("05-01 Cancel transaction")
        pause(3000)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR300")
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
            log("--- 60-03 Contact Set Application Data (VISA)")
            send("60-03 Contact Set Application Data (VISA)", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 60-0A Contact Set CA Public Key")
            send("60-0A Contact Set CA Public Key", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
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
            log("--- 60-06 4C config - DFED46 = 0F (FastEMV ON)")
            send("60-06 4C config - DFED46 = 0F (FastEMV ON)", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
            ctcmd = "1. 60-10 Normal"
            log("\r\n")
            log("--- 4C config (FastEMV ON) + cmd 60-10 (Normal) ============================================")
            if vb_ne(result, 0):
                CTFastEMVTran()
            ctcmd = "3. 60-10 FastEMV OFF"
            log("\r\n")
            log("--- 4C config (FastEMV ON) + cmd 60-10 (FastEMV OFF) ============================================")
            if vb_ne(result, 0):
                CTNormalTran()
        if vb_ne(result, 0):
            reset()
            log("\r\n")
            log("--- 60-06 4C config - DFED46 = 0E (FastEMV OFF)")
            send("60-06 4C config - DFED46 = 0E (FastEMV OFF)", tmo=5000)
            result = wait("60-xx 00 status", 1, 5000)
            ctcmd = "1. 60-10 Normal"
            log("\r\n")
            log("--- 4C config (FastEMV OFF) + cmd 60-10 (Normal) ============================================")
            if vb_ne(result, 0):
                CTNormalTran()
            ctcmd = "2. 60-10 FastEMV ON"
            log("\r\n")
            log("--- 4C config (FastEMV OFF) + cmd 60-10 (FastEMV ON) ============================================")
            if vb_ne(result, 0):
                CTFastEMVTran()
    else:
        log("The reader did not support FastEMV, please skip this case.")
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
