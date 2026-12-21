import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in MFC001-2.txt, command body, original frame)
SEQ = {
    "29-00": ("29-00", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "04-09": ("04-09", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "04-00_DFEC53_ON": ("04-00_DFEC53_ON", "04 00 DF EC 53 08 01 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF EC 53 08 01 02 00 00 00 00 00 00 BB E0"),
    "04-00_DFEC53_OFF": ("04-00_DFEC53_OFF", "04 00 DF EC 53 08 00 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF EC 53 08 00 02 00 00 00 00 00 00 68 A7"),
    "04-00_DFEC53_retry=0": ("04-00_DFEC53_retry=0", "04 00 DF EC 53 08 01 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF EC 53 08 01 00 00 00 00 00 00 00 58 80"),
    "04-00_DFEC53_retry=15": ("04-00_DFEC53_retry=15", "04 00 DF EC 53 08 01 0F 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF EC 53 08 01 0F 00 00 00 00 00 00 B1 0A"),
    "03-02": ("03-02", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Auto Poll (01-01)": ("Auto Poll (01-01)", "01 01 00", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 00 F6 24"),
    "Poll on Demand (01-01)": ("Poll on Demand (01-01)", "01 01 01", "56 69 56 4F 74 65 63 68 32 00 01 01 00 01 01 D7 34"),
    "Burst On (04-00)": ("Burst On (04-00)", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "Burst Off (04-00)": ("Burst Off (04-00)", "04 00 FF F7 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 00 B9 2E"),
    "Burst Off (04-00) (NEO2)": ("Burst Off (04-00) (NEO2)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 B9 2E"),
    "02-01_w/o DFEC53": ("02-01_w/o DFEC53", "02 01 0A 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0A 0A 9F 02 06 00 00 00 00 10 00 AB 6C"),
    "02-01_w/ DFEC53 ON": ("02-01_w/ DFEC53 ON", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 21 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00 00 00"),
    "02-01_w/ DFEC53 ON_retry=15": ("02-01_w/ DFEC53 ON_retry=15", "02 01 3C 9F 02 06 00 00 00 00 10 00 DF EC 53 08 01 0F 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 16 3C 9F 02 06 00 00 00 00 10 00 DF EC 53 08 01 0F 00 00 00 00 00 00 7A 2F"),
    "02-01_w/ DFEC53 OFF": ("02-01_w/ DFEC53 OFF", "02 01 0A 9F 02 06 00 00 00 00 10 00 DF EC 53 08 00 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 16 0A 9F 02 06 00 00 00 00 10 00 DF EC 53 08 00 02 00 00 00 00 00 00 B9 29"),
    "02-40_w/o DFEC53": ("02-40_w/o DFEC53", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 93 17"),
    "02-40_w/ DFEC53 ON": ("02-40_w/ DFEC53 ON", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 21 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00 39 A0"),
    "02-40_w/ DFEC53 ON_retry=15": ("02-40_w/ DFEC53 ON_retry=15", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 0F 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 21 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 0F 00 00 00 00 00 00 33 4A"),
    "02-40_w/ DFEC53 OFF": ("02-40_w/ DFEC53 OFF", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 00 02 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 21 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 00 02 00 00 00 00 00 00 EA E7"),
    "02-40_w/o DFEC53_msr+cl": ("02-40_w/o DFEC53_msr+cl", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 03 B7 BE"),
    "02-40_w/ DFEC53 ON_msr+cl": ("02-40_w/ DFEC53 ON_msr+cl", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00 DF EF 37 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 02 00 00 00 00 00 00 DF EF 37 01 03 D4 45"),
    "02-40_w/ DFEC53 ON_retry=15_msr+cl": ("02-40_w/ DFEC53 ON_retry=15_msr+cl", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 0F 00 00 00 00 00 00 DF EF 37 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 01 0F 00 00 00 00 00 00 DF EF 37 01 03 DD 50"),
    "02-40_w/ DFEC53 OFF_msr+cl": ("02-40_w/ DFEC53 OFF_msr+cl", "02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 00 02 00 00 00 00 00 00 DF EF 37 01 03", "56 69 56 4F 74 65 63 68 32 00 02 40 00 26 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 53 08 00 02 00 00 00 00 00 00 DF EF 37 01 03 B7 00"),
    "03-00": ("03-00", "03 00", "56 69 56 4F 74 65 63 68 32 00 03 00 00 00 3B FF"),
    "03-40": ("03-40", "03 40", "56 69 56 4F 74 65 63 68 32 00 03 40 00 00 96 E2"),
    "05-01": ("05-01", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "01-01 OK": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "DFEC53_ON": "DF EC 53 08 01 02 00 00 00 00 00 00",
    "DFEC53_ON_retry = 0": "DF EC 53 08 01 00 00 00 00 00 00 00",
    "DFEC53_ON_retry = 15": "DF EC 53 08 01 0F 00 00 00 00 00 00",
    "DFEC53_OFF": "DF EC 53 08 00 02 00 00 00 00 00 00",
    "MSR_Discover_***0026": "00",
    "MSR_Burst mode on": "01 00 0C 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 31 A6",
    "MSR_0201": "56 69 56 4F 74 65 63 68 32 00 02 00 00 80 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "MSR_0240": "56 69 56 4F 74 65 63 68 32 00 02 00 00 D5 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 34 30 33 54 30 30 30 30 30 31 32 CE 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "MSR_0300": "56 69 56 4F 74 65 63 68 32 00 03 00 00 80 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "MSR_0340": "56 69 56 4F 74 65 63 68 32 00 03 00 00 D5 08 DF EE 25 02 00 11 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 34 30 33 54 30 30 30 30 30 31 32 CE 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "CL_Burst mode on": "03 00 02 01 4F 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 13 EC 25 74 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 01 01 01 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 00 10 10 9F 33 03 00 08 E8 9F 41 04 00 00 01 30 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EE 26 01 11 61 53",
    "CL_0201": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "CL_0240": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "CL_0300": "56 69 56 4F 74 65 63 68 32 00 03 23 01 4F 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 01 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 ?? ?? ?? ?? ?? ?? 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 01 01 01 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EE 26 01 11",
    "CL_0340": "56 69 56 4F 74 65 63 68 32 00 03 23 01 8A 11 FF EE 13 2D 42 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 5E 20 2F 5E 33 30 31 32 31 32 30 30 30 31 32 33 31 30 30 33 39 39 30 33 30 30 30 30 FF EE 14 25 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 E1 7E 4F 07 A0 00 00 00 03 10 10 9F 66 04 80 00 40 00 82 02 20 20 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 ?? ?? ?? ?? ?? ?? 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 ?? ?? ?? ?? 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 07 11 21 9C 01 00 57 13 47 61 73 90 01 01 00 10 D3 01 21 20 00 12 33 99 00 03 1F 5F 24 03 30 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 1E 08 33 54 30 30 30 30 30 31 9F 21 03 ?? ?? ?? 9F 33 03 00 08 E8 9F 41 04 ?? ?? ?? ?? 9F 5D 06 00 00 00 01 00 00 9F 39 01 91 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 08 DF 30 01 00 DF 5B 01 08 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 33 30 31 32 31 32 30 30 30 31 32 33 33 39 39 30 30 30 33 31 3F DF EE 26 01 11",
}
RX_ORDER = ["04-00 OK", "01-01 OK", "DFEC53_ON", "DFEC53_ON_retry = 0", "DFEC53_ON_retry = 15", "DFEC53_OFF", "MSR_Discover_***0026", "MSR_Burst mode on", "MSR_0201", "MSR_0240", "MSR_0300", "MSR_0340", "CL_Burst mode on", "CL_0201", "CL_0240", "CL_0300", "CL_0340"]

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
            out.append("")
        else:
            out.append(" ".join(vb_str(r).upper().split()))
    while out and out[-1] == "":
        out.pop()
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

def send_nowait(name):
    """Start a transaction (02-01/02-40) without waiting for its result.
    Docklight sends and goes on at once (prompts, card tap); a normal NGAT send blocks
    for the whole TID timeout, so the prompts came only after the reader had timed out.
    Send with a 1 s timeout ('Get Response Failed' is expected), then use poll_rx()."""
    key = _find_seq(name)
    tid, body, frame = SEQ[key]
    DL.SetWindowText("Blue", "NOTE: no response yet is expected here (the reader waits for the card)")
    ok = DL.SendIOCommand("IDG", body, 1000, 1)
    _last.update(tid=tid, name=key, rsp=_resp_list(), ok=ok, ms=None)
    return ok

def poll_rx(name, ms):
    """Wait up to ms for a receive sequence that comes without a new command (card tap):
    checks what the last send got, then polls DL.GetResponse()."""
    key = _find_rx(name)
    pat = RX[key]
    data = " ".join([r for r in _last["rsp"] if r])
    t_end = _now_ms() + vb_num(ms)
    while not _match(data, pat) and _now_ms() < t_end:
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        if r and vb_str(r).strip():
            data = (data + " " + " ".join(vb_str(r).upper().split())).strip()
        else:
            time.sleep(0.2)
    if _match(data, pat):
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received in %d s" % int(vb_num(ms) / 1000))
    return 0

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
#  Converted from MFC001-2.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "MFC001-2"
i = EMPTY
output = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: MFC001-2")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if vb_ne(result, 0):
        log("--- 04-00_Fallback to CL disable")
        send("04-00_DFEC53_OFF", tmo=10000)
        result = wait("04-00 OK", 1, 10000)
    if vb_ne(result, 0):
        log(cat("\r\n", "\r\n", "--- Poll on Demand (01-01)"))
        send("Poll on Demand (01-01)", tmo=10000)
        result = wait("01-01 OK", 1, 10000)
    if vb_ne(result, 0):
        reset()
        log(cat("\r\n", "--- Burst Off (04-00)"))
        if truthy(vb_or(vb_eq(readerType, "GR"), vb_eq(readerType, "NEO1"))):
            send("Burst Off (04-00)", tmo=10000)
        if vb_eq(readerType, "NEO2"):
            send("Burst Off (04-00) (NEO2)", tmo=10000)
        result = wait("04-00 OK", 1, 10000)
    i = 1
    _t1_end = vb_num(2)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(i, 1):
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)")
            if vb_ne(result, 0):
                log(cat("\r\n", "\r\n", "--- 02-01_w/ DFEC53 ON"))
                send_nowait("02-01_w/ DFEC53 ON")
                output = msgbox("Did you see msg 'EVM Card Please Tap'", 4)
                if vb_eq(output, 6):
                    log(cat("\r\n", "\r\n", "**LCD MSG PASS**"))
                    msgbox("Click OK --> Tap any CL card", 0)
                    result = poll_rx("CL_0201", 10000)
                    pause(300)
                    if vb_eq(result, 0):
                        log(cat("\r\n", "\r\n", "**Card data FAIL**"))
                else:
                    log(cat("\r\n", "\r\n", "**LCD MSG FAIL**"))
                    result = 0
                    send("05-01")
                    pause(500)
        if vb_eq(i, 2):
            if vb_ne(result, 0):
                msgbox("Click OK --> Swipe Discover PAN=xxxx0026 (MSR card)")
            if vb_ne(result, 0):
                log(cat("\r\n", "\r\n", "--- 02-40_w/ DFEC53 ON"))
                send_nowait("02-40_w/ DFEC53 ON_msr+cl")
                output = msgbox("Did you see msg 'EVM Card Please Tap'", 4)
                if vb_eq(output, 6):
                    log(cat("\r\n", "\r\n", "**LCD MSG PASS**"))
                    msgbox("Click OK --> Tap any CL card", 0)
                    result = poll_rx("CL_0240", 10000)
                    pause(500)
                    if vb_eq(result, 0):
                        log(cat("\r\n", "\r\n", "**Card data FAIL**"))
                else:
                    log(cat("\r\n", "\r\n", "**LCD MSG FAIL**"))
                    result = 0
                    send("05-01")
                    pause(500)
        i = vb_num(i) + _t1_step
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
