import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in CR814.txt, command body, original frame)
SEQ = {
    "Set default config": ("Set default config", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst Off": ("Burst Off", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Off (NEO2)": ("Burst Off (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 60 1E"),
    "60-03 default": ("60-03 default", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 00 00"),
    "60-03 default, priority = FF": ("60-03 default, priority = FF", "60 03 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 FF", "56 69 56 4F 74 65 63 68 32 00 60 03 00 6A 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 FF 00 00"),
    "60-03 default, priority = 01": ("60-03 default, priority = 01", "60 03 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 01", "56 69 56 4F 74 65 63 68 32 00 60 03 00 6A 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 01 00 00"),
    "60-06 default": ("60-06 default", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C 00 00"),
    "60-0A default": ("60-0A default", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 92 A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B 00 00"),
    "60-16 =1C": ("60-16 =1C", "60 16 01", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 01 00 00"),
    "60-06 =1C, DFED48=40": ("60-06 =1C, DFED48=40", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C DF ED 48 01 40", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C7 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C DF ED 48 01 40 00 00"),
    "60-06 = 1C": ("60-06 = 1C", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C2 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C 00 00"),
    "60-02 Remove Application Data": ("60-02 Remove Application Data", "60 02", "56 69 56 4F 74 65 63 68 32 00 60 02 00 00 00 00"),
    "60-03 Load A0000000031010": ("60-03 Load A0000000031010", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 8C 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 40 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 8C 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 40 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 00 00"),
    "60-03 Load A00000038410": ("60-03 Load A00000038410", "60 03 06 00 A0 00 00 03 84 10 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", "56 69 56 4F 74 65 63 68 32 00 60 03 00 64 06 00 A0 00 00 03 84 10 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 0E"),
    "60-03 Load A00000038410, priority = FF": ("60-03 Load A00000038410, priority = FF", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 FF", "56 69 56 4F 74 65 63 68 32 00 60 03 00 69 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 FF 00 00"),
    "60-03 Load A00000038410, priority = 0A": ("60-03 Load A00000038410, priority = 0A", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 0A", "56 69 56 4F 74 65 63 68 32 00 60 03 00 69 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 0A 00 00"),
    "60-03 Load A00000038410, priority = 00": ("60-03 Load A00000038410, priority = 00", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 69 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 00 00 00"),
    "60-03 Load A00000038420": ("60-03 Load A00000038420", "60 03 06 00 A0 00 00 03 84 20 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", "56 69 56 4F 74 65 63 68 32 00 60 03 00 64 06 00 A0 00 00 03 84 20 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 58 25"),
    "60-09 Contact Remove CA Public Key (**ALL**)": ("60-09 Contact Remove CA Public Key (**ALL**)", "60 09", "56 69 56 4F 74 65 63 68 32 00 60 09 00 00 A4 A3"),
    "60-0A A000000384C1": ("60-0A A000000384C1", "60 0A A0 00 00 03 84 C1 01 01 BF 08 21 B4 17 74 2A 41 F1 F1 AD 54 B8 BA 56 4E A3 76 DD 3D 00 00 00 03 90 00 AD 6E 00 E5 88 2C EE F5 78 AF B0 02 98 0F BD 90 10 89 10 0B 92 12 00 D6 44 2C 17 6D 93 DA 5C 93 99 B8 42 7C BE 19 C1 B2 E6 38 F5 FC 78 87 5C 82 BE 7C E5 90 16 0D 0E 8A 04 24 23 74 E5 C4 B5 F3 07 E7 41 2C A8 FB 2E 84 BB 4F 42 1D 6B 4C 2E 08 25 5B 25 77 F5 5E 06 67 67 3B D7 D7 A3 D7 4E 08 3D C1 9B 59 7A 76 53 11 35 A7 C3 B1 DB 93 53 40 45 E1 D5 2D DB 51 70 AC FA A6 88 92 2C 18 76 4C FE 59 E3 D0 57 8C 41 A7 BD 60 52 0C AD C5 8D D9", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 B2 A0 00 00 03 84 C1 01 01 BF 08 21 B4 17 74 2A 41 F1 F1 AD 54 B8 BA 56 4E A3 76 DD 3D 00 00 00 03 90 00 AD 6E 00 E5 88 2C EE F5 78 AF B0 02 98 0F BD 90 10 89 10 0B 92 12 00 D6 44 2C 17 6D 93 DA 5C 93 99 B8 42 7C BE 19 C1 B2 E6 38 F5 FC 78 87 5C 82 BE 7C E5 90 16 0D 0E 8A 04 24 23 74 E5 C4 B5 F3 07 E7 41 2C A8 FB 2E 84 BB 4F 42 1D 6B 4C 2E 08 25 5B 25 77 F5 5E 06 67 67 3B D7 D7 A3 D7 4E 08 3D C1 9B 59 7A 76 53 11 35 A7 C3 B1 DB 93 53 40 45 E1 D5 2D DB 51 70 AC FA A6 88 92 2C 18 76 4C FE 59 E3 D0 57 8C 41 A7 BD 60 52 0C AD C5 8D D9 CF CF"),
    "60-0A A000000384C2": ("60-0A A000000384C2", "60 0A A0 00 00 03 84 C2 01 01 C7 93 39 D4 04 DE EC 1D 85 32 A6 44 10 D3 CB 78 6B A1 61 24 00 00 00 03 B0 00 8B FD 70 FC 05 45 67 18 B7 00 2F 1B 88 90 40 78 00 89 D9 59 69 F3 16 0A 39 99 B4 E0 56 D2 CE FC 00 7D 30 33 B0 28 68 67 0C 9E FE 48 62 40 96 C2 FD 0F A7 FD AF DC BB 4A 63 A4 CD 71 06 A9 7B DD 8C E3 F7 1F 21 68 AF CB 42 30 F2 C3 34 92 46 7A 6C 18 2B 4B FA 76 EE 60 5B 2F EC 4B 45 19 B5 A9 27 67 DF 23 80 5E C8 70 89 80 E1 8C B0 89 C0 65 D0 36 AD 57 D1 96 E8 8A C1 55 21 48 FC 3B 62 B7 71 B6 B1 44 D2 8D F5 AE E7 4F C3 15 21 B6 96 89 09 A4 63 EA 01 84 26 1D D7 51 27 8A 10 B7 C7 46 68 52 0B 25 3B 6A 86 0E 54 06 5D 2B 56 77 A7 53", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 03 84 C2 01 01 C7 93 39 D4 04 DE EC 1D 85 32 A6 44 10 D3 CB 78 6B A1 61 24 00 00 00 03 B0 00 8B FD 70 FC 05 45 67 18 B7 00 2F 1B 88 90 40 78 00 89 D9 59 69 F3 16 0A 39 99 B4 E0 56 D2 CE FC 00 7D 30 33 B0 28 68 67 0C 9E FE 48 62 40 96 C2 FD 0F A7 FD AF DC BB 4A 63 A4 CD 71 06 A9 7B DD 8C E3 F7 1F 21 68 AF CB 42 30 F2 C3 34 92 46 7A 6C 18 2B 4B FA 76 EE 60 5B 2F EC 4B 45 19 B5 A9 27 67 DF 23 80 5E C8 70 89 80 E1 8C B0 89 C0 65 D0 36 AD 57 D1 96 E8 8A C1 55 21 48 FC 3B 62 B7 71 B6 B1 44 D2 8D F5 AE E7 4F C3 15 21 B6 96 89 09 A4 63 EA 01 84 26 1D D7 51 27 8A 10 B7 C7 46 68 52 0B 25 3B 6A 86 0E 54 06 5D 2B 56 77 A7 53 73 32"),
    "60-0A A000000384C3": ("60-0A A000000384C3", "60 0A A0 00 00 03 84 C3 01 01 6D CF 13 57 57 6D 14 2C 1F 21 7C A5 C8 72 7E E8 92 6F 5F D1 00 00 00 03 F8 00 A1 A6 2B 6A 03 93 DE 4E F4 D9 D5 36 84 C1 4E AE D4 A8 81 A2 6E E6 4D BD 45 50 EB 35 81 E0 03 28 1A 41 17 F7 BF 9E 56 48 FD 5E 38 82 BC 4A B4 6B 0A 5F 48 CD F5 C2 D5 6C 7D 14 A4 CD 69 D3 37 80 00 50 C0 99 49 74 23 76 28 EF 8D 75 1E 1F AB BA AD 73 ED 70 F6 04 86 93 0B 55 A5 F3 C4 AE BB 2B B1 AD AA AE 3A 37 4D 02 F1 94 20 BD 52 8A B1 9C 9D 09 FC 41 BB 81 40 C4 04 43 AE 2C 5A 24 59 3C 21 6E 96 04 BE 0D C6 9B BB 1D 1F 98 CA 76 21 2D 5D 1B 59 DB B9 07 39 14 5C 5F 98 C7 DE FE CB E9 1D A4 C5 9F B4 0F 15 9A 26 0A 0B 05 88 61 A2 5D 0B 88 D0 B3 FF D8 7C EE 52 DD 28 C7 B1 FF E5 0A 49 B6 61 16 61 5D C4 56 96 B4 A6 1E 56 3B 3C DD 36 E3 F2 AD CF FB 50 DB C3 E8 28 04 12 76 9D 00 66 29 17 09 68 93 B1 C3 19 E8 13 3A 04 3D DF 05 AE 82 A5 5F AE FE C1 DF", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 03 84 C3 01 01 6D CF 13 57 57 6D 14 2C 1F 21 7C A5 C8 72 7E E8 92 6F 5F D1 00 00 00 03 F8 00 A1 A6 2B 6A 03 93 DE 4E F4 D9 D5 36 84 C1 4E AE D4 A8 81 A2 6E E6 4D BD 45 50 EB 35 81 E0 03 28 1A 41 17 F7 BF 9E 56 48 FD 5E 38 82 BC 4A B4 6B 0A 5F 48 CD F5 C2 D5 6C 7D 14 A4 CD 69 D3 37 80 00 50 C0 99 49 74 23 76 28 EF 8D 75 1E 1F AB BA AD 73 ED 70 F6 04 86 93 0B 55 A5 F3 C4 AE BB 2B B1 AD AA AE 3A 37 4D 02 F1 94 20 BD 52 8A B1 9C 9D 09 FC 41 BB 81 40 C4 04 43 AE 2C 5A 24 59 3C 21 6E 96 04 BE 0D C6 9B BB 1D 1F 98 CA 76 21 2D 5D 1B 59 DB B9 07 39 14 5C 5F 98 C7 DE FE CB E9 1D A4 C5 9F B4 0F 15 9A 26 0A 0B 05 88 61 A2 5D 0B 88 D0 B3 FF D8 7C EE 52 DD 28 C7 B1 FF E5 0A 49 B6 61 16 61 5D C4 56 96 B4 A6 1E 56 3B 3C DD 36 E3 F2 AD CF FB 50 DB C3 E8 28 04 12 76 9D 00 66 29 17 09 68 93 B1 C3 19 E8 13 3A 04 3D DF 05 AE 82 A5 5F AE FE C1 DF 51 2C"),
    "60-0A A00000038402": ("60-0A A00000038402", "60 0A A0 00 00 03 84 02 01 01 2C 6A 8B 3D 04 4A 85 E3 93 1D 2C AF 4B C0 AA F7 93 7F 97 1A 00 00 00 03 B0 00 B6 74 6F FF C2 59 14 F4 E4 88 E3 0F A5 01 DB 96 40 9D BC 8E D2 68 62 B9 FE C8 6F 42 EB 2B 49 8F 05 96 95 C9 A5 9F 53 D9 10 65 54 49 6B E3 BB 0E 89 2A 8E 9F A8 25 33 41 22 C9 32 1E 9A 6F 56 C9 0F A4 28 E2 BC 23 BE 7F 47 B9 72 89 06 28 F8 47 54 CA 96 63 FD 2A 8E 27 1B D5 3B 7B 48 02 54 CE AA 37 C1 28 05 45 79 BF C9 12 B7 62 E0 49 5C 15 62 16 51 8D 27 56 46 8E DE 20 D5 12 99 C9 49 7E E8 33 B3 50 F5 0B 87 33 2C F6 50 03 E9 C7 FB 94 FB A4 36 F5 D9 A5 F4 4B 01 BF FA B0 1B A0 D9 C1 91 43 68 E0 B9 74 58 5C D8 EF D5 5B 0A B2 20 E1", "56 69 56 4F 74 65 63 68 32 00 60 0A 00 D2 A0 00 00 03 84 02 01 01 2C 6A 8B 3D 04 4A 85 E3 93 1D 2C AF 4B C0 AA F7 93 7F 97 1A 00 00 00 03 B0 00 B6 74 6F FF C2 59 14 F4 E4 88 E3 0F A5 01 DB 96 40 9D BC 8E D2 68 62 B9 FE C8 6F 42 EB 2B 49 8F 05 96 95 C9 A5 9F 53 D9 10 65 54 49 6B E3 BB 0E 89 2A 8E 9F A8 25 33 41 22 C9 32 1E 9A 6F 56 C9 0F A4 28 E2 BC 23 BE 7F 47 B9 72 89 06 28 F8 47 54 CA 96 63 FD 2A 8E 27 1B D5 3B 7B 48 02 54 CE AA 37 C1 28 05 45 79 BF C9 12 B7 62 E0 49 5C 15 62 16 51 8D 27 56 46 8E DE 20 D5 12 99 C9 49 7E E8 33 B3 50 F5 0B 87 33 2C F6 50 03 E9 C7 FB 94 FB A4 36 F5 D9 A5 F4 4B 01 BF FA B0 1B A0 D9 C1 91 43 68 E0 B9 74 58 5C D8 EF D5 5B 0A B2 20 E1 83 80"),
    "60-0A A00000038403": ("60-0A A00000038403", "60 0A A0 00 00 03 84 03 01 01 35 A0 5D 60 1A 8F 3B A5 1A 33 0A 13 DB 92 A9 11 BE 5B 58 92 00 00 00 03 F8 00 C7 82 C2 A3 02 A0 3B 97 5F 52 6C 0D 94 43 D6 78 71 A1 EC 98 46 26 C9 AE 53 C3 44 57 33 4D 69 34 95 F1 08 4A 63 6F 2F AB E4 7F 01 65 E7 8C 19 40 ED 5B 66 79 EB E9 E5 19 B2 93 07 06 0E CC DE AC 56 61 A1 2D 1F 13 28 82 C5 A0 9C D7 B7 FA 14 00 42 C0 06 30 CD 23 AC A8 6B A7 BD 1A F1 1B 90 41 84 35 E0 00 90 25 31 DB 33 99 82 01 5D 27 4C C0 60 56 C3 6B 10 CA 44 64 4B 0D B3 C4 CD 22 5B 21 FC 49 CE F4 02 78 34 93 17 38 30 FC 22 DB F3 AD 43 F5 F1 3A 45 B3 4C 19 CB C0 8F AC 3C B5 FA EC 84 FC A5 39 68 E6 76 49 F8 8F 04 F6 75 BC 53 AC 4D 9D 4B A5 5C 76 DA 84 71 32 15 B2 18 8B 72 EA ED 04 42 2B C2 39 4D A9 2E 36 F1 14 4D FD EE F1 AF 6B 57 B6 E6 A4 04 9B 2D AB 3B CF D0 08 51 C2 53 C6 51 1F E1 54 67 5F 73 08 BE 33 63 D7 BB 9F E9 C3 FB B0 97 A9 20 13", "56 69 56 4F 74 65 63 68 32 00 60 0A 01 1A A0 00 00 03 84 03 01 01 35 A0 5D 60 1A 8F 3B A5 1A 33 0A 13 DB 92 A9 11 BE 5B 58 92 00 00 00 03 F8 00 C7 82 C2 A3 02 A0 3B 97 5F 52 6C 0D 94 43 D6 78 71 A1 EC 98 46 26 C9 AE 53 C3 44 57 33 4D 69 34 95 F1 08 4A 63 6F 2F AB E4 7F 01 65 E7 8C 19 40 ED 5B 66 79 EB E9 E5 19 B2 93 07 06 0E CC DE AC 56 61 A1 2D 1F 13 28 82 C5 A0 9C D7 B7 FA 14 00 42 C0 06 30 CD 23 AC A8 6B A7 BD 1A F1 1B 90 41 84 35 E0 00 90 25 31 DB 33 99 82 01 5D 27 4C C0 60 56 C3 6B 10 CA 44 64 4B 0D B3 C4 CD 22 5B 21 FC 49 CE F4 02 78 34 93 17 38 30 FC 22 DB F3 AD 43 F5 F1 3A 45 B3 4C 19 CB C0 8F AC 3C B5 FA EC 84 FC A5 39 68 E6 76 49 F8 8F 04 F6 75 BC 53 AC 4D 9D 4B A5 5C 76 DA 84 71 32 15 B2 18 8B 72 EA ED 04 42 2B C2 39 4D A9 2E 36 F1 14 4D FD EE F1 AF 6B 57 B6 E6 A4 04 9B 2D AB 3B CF D0 08 51 C2 53 C6 51 1F E1 54 67 5F 73 08 BE 33 63 D7 BB 9F E9 C3 FB B0 97 A9 20 13 34 64"),
    "60-10": ("60-10", "60 10 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 60 10 00 1A 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00 00 00"),
    "60-11": ("60-11", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 46 F3"),
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "60-16 Contact Set ICS Identification (04)": ("60-16 Contact Set ICS Identification (04)", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFEE25": "DF EE 25 02 00 10",
    "Tag 84 = A0000000031010": "84 07 A0 00 00 00 03 10 10",
    "Tag 84 = A00000038410": "84 06 A0 00 00 03 84 10",
}
RX_ORDER = ["60 00", "01 00", "04 00", "DFEE25", "Tag 84 = A0000000031010", "Tag 84 = A00000038410"]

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
#  Converted from CR814.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "CR814"

def CTTranEFTPOS():
    global result
    if vb_ne(result, 0):
        msgbox("Click OK --> Insert Card #69 card", 4)
        reset()
        log("\r\n")
        log("--- 60-10")
        send("60-10", tmo=10000)
        result = wait("DFEE25", 1, 10000)
        if vb_ne(result, 0):
            result = wait("Tag 84 = A00000038410", 1, 10000)
        pause(200)
        reset()
        log("\r\n")
        log("--- 60-11")
        send("60-11", tmo=10000)
        result = wait("Tag 84 = A00000038410", 1, 10000)
        pause(200)
        send("05-01")
        pause(2000)
        msgbox("Remove card --> Click OK", 4)

def CTTranVISA():
    global result
    if vb_ne(result, 0):
        msgbox("Click OK --> Insert Card #69 card", 4)
        reset()
        log("\r\n")
        log("--- 60-10")
        send("60-10", tmo=10000)
        result = wait("DFEE25", 1, 10000)
        if vb_ne(result, 0):
            result = wait("Tag 84 = A0000000031010", 1, 10000)
        pause(200)
        reset()
        log("\r\n")
        log("--- 60-11")
        send("60-11", tmo=10000)
        result = wait("Tag 84 = A0000000031010", 1, 10000)
        pause(200)
        send("05-01")
        pause(2000)
        msgbox("Remove card --> Click OK", 4)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR814")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        reset()
        log("--- Set default config")
        send("Set default config", tmo=10000)
        result = wait("04 00", 1, 10000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("01 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Burst Off")
        if vb_ne(readerType, "NEO2"):
            send("Burst Off", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (NEO2)", tmo=2000)
        result = wait("04 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 =1C")
        send("60-16 =1C", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 = 1C")
        send("60-06 = 1C", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-02 Remove Application Data")
        send("60-02 Remove Application Data")
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
        send("60-09 Contact Remove CA Public Key (**ALL**)")
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A A000000384C1")
        send("60-0A A000000384C1", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A A000000384C2")
        send("60-0A A000000384C2", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A A000000384C3")
        send("60-0A A000000384C3", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A A00000038402")
        send("60-0A A00000038402", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A A00000038403")
        send("60-0A A00000038403", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-0A default")
        send("60-0A default", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 default")
        send("60-03 default", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 Load A00000038410, priority = 00")
        send("60-03 Load A00000038410, priority = 00", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
        CTTranEFTPOS()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 default, priority = 01")
        send("60-03 default, priority = 01", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 Load A00000038410, priority = 0A")
        send("60-03 Load A00000038410, priority = 0A", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
        CTTranEFTPOS()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification (04)")
        send("60-16 Contact Set ICS Identification (04)", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-06 default")
        send("60-06 default", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 default, priority = FF")
        send("60-03 default, priority = FF", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
        CTTranVISA()
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 60-03 Load A00000038410, priority = FF")
        send("60-03 Load A00000038410, priority = FF", tmo=2000)
        result = wait("60 00", 1, 2000)
        pause(200)
        CTTranVISA()
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
