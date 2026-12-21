import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SGP017.txt, command body, original frame)
SEQ = {
    "04 0A _Set Defaults and Keep Encryption Key": ("04 0A _Set Defaults and Keep Encryption Key", "04 0A", "56 69 56 4F 74 65 63 68 32 00 04 0A 00 00 D7 69"),
    "set param default (04-09)": ("set param default (04-09)", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "29-00 Get FW version": ("29-00 Get FW version", "29 00", "56 69 56 4F 74 65 63 68 32 00 29 00 00 00 DE A0"),
    "03 02 _Get Configuration": ("03 02 _Get Configuration (7)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "\xa1V Get Device Time 25-06, getRTC(UTC0)": ("\xa1V Get Device Time 25-06, getRTC(UTC0)", "25 06", "56 69 56 4F 74 65 63 68 32 00 25 06 00 00 4C 5D"),
    "04-00 -- Set Date & Time = 99-12-31_23:59": ("04-00 -- Set Date & Time = 99-12-31_23 -59", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 23 59 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 23 59 00 20 E2"),
    "04-00 -- Set Date & Time = 99-12-31_23:00": ("04-00 -- Set Date & Time = 99-12-31_23 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 23 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 23 00 00 07 56"),
    "04-00 -- Set Date & Time = 99-12-31_22:00": ("04-00 -- Set Date & Time = 99-12-31_22 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 22 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 22 00 00 37 61"),
    "04-00 -- Set Date & Time = 99-12-31_21:00": ("04-00 -- Set Date & Time = 99-12-31_21 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 21 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 21 00 00 67 38"),
    "04-00 -- Set Date & Time = 99-12-31_20:00": ("04-00 -- Set Date & Time = 99-12-31_20 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 20 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 20 00 00 57 0F"),
    "04-00 -- Set Date & Time = 99-12-31_19:00": ("04-00 -- Set Date & Time = 99-12-31_19 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 19 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 19 00 00 63 54"),
    "04-00 -- Set Date & Time = 99-12-31_18:00": ("04-00 -- Set Date & Time = 99-12-31_18 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 18 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 18 00 00 53 63"),
    "04-00 -- Set Date & Time = 99-12-31_17:00": ("04-00 -- Set Date & Time = 99-12-31_17 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 17 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 17 00 00 62 4F"),
    "04-00 -- Set Date & Time = 99-12-31_16:00": ("04-00 -- Set Date & Time = 99-12-31_16 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 16 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 16 00 00 52 78"),
    "04-00 -- Set Date & Time = 99-12-31_15:00": ("04-00 -- Set Date & Time = 99-12-31_15 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 15 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 15 00 00 02 21"),
    "04-00 -- Set Date & Time = 99-12-31_14:00": ("04-00 -- Set Date & Time = 99-12-31_14 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 14 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 14 00 00 32 16"),
    "04-00 -- Set Date & Time = 99-12-31_13:00": ("04-00 -- Set Date & Time = 99-12-31_13 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 13 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 13 00 00 A2 93"),
    "04-00 -- Set Date & Time = 99-12-31_12:00": ("04-00 -- Set Date & Time = 99-12-31_12 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 12 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 12 00 00 92 A4"),
    "04-00 -- Set Date & Time = 99-12-31_11:00": ("04-00 -- Set Date & Time = 99-12-31_11 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 11 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 11 00 00 C2 FD"),
    "04-00 -- Set Date & Time = 99-12-31_10:00": ("04-00 -- Set Date & Time = 99-12-31_10 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 10 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 10 00 00 F2 CA"),
    "04-00 -- Set Date & Time = 99-12-31_12:15": ("04-00 -- Set Date & Time = 99-12-31_12 -15", "04 00 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 12 15 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 99 12 31 9F 21 03 12 15 00 14 58"),
    "04-00 -- Set Date & Time = 00-01-01_00:30": ("04-00 -- Set Date & Time = 00-01-01_00 -30", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 00 30 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 00 30 00 D8 0E"),
    "04-00 -- Set Date & Time = 00-01-01_01:00": ("04-00 -- Set Date & Time = 00-01-01_01 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 01 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 01 00 00 7D 3C"),
    "04-00 -- Set Date & Time = 00-01-01_02:00": ("04-00 -- Set Date & Time = 00-01-01_02 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 02 00 00 2D 65"),
    "04-00 -- Set Date & Time = 00-01-01_03:00": ("04-00 -- Set Date & Time = 00-01-01_03 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 03 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 03 00 00 1D 52"),
    "04-00 -- Set Date & Time = 00-01-01_04:00": ("04-00 -- Set Date & Time = 00-01-01_04 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 04 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 04 00 00 8D D7"),
    "04-00 -- Set Date & Time = 00-01-01_05:00": ("04-00 -- Set Date & Time = 00-01-01_05 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 05 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 05 00 00 BD E0"),
    "04-00 -- Set Date & Time = 00-01-01_06:00": ("04-00 -- Set Date & Time = 00-01-01_06 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 06 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 06 00 00 ED B9"),
    "04-00 -- Set Date & Time = 00-01-01_07:00": ("04-00 -- Set Date & Time = 00-01-01_07 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 07 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 07 00 00 DD 8E"),
    "04-00 -- Set Date & Time = 00-01-01_08:00": ("04-00 -- Set Date & Time = 00-01-01_08 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 08 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 08 00 00 EC A2"),
    "04-00 -- Set Date & Time = 00-01-01_09:00": ("04-00 -- Set Date & Time = 00-01-01_09 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 09 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 09 00 00 DC 95"),
    "04-00 -- Set Date & Time = 00-01-01_10:00": ("04-00 -- Set Date & Time = 00-01-01_10 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 10 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 10 00 00 2E 48"),
    "04-00 -- Set Date & Time = 00-01-01_11:00": ("04-00 -- Set Date & Time = 00-01-01_11 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 11 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 11 00 00 1E 7F"),
    "04-00 -- Set Date & Time = 00-01-01_12:00": ("04-00 -- Set Date & Time = 00-01-01_12 -00", "04 00 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 12 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 13 DF EF 43 04 00 00 00 00 9A 03 00 01 01 9F 21 03 12 00 00 4E 26"),
    "04-00 Set Time zone = 00 00 00 00": ("04-00 Set Time zone = 00 00 00 00", "04 00 DF EF 43 04 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 00 00 00 00 82 F7"),
    "04-00 Set Time zone = + 00 00 00": ("04-00 Set Time zone = + 00 00 00", "04 00 DF EF 43 04 2B 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 00 00 00 D3 DE"),
    "04-00 Set Time zone = + 01 00 00": ("04-00 Set Time zone = + 01 00 00", "04 00 DF EF 43 04 2B 01 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 01 00 00 E3 E9"),
    "04-00 Set Time zone = + 02 00 00": ("04-00 Set Time zone = + 02 00 00", "04 00 DF EF 43 04 2B 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 02 00 00 B3 B0"),
    "04-00 Set Time zone = + 03 00 00": ("04-00 Set Time zone = + 03 00 00", "04 00 DF EF 43 04 2B 03 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 03 00 00 83 87"),
    "04-00 Set Time zone = + 04 00 00": ("04-00 Set Time zone = + 04 00 00", "04 00 DF EF 43 04 2B 04 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 04 00 00 13 02"),
    "04-00 Set Time zone = + 05 00 00": ("04-00 Set Time zone = + 05 00 00", "04 00 DF EF 43 04 2B 05 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 05 00 00 23 35"),
    "04-00 Set Time zone = + 06 00 00": ("04-00 Set Time zone = + 06 00 00", "04 00 DF EF 43 04 2B 06 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 06 00 00 73 6C"),
    "04-00 Set Time zone = + 07 00 00": ("04-00 Set Time zone = + 07 00 00", "04 00 DF EF 43 04 2B 07 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 07 00 00 43 5B"),
    "04-00 Set Time zone = + 08 00 00": ("04-00 Set Time zone = + 08 00 00", "04 00 DF EF 43 04 2B 08 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 08 00 00 72 77"),
    "04-00 Set Time zone = + 09 00 00": ("04-00 Set Time zone = + 09 00 00", "04 00 DF EF 43 04 2B 09 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 09 00 00 42 40"),
    "04-00 Set Time zone = + 10 00 00": ("04-00 Set Time zone = + 10 00 00", "04 00 DF EF 43 04 2B 0A 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0A 00 00 12 19"),
    "04-00 Set Time zone = + 11 00 00": ("04-00 Set Time zone = + 11 00 00", "04 00 DF EF 43 04 2B 0B 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0B 00 00 22 2E"),
    "04-00 Set Time zone = + 12 00 00": ("04-00 Set Time zone = + 12 00 00", "04 00 DF EF 43 04 2B 0C 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0C 00 00 B2 AB"),
    "04-00 Set Time zone = + 13 00 00": ("04-00 Set Time zone = + 13 00 00", "04 00 DF EF 43 04 2B 0D 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0D 00 00 82 9C"),
    "04-00 Set Time zone = + 14 00 00": ("04-00 Set Time zone = + 14 00 00", "04 00 DF EF 43 04 2B 0E 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0E 00 00 D2 C5"),
    "04-00 Set Time zone = + 12 45 00": ("04-00 Set Time zone = + 12 45 00", "04 00 DF EF 43 04 2B 0C 2D 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0C 2D 00 08 DB"),
    "04-00 Set Time zone = - 00 00 00": ("04-00 Set Time zone = - 00 00 00", "04 00 DF EF 43 04 2D 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 00 00 00 4A F9"),
    "04-00 Set Time zone = - 01 00 00": ("04-00 Set Time zone = - 01 00 00", "04 00 DF EF 43 04 2D 01 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 01 00 00 7A CE"),
    "04-00 Set Time zone = - 02 00 00": ("04-00 Set Time zone = - 02 00 00", "04 00 DF EF 43 04 2D 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 02 00 00 2A 97"),
    "04-00 Set Time zone = - 03 00 00": ("04-00 Set Time zone = - 03 00 00", "04 00 DF EF 43 04 2D 03 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 03 00 00 1A A0"),
    "04-00 Set Time zone = - 04 00 00": ("04-00 Set Time zone = - 04 00 00", "04 00 DF EF 43 04 2D 04 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 04 00 00 8A 25"),
    "04-00 Set Time zone = - 05 00 00": ("04-00 Set Time zone = - 05 00 00", "04 00 DF EF 43 04 2D 05 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 05 00 00 BA 12"),
    "04-00 Set Time zone = - 06 00 00": ("04-00 Set Time zone = - 06 00 00", "04 00 DF EF 43 04 2D 06 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 06 00 00 EA 4B"),
    "04-00 Set Time zone = - 07 00 00": ("04-00 Set Time zone = - 07 00 00", "04 00 DF EF 43 04 2D 07 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 07 00 00 DA 7C"),
    "04-00 Set Time zone = - 08 00 00": ("04-00 Set Time zone = - 08 00 00", "04 00 DF EF 43 04 2D 08 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 08 00 00 EB 50"),
    "04-00 Set Time zone = - 09 00 00": ("04-00 Set Time zone = - 09 00 00", "04 00 DF EF 43 04 2D 09 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 09 00 00 DB 67"),
    "04-00 Set Time zone = - 10 00 00": ("04-00 Set Time zone = - 10 00 00", "04 00 DF EF 43 04 2D 0A 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0A 00 00 8B 3E"),
    "04-00 Set Time zone = - 11 00 00": ("04-00 Set Time zone = - 11 00 00", "04 00 DF EF 43 04 2D 0B 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0B 00 00 BB 09"),
    "04-00 Set Time zone = - 12 00 00": ("04-00 Set Time zone = - 12 00 00", "04 00 DF EF 43 04 2D 0C 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0C 00 00 2B 8C"),
    "04-00 Set Time zone = + 00 00 01": ("04-00 Set Time zone = + 00 00 01", "04 00 DF EF 43 04 2B 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 00 00 01 F2 CE"),
    "04-00 Set Time zone = + 01 00 01": ("04-00 Set Time zone = + 01 00 01", "04 00 DF EF 43 04 2B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 01 00 01 C2 F9"),
    "04-00 Set Time zone = + 02 00 01": ("04-00 Set Time zone = + 02 00 01", "04 00 DF EF 43 04 2B 02 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 02 00 01 92 A0"),
    "04-00 Set Time zone = + 03 00 01": ("04-00 Set Time zone = + 03 00 01", "04 00 DF EF 43 04 2B 03 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 03 00 01 A2 09"),
    "04-00 Set Time zone = + 04 00 01": ("04-00 Set Time zone = + 04 00 01", "04 00 DF EF 43 04 2B 04 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 04 00 01 32 12"),
    "04-00 Set Time zone = + 05 00 01": ("04-00 Set Time zone = + 05 00 01", "04 00 DF EF 43 04 2B 05 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 05 00 01 02 25"),
    "04-00 Set Time zone = + 06 00 01": ("04-00 Set Time zone = + 06 00 01", "04 00 DF EF 43 04 2B 06 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 06 00 01 52 7C"),
    "04-00 Set Time zone = + 07 00 01": ("04-00 Set Time zone = + 07 00 01", "04 00 DF EF 43 04 2B 07 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 07 00 01 62 4B"),
    "04-00 Set Time zone = + 08 00 01": ("04-00 Set Time zone = + 08 00 01", "04 00 DF EF 43 04 2B 08 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 08 00 01 53 67"),
    "04-00 Set Time zone = + 09 00 01": ("04-00 Set Time zone = + 09 00 01", "04 00 DF EF 43 04 2B 09 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 09 00 01 63 50"),
    "04-00 Set Time zone = + 10 00 01": ("04-00 Set Time zone = + 10 00 01", "04 00 DF EF 43 04 2B 0A 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0A 00 01 33 09"),
    "04-00 Set Time zone = + 11 00 01": ("04-00 Set Time zone = + 11 00 01", "04 00 DF EF 43 04 2B 0B 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2B 0B 00 01 03 3E"),
    "04-00 Set Time zone = + 12 00 01": ("04-00 Set Time zone = + 12 00 01", "04 00 DF EF 43 04 2D 0C 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0C 00 01 0A 9C"),
    "04-00 Set Time zone = + 12 45 01": ("04-00 Set Time zone = + 12 45 01", "04 00 DF EF 43 04 2D 0C 2D 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0C 2D 01 B0 EC"),
    "04-00 Set Time zone = + 13 00 01": ("04-00 Set Time zone = + 13 00 01", "04 00 DF EF 43 04 2D 0D 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0D 00 01 3A AB"),
    "04-00 Set Time zone = + 14 00 01": ("04-00 Set Time zone = + 14 00 01", "04 00 DF EF 43 04 2D 0E 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0E 00 01 6A F2"),
    "04-00 Set Time zone = - 00 00 01": ("04-00 Set Time zone = - 00 00 01", "04 00 DF EF 43 04 2D 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 00 00 01 6B E9"),
    "04-00 Set Time zone = - 01 00 01": ("04-00 Set Time zone = - 01 00 01", "04 00 DF EF 43 04 2D 01 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 01 00 01 5B DE"),
    "04-00 Set Time zone = - 02 00 01": ("04-00 Set Time zone = - 02 00 01", "04 00 DF EF 43 04 2D 02 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 02 00 01 0B 87"),
    "04-00 Set Time zone = - 03 00 01": ("04-00 Set Time zone = - 03 00 01", "04 00 DF EF 43 04 2D 03 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 03 00 01 3B B0"),
    "04-00 Set Time zone = - 04 00 01": ("04-00 Set Time zone = - 04 00 01", "04 00 DF EF 43 04 2D 04 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 04 00 01 AB 35"),
    "04-00 Set Time zone = - 05 00 01": ("04-00 Set Time zone = - 05 00 01", "04 00 DF EF 43 04 2D 05 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 05 00 01 9B 02"),
    "04-00 Set Time zone = - 06 00 01": ("04-00 Set Time zone = - 06 00 01", "04 00 DF EF 43 04 2D 06 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 06 00 01 CB 5B"),
    "04-00 Set Time zone = - 07 00 01": ("04-00 Set Time zone = - 07 00 01", "04 00 DF EF 43 04 2D 07 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 07 00 01 FB 6C"),
    "04-00 Set Time zone = - 08 00 01": ("04-00 Set Time zone = - 08 00 01", "04 00 DF EF 43 04 2D 08 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 08 00 01 CA 40"),
    "04-00 Set Time zone = - 09 00 01": ("04-00 Set Time zone = - 09 00 01", "04 00 DF EF 43 04 2D 09 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 09 00 01 FA 77"),
    "04-00 Set Time zone = - 10 00 01": ("04-00 Set Time zone = - 10 00 01", "04 00 DF EF 43 04 2D 0A 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0A 00 01 AA 2E"),
    "04-00 Set Time zone = - 11 00 01": ("04-00 Set Time zone = - 11 00 01", "04 00 DF EF 43 04 2D 0B 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0B 00 01 9A 19"),
    "04-00 Set Time zone = - 12 00 01": ("04-00 Set Time zone = - 12 00 01", "04 00 DF EF 43 04 2D 0C 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 DF EF 43 04 2D 0C 00 01 0A 9C"),
    "05-01 Cancel transaction": ("05-01 Cancel transaction", "05 01", "56 69 56 4F 74 65 63 68 32 00 05 01 00 00 92 EF"),
    "Send 02-40, $99.99, 2017-12-11, 08:30:00 without DFEF37": ("Send 02-40, $99.99, 2017-12-11, 08 -30 -00 without DFEF37", "02 40 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 15 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00 A8 79"),
    "Send 02-40, $99.99, 2017-12-11, 08:30:00 only CL": ("Send 02-40, $99.99, 2017-12-11, 08 -30 -00 only CL", "02 40 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1A 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00 DF EF 37 01 02 A8 79"),
    "Send 02-40, $99.99, 2017-12-11, 08:30:00 only CL and DFEF43 +4 00 00": ("Send 02-40, $99.99, 2017-12-11, 08 -30 -00 only CL and DFEF43 +4 00 00", "02 40 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00 DF EF 37 01 02 DF EF 43 04 2B 04 00 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 22 05 9F 02 06 00 00 00 00 99 99 9A 03 17 12 11 9F 21 03 08 30 00 DF EF 37 01 02 DF EF 43 04 2B 04 00 00 A8 79"),
    "Send 02-40, $99.99 without DFEF37, 9A,9F21": ("Send 02-40, $99.99 without DFEF37, 9A,9F21", "02 40 05 9F 02 06 00 00 00 00 99 99", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0A 05 9F 02 06 00 00 00 00 99 99 A8 79"),
    "Send 02-40, $1.68 ATC, DFEF37 [0 CL 0] only, without 9A, 9F21": ("Send 02-40, $1.68 ATC, DFEF37 [0 CL 0] only, without 9A, 9F21", "02 40 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 02", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0F 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 02 EE 67"),
    "Send 02-40, ATC, DFEF37 [CT 0 0] only, 9C 01 00, without 9A, 9F21": ("Send 02-40, ATC, DFEF37 [CT 0 0] only, 9C 01 00, without 9A, 9F21", "02 40 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 04 9C 01 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 12 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 04 9C 01 00 EE 67"),
    "Send 02-40, ATC, DFEF37 [CT 0 0] only, 9C 01 00, with 9A, 9F21": ("Send 02-40, ATC, DFEF37 [CT 0 0] only, 9C 01 00, with 9A, 9F21", "02 40 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 04 9C 01 00 9A 03 08 12 11 9F 21 03 08 30 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 1D 05 9F 02 06 00 00 00 00 01 68 DF EF 37 01 04 9C 01 00 9A 03 08 12 11 9F 21 03 08 30 00 EE 67"),
    "Send 60-10 without 9A, 9F21": ("Send 60-10 without 9A, 9F21", "60 10 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 60 10 00 1A 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 27 E3"),
    "Send 60-10 with 9A(leap year), 9F21": ("Send 60-10 with 9A(leap year), 9F21", "60 10 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9A 03 20 02 29 9F 21 03 12 12 12", "56 69 56 4F 74 65 63 68 32 00 60 10 00 25 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9A 03 20 02 29 9F 21 03 12 12 12 27 E3"),
    "Send 60-10 with 9A(not leap year), 9F21": ("Send 60-10 with 9A(not leap year), 9F21", "60 10 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9A 03 19 02 29 9F 21 03 12 12 12", "56 69 56 4F 74 65 63 68 32 00 60 10 00 25 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 9A 03 19 02 29 9F 21 03 12 12 12 27 E3"),
    "Send 60-10 without 9A, 9F21 with DFEF43 + 04 00 00 (\xa4\xa3\xa4\xe4\xb4\xa9)": ("Send 60-10 without 9A, 9F21 with DFEF43 + 04 00 00 (\xa4\xa3\xa4\xe4\xb4\xa9)", "60 10 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 DF EF 43 04 2B 04 00 00", "56 69 56 4F 74 65 63 68 32 00 60 10 00 22 01 00 C8 00 C8 9C 01 00 9F 02 06 00 00 00 00 01 00 9F 03 06 00 00 00 00 00 00 DF EF 43 04 2B 04 00 00 27 E3"),
    "Send 60-11, Contact Authenticate Transaction": ("Send 60-11, Contact Authenticate Transaction", "60 11 00 00 78", "56 69 56 4F 74 65 63 68 32 00 60 11 00 03 00 00 78 F3 46"),
    "Send 60-12, Contact Apply Host Response\xa1VComplete Transaction": ("Send 60-12, Contact Apply Host Response\xa1VComplete Transaction", "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", "56 69 56 4F 74 65 63 68 32 00 60 12 00 11 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30 F3 1C"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04-00 OK": "56 69 56 4F 74 65 63 68 32 00 04 00",
    "Date & Time ": "9A 03 ?? ?? ?? ** ** ** ** ** ** ** ** 9F 21 03",
    "Date": "9A 03",
    "Time ": "9F 21 03",
    "--- 1999-12-31": "00",
    "1999-12-31 23:59": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 23 59",
    "1999-12-31 23:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 23 00",
    "1999-12-31 22:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 22 00",
    "1999-12-31 21:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 21 00",
    "1999-12-31 20:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 20 00",
    "1999-12-31 19:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 19 00",
    "1999-12-31 18:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 18 00",
    "1999-12-31 17:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 17 00",
    "1999-12-31 16:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 16 00",
    "1999-12-31 15:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 15 00",
    "1999-12-31 14:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 14 00",
    "1999-12-31 13:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 13 00",
    "1999-12-31 12:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 12 00",
    "1999-12-31 11:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 11 00",
    "1999-12-31 10:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 10 00",
    "1999-12-31 12:15": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 12 15",
    "--- 2000- 01-01": "00",
    "2000-01-01 12:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 12 00",
    "2000-01-01 11:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 11 00",
    "2000-01-01 10:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 10 00",
    "2000-01-01 09:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 09 00",
    "2000-01-01 08:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 08 00",
    "2000-01-01 07:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 07 00",
    "2000-01-01 06:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 06 00",
    "2000-01-01 05:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 05 00",
    "2000-01-01 04:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 04 00",
    "2000-01-01 03:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 03 00",
    "2000-01-01 02:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 02 00",
    "2000-01-01 01:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 01 00",
    "2000-01-01 00:30": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 00 30",
    "1999-12-31 23:00": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 23 00",
    "1999-12-31 23:30": "9A 03 99 12 31 ** ** ** ** ** ** ** ** 9F 21 03 23 30",
    "2000-01-01 00:59": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 00 59",
    "2000-01-01 00:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 00 00",
    "2000-01-01 01:00": "9A 03 00 01 01 ** ** ** ** ** ** ** ** 9F 21 03 01 00",
}
RX_ORDER = ["04-00 OK", "Date & Time ", "Date", "Time ", "--- 1999-12-31", "1999-12-31 23:59", "1999-12-31 23:00", "1999-12-31 22:00", "1999-12-31 21:00", "1999-12-31 20:00", "1999-12-31 19:00", "1999-12-31 18:00", "1999-12-31 17:00", "1999-12-31 16:00", "1999-12-31 15:00", "1999-12-31 14:00", "1999-12-31 13:00", "1999-12-31 12:00", "1999-12-31 11:00", "1999-12-31 10:00", "1999-12-31 12:15", "--- 2000- 01-01", "2000-01-01 12:00", "2000-01-01 11:00", "2000-01-01 10:00", "2000-01-01 09:00", "2000-01-01 08:00", "2000-01-01 07:00", "2000-01-01 06:00", "2000-01-01 05:00", "2000-01-01 04:00", "2000-01-01 03:00", "2000-01-01 02:00", "2000-01-01 01:00", "2000-01-01 00:30", "1999-12-31 23:00", "1999-12-31 23:30", "2000-01-01 00:59", "2000-01-01 00:00", "2000-01-01 01:00"]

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
#  Converted from SGP017.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SGP017"
i = EMPTY
j = EMPTY
k = EMPTY
t = EMPTY

def TimeZonePlus():
    global i, j, result
    i = 1
    _t1_end = vb_num(15)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(i, 1):
            j = "23:59"
        if vb_eq(i, 2):
            j = "23:00"
        if vb_eq(i, 3):
            j = "22:00"
        if vb_eq(i, 4):
            j = "21:00"
        if vb_eq(i, 5):
            j = "20:00"
        if vb_eq(i, 6):
            j = "19:00"
        if vb_eq(i, 7):
            j = "18:00"
        if vb_eq(i, 8):
            j = "17:00"
        if vb_eq(i, 9):
            j = "16:00"
        if vb_eq(i, 10):
            j = "15:00"
        if vb_eq(i, 11):
            j = "14:00"
        if vb_eq(i, 12):
            j = "13:00"
        if vb_eq(i, 13):
            j = "12:00"
        if vb_eq(i, 14):
            j = "11:00"
        if vb_eq(i, 15):
            j = "12:15"
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 04-00 -- Set Date & Time = 99-12-31_", j))
            send(cat("04-00 -- Set Date & Time = 99-12-31_", j), tmo=10000)
            result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            result = wait(cat("1999-12-31 ", j), 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            if vb_eq(i, 15):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + 12 45 00"))
                send("04-00 Set Time zone = + 12 45 00", tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            elif vb_lt(i, 10):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + 0", i, " 00 00"))
                send(cat("04-00 Set Time zone = + 0", i, " 00 00"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            else:
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + ", i, " 00 00"))
                send(cat("04-00 Set Time zone = + ", i, " 00 00"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            if vb_eq(i, 1):
                result = wait("2000-01-01 00:59", 1, 10000)
            else:
                result = wait("2000-01-01 01:00", 1, 10000)
        pause(200)
        log(cat("\r\n", "\r\n", "///////////////////////////////////////////////////////////////////"))
        if vb_eq(result, 0):
            i = 16
        i = vb_num(i) + _t1_step

def TimeZoneMinus():
    global k, result, t
    k = 1
    _t1_end = vb_num(12)
    _t1_step = vb_num(1)
    while (vb_num(k) <= _t1_end) if _t1_step >= 0 else (vb_num(k) >= _t1_end):
        if vb_eq(k, 1):
            t = "00:30"
        if vb_eq(k, 2):
            t = "01:00"
        if vb_eq(k, 3):
            t = "02:00"
        if vb_eq(k, 4):
            t = "03:00"
        if vb_eq(k, 5):
            t = "04:00"
        if vb_eq(k, 6):
            t = "05:00"
        if vb_eq(k, 7):
            t = "06:00"
        if vb_eq(k, 8):
            t = "07:00"
        if vb_eq(k, 9):
            t = "08:00"
        if vb_eq(k, 10):
            t = "09:00"
        if vb_eq(k, 11):
            t = "10:00"
        if vb_eq(k, 12):
            t = "11:00"
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 04-00 -- Set Date & Time = 00-01-01_", t))
            send(cat("04-00 -- Set Date & Time = 00-01-01_", t), tmo=10000)
            result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            result = wait(cat("2000-01-01 ", t), 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            if vb_lt(k, 10):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = - 0", k, " 00 00"))
                send(cat("04-00 Set Time zone = - 0", k, " 00 00"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            else:
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = - ", k, " 00 00"))
                send(cat("04-00 Set Time zone = - ", k, " 00 00"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            if vb_eq(k, 1):
                result = wait("1999-12-31 23:30", 1, 10000)
            else:
                result = wait("1999-12-31 23:00", 1, 10000)
        pause(200)
        log(cat("\r\n", "\r\n", "///////////////////////////////////////////////////////////////////"))
        if vb_eq(result, 0):
            k = 16
        k = vb_num(k) + _t1_step

def TimeZonePlusDST():
    global i, j, result
    i = 0
    _t1_end = vb_num(14)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        if vb_eq(i, 0):
            j = "23:59"
        if vb_eq(i, 1):
            j = "23:00"
        if vb_eq(i, 2):
            j = "22:00"
        if vb_eq(i, 3):
            j = "21:00"
        if vb_eq(i, 4):
            j = "20:00"
        if vb_eq(i, 5):
            j = "19:00"
        if vb_eq(i, 6):
            j = "18:00"
        if vb_eq(i, 7):
            j = "17:00"
        if vb_eq(i, 8):
            j = "16:00"
        if vb_eq(i, 9):
            j = "15:00"
        if vb_eq(i, 10):
            j = "14:00"
        if vb_eq(i, 11):
            j = "13:00"
        if vb_eq(i, 12):
            j = "12:00"
        if vb_eq(i, 13):
            j = "11:00"
        if vb_eq(i, 14):
            j = "12:15"
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 04-00 -- Set Date & Time = 99-12-31_", j))
            send(cat("04-00 -- Set Date & Time = 99-12-31_", j), tmo=10000)
            result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            result = wait(cat("1999-12-31 ", j), 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            if vb_eq(i, 15):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + 12 45 00"))
                send("04-00 Set Time zone = + 12 45 01", tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            elif vb_lt(i, 10):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + 0", i, " 00 01 w/ daylight saving time"))
                send(cat("04-00 Set Time zone = + 0", i, " 00 01"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            else:
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = + ", i, " 00 01 w/ daylight saving time"))
                send(cat("04-00 Set Time zone = + ", i, " 00 01"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            if vb_eq(i, 1):
                result = wait("2000-01-01 00:59", 1, 10000)
            else:
                result = wait("2000-01-01 01:00", 1, 10000)
        pause(200)
        log(cat("\r\n", "\r\n", "///////////////////////////////////////////////////////////////////"))
        if vb_eq(result, 0):
            i = 16
        i = vb_num(i) + _t1_step

def TimeZoneMinusDST():
    global k, result, t
    k = 2
    _t1_end = vb_num(12)
    _t1_step = vb_num(1)
    while (vb_num(k) <= _t1_end) if _t1_step >= 0 else (vb_num(k) >= _t1_end):
        if vb_eq(k, 2):
            t = "00:30"
        if vb_eq(k, 3):
            t = "01:00"
        if vb_eq(k, 4):
            t = "02:00"
        if vb_eq(k, 5):
            t = "03:00"
        if vb_eq(k, 6):
            t = "04:00"
        if vb_eq(k, 7):
            t = "05:00"
        if vb_eq(k, 8):
            t = "06:00"
        if vb_eq(k, 9):
            t = "07:00"
        if vb_eq(k, 10):
            t = "08:00"
        if vb_eq(k, 11):
            t = "09:00"
        if vb_eq(k, 12):
            t = "10:00"
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 04-00 -- Set Date & Time = 00-01-01_", t))
            send(cat("04-00 -- Set Date & Time = 00-01-01_", t), tmo=10000)
            result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            result = wait(cat("2000-01-01 ", t), 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            if vb_lt(k, 10):
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = - 0", k, " 00 01 w/ daylight saving time"))
                send(cat("04-00 Set Time zone = - 0", k, " 00 01"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
            else:
                log(cat("\r\n", "\r\n", "--- 04-00 Set Time zone = - ", k, " 00 01 w/ daylight saving time"))
                send(cat("04-00 Set Time zone = - ", k, " 00 01"), tmo=10000)
                result = wait("04-00 OK", 1, 10000)
        pause(200)
        if vb_ne(result, 0):
            log(cat("\r\n", "\r\n", "--- 03 02 _Get Configuration"))
            send("03 02 _Get Configuration", tmo=10000)
            if vb_eq(k, 1):
                result = wait("1999-12-31 23:30", 1, 10000)
            else:
                result = wait("1999-12-31 23:00", 1, 10000)
        pause(200)
        log(cat("\r\n", "\r\n", "///////////////////////////////////////////////////////////////////"))
        if vb_eq(result, 0):
            k = 16
        k = vb_num(k) + _t1_step

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP017")
try:
    TimeZonePlus()
    TimeZoneMinus()
    TimeZonePlusDST()
    TimeZoneMinusDST()
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
