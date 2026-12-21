import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ADPT051.txt, command body, original frame)
SEQ = {
    "Pass-Through Mode, Start  Note: CRC LSB/MSB Manual Coding": ("Pass-Through Mode, Start Note - CRC LSB/MSB Manual Coding", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "PT Atenna Control, Enable Note: CRC LSB/MSB Manual Coding": ("PT Atenna Control, Enable Note - CRC LSB/MSB Manual Coding", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "PT Atenna Control, Disable Note: CRC LSB/MSB Manual Coding": ("PT Atenna Control, Disable Note - CRC LSB/MSB Manual Coding", "28 01 00", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 00 84 3E"),
    "Pass-Through Mode, Stop Note: CRC LSB/MSB Manual Coding": ("Pass-Through Mode, Stop Note - CRC LSB/MSB Manual Coding", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "PT Poll for Token Note: CRC LSB/MSB Manual Coding": ("PT Poll for Token Note - CRC LSB/MSB Manual Coding", "2C 02 0A 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0A 00 B1 E4"),
    "NCR Pass Through - Antenna On, Poll Token Off, No Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, No Beep, LED 0 On", "2C 0B 19 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 00 00 01 7E 58"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On (2)", "2C 0B 19 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 00 01 49 68"),
    "NCR Pass Through - Antenna On, Poll Token Off, 2 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 2 Beep, LED 0 On", "2C 0B 19 00 02 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 02 00 01 10 38"),
    "NCR Pass Through - Antenna On, Poll Token Off, 3 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 3 Beep, LED 0 On", "2C 0B 19 00 03 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 03 00 01 27 08"),
    "NCR Pass Through - Antenna On, Poll Token Off, 4 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 4 Beep, LED 0 On", "2C 0B 19 00 04 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 04 00 01 A2 98"),
    "NCR Pass Through - Antenna On, Poll Token Off, 5 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 5 Beep, LED 0 On", "2C 0B 19 00 05 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 05 00 01 95 A8"),
    "NCR Pass Through - Antenna On, Poll Token Off, 6 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 6 Beep, LED 0 On", "2C 0B 19 00 06 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 06 00 01 CC F8"),
    "NCR Pass Through - Antenna On, Poll Token Off, 7 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 7 Beep, LED 0 On", "2C 0B 19 00 07 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 07 00 01 FB C8"),
    "NCR Pass Through - Antenna On, Poll Token Off, 8 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token Off, 8 Beep, LED 0 On", "2C 0B 19 00 08 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 08 00 01 D7 F9"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On", "2C 0B 19 00 01 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 01 01 7A 59"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On", "2C 0B 19 00 01 02 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 02 01 2F 0A"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On", "2C 0B 19 00 01 03 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 03 01 1C 3B"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED Out Of Range": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED Out Of Range", "2C 0B 19 00 01 04 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 04 01 85 AC"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off", "2C 0B 19 00 01 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 00 00 59 49"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off", "2C 0B 19 00 01 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 01 00 6A 78"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off", "2C 0B 19 00 01 02 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 02 00 3F 2B"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off", "2C 0B 19 00 01 03 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 03 00 0C 1A"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Blink": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Blink", "2C 0B 19 00 01 00 02", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 00 02 79 0B"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Blink": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Blink", "2C 0B 19 00 01 01 02", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 01 02 4A 3A"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Blink": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Blink", "2C 0B 19 00 01 02 02", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 02 02 1F 69"),
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Blink": ("NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Blink", "2C 0B 19 00 01 03 02", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 00 01 03 02 2C 58"),
    "NCR Pass Through - Antenna On": ("NCR Pass Through - Antenna On", "2C 0B 01 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 01 00 01 00 01 4F 1F"),
    "NCR Pass Through - Antenna Off": ("NCR Pass Through - Antenna Off", "2C 0B 02 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 02 00 01 00 01 A1 CD"),
    "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On": ("NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On", "2C 0B 1D 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 1D 00 01 00 01 C0 6E"),
    "NCR Pass Through - Antenna On And Off Mutually Eclusive Test": ("NCR Pass Through - Antenna On And Off Mutually Eclusive Test", "2C 0B 03 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 03 00 01 00 01 0B 9C"),
    "NCR Pass Through - Poll For Token, Antenna On": ("NCR Pass Through - Poll For Token, Antenna On", "2C 0B 05 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 05 00 01 00 01 C6 19"),
    "NCR Pass Through - Poll For Token, Antenna Off": ("NCR Pass Through - Poll For Token, Antenna Off", "2C 0B 06 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 06 00 01 00 01 28 CB"),
    "NCR Pass Through - Poll For Token, Antenna Off and On": ("NCR Pass Through - Poll For Token, Antenna Off and On", "2C 0B 07 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 07 00 01 00 01 82 9A"),
    "NCR Pass Through - Use LED Only": ("NCR Pass Through - Use LED Only", "2C 0B 08 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 08 00 01 00 01 E7 63"),
    "NCR Pass Through - Antenna On, Use LED": ("NCR Pass Through - Antenna On, Use LED", "2C 0B 09 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 09 00 01 00 01 4D 32"),
    "NCR Pass Through - Antenna off, Use LED": ("NCR Pass Through - Antenna off, Use LED", "2C 0B 0A 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 0A 00 01 00 01 A3 E0"),
    "NCR Pass Through - Antenna Off and On, Use LED": ("NCR Pass Through - Antenna Off and On, Use LED", "2C 0B 0B 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 0B 00 01 00 01 09 B1"),
    "NCR Pass Through - Poll Token, Use LED": ("NCR Pass Through - Poll Token, Use LED", "2C 0B 0C 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 0C 00 01 00 01 6E 65"),
    "NCR Pass Through - Antenna On, Poll Token, Use LED": ("NCR Pass Through - Antenna On, Poll Token, Use LED", "2C 0B 0D 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 0D 00 01 00 01 C4 34"),
    "NCR Pass Through - Antenna Off, Poll Token, Use LED": ("NCR Pass Through - Antenna Off, Poll Token, Use LED", "2C 0B 0E 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 0E 00 01 00 01 2A E6"),
    "NCR Pass Through - Antenna On And Off, Poll Token, Use LED": ("NCR Pass Through - Antenna On And Off, Poll Token, Use LED", "2C 0F 0F 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0F 00 05 0F 00 01 00 01 8F DA"),
    "NCR Pass Through - LCD Index 1": ("NCR Pass Through - LCD Index 1", "2C 0B 19 01 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 01 01 00 01 3F DC"),
    "NCR Pass Through - LCD Index 2": ("NCR Pass Through - LCD Index 2", "2C 0B 19 02 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 02 01 00 01 A4 00"),
    "NCR Pass Through - LCD Index 3": ("NCR Pass Through - LCD Index 3", "2C 0B 19 03 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 03 01 00 01 D2 B4"),
    "NCR Pass Through - LCD Index 4": ("NCR Pass Through - LCD Index 4", "2C 0B 19 04 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 04 01 00 01 83 99"),
    "NCR Pass Through - LCD Index 5": ("NCR Pass Through - LCD Index 5", "2C 0B 19 05 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 05 01 00 01 F5 2D"),
    "NCR Pass Through - LCD Index 6": ("NCR Pass Through - LCD Index 6", "2C 0B 19 06 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 06 01 00 01 6E F1"),
    "NCR Pass Through - LCD Index 7": ("NCR Pass Through - LCD Index 7", "2C 0B 19 07 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 07 01 00 01 18 45"),
    "NCR Pass Through - LCD Index 8": ("NCR Pass Through - LCD Index 8", "2C 0B 19 08 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 08 01 00 01 CC AB"),
    "NCR Pass Through - LCD Index 9": ("NCR Pass Through - LCD Index 9", "2C 0B 19 09 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 09 01 00 01 BA 1F"),
    "NCR Pass Through - LCD Index 0A": ("NCR Pass Through - LCD Index 0A", "2C 0B 19 0A 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 0A 01 00 01 21 C3"),
    "NCR Pass Through - LCD Index OB": ("NCR Pass Through - LCD Index OB", "2C 0B 19 0B 01 00 01", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 05 19 0B 01 00 01 57 77"),
    "NCR Pass Through - Amount 0.02": ("NCR Pass Through - Amount 0.02", "2C 0B 19 86 01 00 01 00 00 24 00 30 2E 30 32 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 0E 19 86 01 00 01 00 00 24 00 30 2E 30 32 00 60 54"),
    "NCR Pass Through - Amount 1999.55": ("NCR Pass Through - Amount 1999.55", "2C 0B 19 86 01 00 01 00 00 24 00 31 39 39 39 2E 35 35 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 11 19 86 01 00 01 00 00 24 00 31 39 39 39 2E 35 35 00 26 85"),
    "NCR Pass Through - 86 command Amount 0.02": ("NCR Pass Through - 86 command Amount 0.02", "2C 0B 19 86 01 00 00 00 00 31 31 48 45 4C 4C 4F 20 57", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 10 19 86 01 00 00 00 00 31 31 48 45 4C 4C 4F 20 57 2C D2"),
    "NCR Pass Through - FE Hell": ("NCR Pass Through - FE Hell", "2C 0B 19 FE 01 00 01 00 00 48 45 4C 4C 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 0C 19 FE 01 00 01 00 00 48 45 4C 4C 00 6A F0"),
    "NCR Pass Through - FE Hello World Null Terminated with Formating": ("NCR Pass Through - FE Hello World Null Terminated with Formating", "2C 0B 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 57 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 17 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 57 00 69 2E"),
    "NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting": ("NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting", "2C 0B 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 57 4F 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 18 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 57 4F 00 0B B2"),
    "NCR Pass Through - FE Hello World Null Terminated formatted": ("NCR Pass Through - FE Hello World Null Terminated formatted", "2C 0B 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 1C 19 FE 01 00 01 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44 00 B2 9E"),
    "NCR With out Formating and wrapped": ("NCR With out Formating and wrapped", "2C 0B 01 FE 00 00 00 00 00 57 65 6C 63 6F 6D 65 20 54 68 69 73 20 69 73 20 61 20 54 45 53 54 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 1E 01 FE 00 00 00 00 00 57 65 6C 63 6F 6D 65 20 54 68 69 73 20 69 73 20 61 20 54 45 53 54 00 2F 7D"),
    "FE New Line": ("FE New Line", "2C 0B 01 FE 00 00 00 00 00 25 50 63 63 63 63 25 46 30 57 65 6C 63 6F 6D 65 0A 24 31 2E 30 30 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 1E 01 FE 00 00 00 00 00 25 50 63 63 63 63 25 46 30 57 65 6C 63 6F 6D 65 0A 24 31 2E 30 30 00 65 4A"),
    "FE Multiple Formats": ("FE Multiple Formats", "2C 0B 01 FE 00 00 00 00 00 25 50 63 63 31 35 25 46 30 53 4F 4C 44 45 0A 25 50 63 63 33 35 24 31 2E 30 30 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 22 01 FE 00 00 00 00 00 25 50 63 63 31 35 25 46 30 53 4F 4C 44 45 0A 25 50 63 63 33 35 24 31 2E 30 30 00 C2 E6"),
    "NCR Pass Through - 46 Command \"100\"": ("NCR Pass Through - 46 Command \"100\"", "2C 0B 19 46 01 00 02 00 00 31 30 30", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 0A 19 46 01 00 02 00 00 31 30 30 E4 D4"),
    "NCR Pass Through - 47 Command Amount 0.02": ("NCR Pass Through - 47 Command Amount 0.02", "2C 0B 19 47 01 00 02 00 00 24 00 30 2E 30 32 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 0E 19 47 01 00 02 00 00 24 00 30 2E 30 32 00 00 00"),
    "STORE LCD MESSAGE - Index 08 \"HELLO WORLD\" Centered": ("STORE LCD MESSAGE - Index 08 \"HELLO WORLD\" Centered", "01 03 08 14 00 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44", "56 69 56 4F 74 65 63 68 32 00 01 03 00 19 08 14 00 00 00 25 50 63 63 63 63 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44 00 00"),
    "STORE LCD MESSAGE - Index 09 \"HELLO WORLD\" 2 Lines": ("STORE LCD MESSAGE - Index 09 \"HELLO WORLD\" 2 Lines", "01 03 09 1A 00 00 00 25 50 63 63 31 35 25 46 32 48 45 4C 4C 4F 0A 25 50 63 63 33 35 57 4F 52 4C 44", "56 69 56 4F 74 65 63 68 32 00 01 03 00 1F 09 1A 00 00 00 25 50 63 63 31 35 25 46 32 48 45 4C 4C 4F 0A 25 50 63 63 33 35 57 4F 52 4C 44 00 00"),
    "STORE LCD MESSAGE - Index 0A \"HELLO WORLD\" Not Centered": ("STORE LCD MESSAGE - Index 0A \"HELLO WORLD\" Not Centered", "01 03 0A 14 00 00 00 25 50 30 30 30 30 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44", "56 69 56 4F 74 65 63 68 32 00 01 03 00 19 0A 14 00 00 00 25 50 30 30 30 30 25 46 32 48 45 4C 4C 4F 20 57 4F 52 4C 44 00 00"),
    "SET LCD MESSAGE - Index x": ("SET LCD MESSAGE - Index x", "01 02 ?? 00 00 00", "56 69 56 4F 74 65 63 68 32 00 01 02 00 04 ?? 00 00 00 00 00"),
    "New": ("New", "2C 0B 05 00 01 00 01 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 07 05 00 01 00 01 00 00 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Pass Through Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}
RX_ORDER = ["Pass Through Response"]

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
    if vb_str(title).strip().upper().startswith("ENTER (Y / Y / N / N)"):
        # Y/N question: show an OK/Cancel box instead of a text box (OK = Y, Cancel = N)
        r = DL.ShowMessageBox("", vb_str(prompt), 0)
        return "Y" if r == 1 else "N"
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
#  Converted from ADPT051.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ADPT051"
confirm = EMPTY
prompt = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT051")
try:
    if vb_ne(result, 0):
        log("--- PassThrough Start")
        send(" Pass-Through Mode, Start  Note: CRC LSB/MSB Manual Coding", tmo=10000)
        result = wait("Pass Through Response", 1, 10000)
    reset("Pass Through Response")
    if vb_ne(result, 0):
        log("--- NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting")
        send(" NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting", tmo=10000)
        result = wait("Pass Through Response", 1, 10000)
    if vb_ne(result, 0):
        prompt = cat(prompt, "Do you See 'HELL0WO'")
        confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
        result = (vb_or(vb_eq(confirm, "y"), vb_eq(confirm, "Y")))
    reset("Pass Through Response")
    if vb_ne(result, 0):
        log("--- PassThrough Stop")
        send(" Pass-Through Mode, Stop Note: CRC LSB/MSB Manual Coding", tmo=10000)
        result = wait("Pass Through Response", 1, 10000)
    log("\r\n")
    PrintMyResult(result)
except SystemExit:
    pass
summary()
