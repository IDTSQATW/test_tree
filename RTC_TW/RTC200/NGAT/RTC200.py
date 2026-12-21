import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in RTC200.txt, command body, original frame)
SEQ = {
    "Burst OFF": ("Burst OFF", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst OFF (NEO2)": ("Burst OFF (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "Poll on Demand": ("Poll on Demand", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "04-03 set group 1 (9A/ 9F21 = FF)": ("04-03 set group 1 (9A/ 9F21 = FF)", "04 03 FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9A 03 FF FF FF 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 21 03 FF FF FF 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 EA FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9A 03 FF FF FF 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 21 03 FF FF FF 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 00 00"),
    "04-03 set group 1 (9A/ 9F21 = RTC)": ("04-03 set group 1 (9A/ 9F21 = RTC)", "04 03 FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9A 03 22 01 01 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 21 03 08 00 01 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 EA FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9A 03 22 01 01 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 21 03 08 00 01 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 00 00"),
    "04-03 set group 1 (w/o 9A/ 9F21)": ("04-03 set group 1 (w/o 9A/ 9F21)", "04 03 FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 03 00 DF FF E4 01 01 5F 2A 02 08 40 5F 36 01 02 9C 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 1A 02 08 40 DF 81 23 06 00 00 00 00 60 00 9F 1C 08 00 00 00 00 00 00 00 00 9F 1E 08 32 33 34 35 36 37 38 39 9F 33 03 00 08 E8 9F 35 01 22 9F 39 01 91 9F 40 05 60 00 00 10 01 9F 53 01 00 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9F 7E 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1E 01 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 03 00 00 DF 81 2C 01 00 FF F1 06 00 00 00 01 00 00 FF F5 06 00 00 00 00 80 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 00 00"),
    "04-03 set group 80 (9A/ 9F21 = FF) (NEO2)": ("04-03 set group 80 (9A/ 9F21 = FF) (NEO2)", "04 03 DF EE 2D 01 80 9A 03 FF FF FF 9F 21 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21", "56 69 56 4F 74 65 63 68 32 00 04 03 01 4C DF EE 2D 01 80 9A 03 FF FF FF 9F 21 03 FF FF FF 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21 00 00"),
    "04-03 set group 80 (9A/ 9F21 = RTC) (NEO2)": ("04-03 set group 80 (9A/ 9F21 = RTC) (NEO2)", "04 03 DF EE 2D 01 80 9A 03 22 01 01 9F 21 03 08 00 01 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21", "56 69 56 4F 74 65 63 68 32 00 04 03 01 4C DF EE 2D 01 80 9A 03 22 01 01 9F 21 03 08 00 01 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21 00 00"),
    "04-03 set group 80 (w/o 9A/ 9F21) (NEO2)": ("04-03 set group 80 (w/o 9A/ 9F21) (NEO2)", "04 03 DF EE 2D 01 80 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21", "56 69 56 4F 74 65 63 68 32 00 04 03 01 41 DF EE 2D 01 80 9C 01 00 5F 2A 02 08 40 5F 36 01 02 5F 57 00 9F 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 08 FF 80 00 00 00 00 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 35 01 25 9F 40 05 00 00 00 00 00 9F 4E 00 9F 53 01 01 9F 6D 02 00 01 9F 7E 00 DF EE 28 03 00 08 E8 DF EE 29 03 00 68 E8 DF EE 60 00 DF EE 62 00 DF EE 63 00 DF EE 34 06 00 00 00 01 00 00 DF EE 6B 08 30 30 30 30 30 30 30 30 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 26 06 00 00 00 05 00 00 DF EE 37 01 03 DF EE 38 01 00 DF 81 22 05 F4 50 84 80 0C DF 81 20 05 F4 50 84 80 0C DF 81 21 05 00 00 00 00 00 DF 81 17 01 00 DF 81 18 01 00 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1B 01 80 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 23 06 00 00 00 00 00 00 DF 81 24 06 00 00 00 05 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 2C 01 00 DF EE 0F 01 01 DF EF 0F 01 01 DF EF 46 02 9F 21 00 00"),
    "02-40 w/o 9A/ 9F21": ("02-40 w/o 9A/ 9F21", "02 40 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9F 1A 02 08 40 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 17 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9F 1A 02 08 40 9C 01 00 00 00"),
    "02-40 w/ 9A/ 9F21": ("02-40 w/ 9A/ 9F21", "02 40 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 22 03 28 9F 21 03 10 10 01 9F 1A 02 08 40 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 22 0A 9F 02 06 00 00 00 00 01 55 5F 2A 02 08 40 9A 03 22 03 28 9F 21 03 10 10 01 9F 1A 02 08 40 9C 01 00 5D E2"),
    "set param default": ("set param default", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Parameter Change Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "9A": "9A 03 22 03 28",
    "9F21": "9F 21 03 10 10 01",
    "9A (FF)": "9A 03 FF FF FF",
    "9F21 (FF)": "9F 21 03 FF FF FF",
    "G1 9A": "9A 03 22 01 01",
    "G1 9F21": "9F 21 03 08 00 01",
}
RX_ORDER = ["04 00", "Poll Response", "Parameter Change Response", "02 23", "9A", "9F21", "9A (FF)", "9F21 (FF)", "G1 9A", "G1 9F21"]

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
#  Converted from RTC200.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "RTC200"
result1 = EMPTY
result2 = EMPTY
result3 = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RTC200")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        reset()
        log(cat("--- Burst mode OFF ", "*** ", readerType))
        if vb_ne(readerType, "NEO2"):
            send("Burst OFF", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("Burst OFF (NEO2)", tmo=2000)
        result = wait("04 00", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Poll on Demand")
        send("Poll on Demand", tmo=2000)
        result = wait("Poll Response", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-03 set group 1 (9A/ 9F21 = FF)")
        if vb_ne(readerType, "NEO2"):
            send("04-03 set group 1 (9A/ 9F21 = FF)", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("04-03 set group 80 (9A/ 9F21 = FF) (NEO2)", tmo=2000)
        result = wait("04 00", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/o 9A/ 9F21")
        send("02-40 w/o 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("9A (FF)", 1, 1000)
        result3 = wait("9F21 (FF)", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 1)), vb_eq(result3, 1))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 1):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 1):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/ 9A/ 9F21")
        send("02-40 w/ 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("9A", 1, 1000)
        result3 = wait("9F21", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 0)), vb_eq(result3, 0))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 0):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 0):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-03 set group 1 (9A/ 9F21 = RTC)")
        if vb_ne(readerType, "NEO2"):
            send("04-03 set group 1 (9A/ 9F21 = RTC)", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("04-03 set group 80 (9A/ 9F21 = RTC) (NEO2)", tmo=2000)
        result = wait("04 00", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/o 9A/ 9F21")
        send("02-40 w/o 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("G1 9A", 1, 1000)
        result3 = wait("G1 9F21", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 1)), vb_eq(result3, 1))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 1):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 1):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/ 9A/ 9F21")
        send("02-40 w/ 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("9A", 1, 1000)
        result3 = wait("9F21", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 0)), vb_eq(result3, 0))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 0):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 0):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- 04-03 set group 1 (w/o 9A/ 9F21)")
        if vb_ne(readerType, "NEO2"):
            send("04-03 set group 1 (w/o 9A/ 9F21)", tmo=2000)
        if vb_eq(readerType, "NEO2"):
            send("04-03 set group 80 (w/o 9A/ 9F21) (NEO2)", tmo=2000)
        result = wait("04 00", 1, 2000)
        pause(500)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/o 9A/ 9F21")
        send("02-40 w/o 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("9A (FF)", 1, 1000)
        result3 = wait("9F21 (FF)", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 1)), vb_eq(result3, 1))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 1):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 1):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    if vb_ne(result, 0):
        msgbox("Tap MasterCard --> Click OK", 0)
        reset()
        log("\r\n")
        log("--- 02-40 w/ 9A/ 9F21")
        send("02-40 w/ 9A/ 9F21", tmo=2000)
        pause(1000)
        result1 = wait("02 23", 1, 2000)
        result2 = wait("9A", 1, 1000)
        result3 = wait("9F21", 1, 1000)
        if truthy(vb_or(vb_or(vb_eq(result1, 0), vb_eq(result2, 0)), vb_eq(result3, 0))):
            result = 0
        if vb_eq(result1, 0):
            log(cat("\r\n", "status code => Incorrect!"))
        if vb_eq(result2, 0):
            log(cat("\r\n", "Tag 9A => Incorrect!"))
        if vb_eq(result3, 0):
            log(cat("\r\n", "Tag 9F21 => Incorrect!"))
        msgbox("Remove card --> Click OK", 0)
    pause(500)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
