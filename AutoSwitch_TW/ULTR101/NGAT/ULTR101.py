import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in ULTR101.txt, command body, original frame)
SEQ = {
    "CLT 02-01": ("CLT 02-01", "02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 01 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 0C E0"),
    "CLT 02-40": ("CLT 02-40", "02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", "56 69 56 4F 74 65 63 68 32 00 02 40 00 0D 1E 9C 01 00 9F 02 06 00 00 00 00 15 00 00 C4"),
    "PT Start": ("PT Start", "2C 01 01", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 01 1D 19"),
    "Set Configuration Global On (NEO2)": ("Set Configuration Global On (NEO2)", "04 00 DF EE 7C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 01 00 00"),
    "Set Configuration Global Off (NEO2)": ("Set Configuration Global Off (NEO2)", "04 00 DF EE 7C 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7C 01 00 00 00"),
    "Antenna Enable": ("Antenna Enable", "28 01 01", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 01 94 1F"),
    "Poll for Token (10 sec)": ("Poll for Token (10 sec)", "2C 02 0A 00", "56 69 56 4F 74 65 63 68 32 00 2C 02 00 02 0A 00 B1 E4"),
    "Antenna Disable": ("Antenna Disable", "28 01 00", "56 69 56 4F 74 65 63 68 32 00 28 01 00 01 00 84 3E"),
    "PT Stop": ("PT Stop", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
    "d) PT ISO APDU - SELECT PPSE": ("d) PT ISO APDU - SELECT PPSE", "2C 03 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00", "56 69 56 4F 74 65 63 68 32 00 2C 03 00 14 00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00 72 6F"),
    "m) MiFare Read Block 0 to 5": ("m) MiFare Read Block 0 to 5", "2C 07 34 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 34 00 B4 29"),
    "Mifare auth - Sector 1": ("Mifare auth - Sector 1", "2C 06 01 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 FF FF FF FF FF FF 4B C8"),
    "Multiple Mifare Auth": ("Multiple Mifare Auth", "2C 06 ?? 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 ?? 01 FF FF FF FF FF FF 00 00"),
    "Mifare Auth - Sector 3": ("Mifare Auth - Sector 3", "2C 06 04 01 FF FF FF FF FF FF", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 04 01 FF FF FF FF FF FF 76 03"),
    "Mifare auth - Sector (INCORRECT)": ("Mifare auth - Sector (INCORRECT)", "2C 06 01 01 AA AA AA AA AA AA", "56 69 56 4F 74 65 63 68 32 00 2C 06 00 08 01 01 AA AA AA AA AA AA 00 00"),
    "m) MiFare Read Block 0 to F": ("m) MiFare Read Block 0 to F", "2C 07 7F 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 7F 00 65 1F"),
    "n) MiFare Write Sector 0 Block 2 ('11 . . . 11')": ("n) MiFare Write Sector 0 Block 2 ('11 . . . 11')", "2C 08 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 11 85 70"),
    "o) MiFare Write Sector 0 Block 2 ('00 . . . 00')": ("o) MiFare Write Sector 0 Block 2 ('00 . . . 00')", "2C 08 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 12 71 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 D5 76"),
    "Read 1 Block, starting Block #0": ("Read 1 Block, starting Block #0", "2C 07 41 00", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 00 00 00"),
    "Read 1 Block, starting Block #1": ("Read 1 Block, starting Block #1", "2C 07 41 01", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 01 00 00"),
    "Read 1 Block, starting Block #2": ("Read 1 Block, starting Block #2", "2C 07 41 02", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 02 00 00"),
    "Read 1 Block, starting Block #3": ("Read 1 Block, starting Block #3", "2C 07 41 03", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 03 00 00"),
    "Read 1 Block, starting Block #4": ("Read 1 Block, starting Block #4", "2C 07 41 04", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 04 00 00"),
    "Read 1 Block, starting Block #5": ("Read 1 Block, starting Block #5", "2C 07 41 05", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 05 00 00"),
    "Read 1 Block, starting Block #6": ("Read 1 Block, starting Block #6", "2C 07 41 06", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 06 00 00"),
    "Read 1 Block, starting Block #7": ("Read 1 Block, starting Block #7", "2C 07 41 07", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 07 00 00"),
    "Read 1 Block, starting Block #8": ("Read 1 Block, starting Block #8", "2C 07 41 08", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 08 00 00"),
    "Read 1 Block, starting Block #9": ("Read 1 Block, starting Block #9", "2C 07 41 09", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 09 00 00"),
    "Read 1 Block, starting Block #10": ("Read 1 Block, starting Block #10", "2C 07 41 0A", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 0A 00 00"),
    "Read 1 Block, starting Block #11": ("Read 1 Block, starting Block #11", "2C 07 41 0B", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 0B 00 00"),
    "Read 1 Block, starting Block #12": ("Read 1 Block, starting Block #12", "2C 07 31 0C", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 31 0C 00 00"),
    "Read 1 Block, starting Block #13": ("Read 1 Block, starting Block #13", "2C 07 41 0D", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 0D 00 00"),
    "Read 1 Block, starting Block #14": ("Read 1 Block, starting Block #14", "2C 07 41 0E", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 0E 00 00"),
    "Read 1 Block, starting Block #15": ("Read 1 Block, starting Block #15", "2C 07 41 0F", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 0F 00 00"),
    "Read 1 Block, starting Block #16": ("Read 1 Block, starting Block #16", "2C 07 41 10", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 10 00 00"),
    "Read 1 Block, starting Block #17": ("Read 1 Block, starting Block #17", "2C 07 41 11", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 11 00 00"),
    "Read 1 Block, starting Block #18": ("Read 1 Block, starting Block #18", "2C 07 41 12", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 12 00 00"),
    "Read Block": ("Read Block", "2C 07 41 ??", "56 69 56 4F 74 65 63 68 32 00 2C 07 00 02 41 ?? 00 00"),
    "Write Block #2": ("Write Block #2", "2C 08 41 02 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 02 11 11 11 11 00 00"),
    "Write Block #3": ("Write Block #3", "2C 08 41 03 11 11 11 11", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 03 11 11 11 11 00 00"),
    "Write Block #5": ("Write Block #5", "2C 08 41 05 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 05 00 00 00 00 00 00"),
    "Write Block #6": ("Write Block #6", "2C 08 41 06 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 06 00 00 00 00 00 00"),
    "Write Block #7": ("Write Block #7", "2C 08 41 07 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 07 00 00 00 00 00 00"),
    "Write Block #9": ("Write Block #9", "2C 08 41 09 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 09 00 00 00 00 00 00"),
    "Write Block #10": ("Write Block #10", "2C 08 41 0A 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 0A 00 00 00 00 00 00"),
    "Write Block #11": ("Write Block #11", "2C 08 41 0B 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 0B 00 00 00 00 00 00"),
    "Write Block #13": ("Write Block #13", "2C 08 41 0D 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 0D 00 00 00 00 00 00"),
    "Write Block #14": ("Write Block #14", "2C 08 41 0E 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 0E 00 00 00 00 00 00"),
    "Write Block #15": ("Write Block #15", "2C 08 41 0F 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 0F 00 00 00 00 00 00"),
    "Write Block #17": ("Write Block #17", "2C 08 41 11 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 11 00 00 00 00 00 00"),
    "Write Block #18": ("Write Block #18", "2C 08 41 12 00 00 00 00", "56 69 56 4F 74 65 63 68 32 00 2C 08 00 06 41 12 00 00 00 00 00 00"),
    "60-16 Contact Set ICS Identification (02 = Default)": ("60-16 Contact Set ICS Identification (02 = Default)", "60 16 02", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 02 B3 FD"),
    "60-16 Contact Set ICS Identification (04)": ("60-16 Contact Set ICS Identification (04)", "60 16 04", "56 69 56 4F 74 65 63 68 32 00 60 16 00 01 04 75 9D"),
    "60-03 Contact Set Application Data (VISA)": ("60-03 Contact Set Application Data (VISA)", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "56 69 56 4F 74 65 63 68 32 00 60 03 00 65 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 F3 97"),
    "60-06 Contact Set Terminal Data 2C": ("60-06 Contact Set Terminal Data 2C", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C C3 41"),
    "60-06 4C config": ("60-06 4C config", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", "56 69 56 4F 74 65 63 68 32 00 60 06 00 C8 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C D4 28"),
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": ("Raw 2C 01 00", "2C 01 00", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "PT command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Enable (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "Poll for Token (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08",
    "MiFare Auth Sector 1": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Mifare Read Block 0-F": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 F0 F0 E2 F4 B7 51 28 04 00 00 00 00 00 21 05 13 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 6D 58",
    "MiFare Write Accepted": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Pass Through Stop": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "Read Block OK": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 10",
    "Read Block FAILED (Failed/Nak)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
    "Tag DFEC0F (02)": "DF EC 0F ?? 02 44 00 00 07",
}
RX_ORDER = ["04 00", "PT command (OK)", "Antenna Enable (OK)", "Poll for Token (OK)", "MiFare Auth Sector 1", "Mifare Read Block 0-F", "MiFare Write Accepted", "Pass Through Stop", "02-01 resp", "02-40 resp", "02-40 resp (NEO3)", "02 50 (NEO4)", "Read Block OK", "Read Block FAILED (Failed/Nak)", "Tag DFEC0F (02)"]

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
    if flags in (3, 4):
        text = text + "\r\n\r\n(OK = Yes, Cancel = No)"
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
        ok = DL.SendCommand_ReplaceCommand(tid, body)
    elif tmo is not None:
        ok = DL.SendCommand(tid, max(int(vb_num(tmo)), MIN_TIMEOUT))
    else:
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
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
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?\r\nOK = Yes, Cancel = No", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nOK = GR, Cancel = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from ULTR101.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "ULTR101"
atcmd = EMPTY
Fail = EMPTY
i = EMPTY
j = EMPTY
k = EMPTY
Pass = EMPTY
readercheck = EMPTY
resultignore = EMPTY
TD = EMPTY
vbyesonly = EMPTY

def ReadBlock():
    global Fail, Pass, i, result
    log("\r\n")
    log("---------- READ ALL BLOCKS ----------")
    i = 0
    _t1_end = vb_num(39)
    _t1_step = vb_num(1)
    while (vb_num(i) <= _t1_end) if _t1_step >= 0 else (vb_num(i) >= _t1_end):
        reset()
        log(cat("\r\n", "--- Read Block #", i, " ---"))
        if vb_le(i, 9):
            i = cat("00", i)
        else:
            i = cat("0", i)
        pause(100)
        send("Read Block", i, "D", tmo=2000)
        result = wait("Read Block OK", 1, 2000)
        PrintMyResult(result)
        if vb_eq(result, 1):
            Pass = vb_add(Pass, 1)
        else:
            Fail = vb_add(Fail, 1)
        i = vb_num(i) + _t1_step
    log(cat("\r\n", "PASSED = ", Pass, "\r\n", "FAILED = ", Fail))

def WriteBlock():
    global result
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        log("---------- WRITE BLOCKS ----------")
        log("\r\n")
        reset()
        log("---Write Block #2")
        send("Write Block #2", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #3")
        send("Write Block #3", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #5")
        send("Write Block #5", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #6")
        send("Write Block #6", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #7")
        send("Write Block #7", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #9")
        send("Write Block #9", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #10")
        send("Write Block #10", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #11")
        send("Write Block #11", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #13")
        send("Write Block #13", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #14")
        send("Write Block #14", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #15")
        send("Write Block #15", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #17")
        send("Write Block #17", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---Write Block #18")
        send("Write Block #18", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)
    msgbox("Remove the card", vbyesonly)
    if vb_ne(result, 0):
        pause(300)
        log("\r\n")
        reset()
        log("---PT Stop")
        send("PT Stop", tmo=10000)
        result = wait("PT command (OK)", 1, 10000)

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ULTR101")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Is this NEO4 project?", 4)
    Pass = 0
    Fail = 0
    j = 1
    k = 0
    result = 1
    TD = inputbox(cat("Which CT terminal data do u want to load?", "\r\n", "1 -- 2C", "\r\n", "2 -- 4C"), 0)
    if vb_eq(TD, 1):
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification = 02")
        send("60-16 Contact Set ICS Identification (02 = Default)")
        pause(200)
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data: 2C")
        send("60-06 Contact Set Terminal Data 2C")
        pause(200)
    elif vb_eq(TD, 2):
        log("\r\n")
        log("--- 60-16 Contact Set ICS Identification = 04")
        send("60-16 Contact Set ICS Identification (04)")
        pause(200)
        log("\r\n")
        log("--- 60-06 Contact Set Terminal Data: 4C")
        send("60-06 4C config")
        pause(200)
    log("\r\n")
    log("--- 60-03 Contact Set Application Data (VISA)")
    send("60-03 Contact Set Application Data (VISA)")
    pause(200)
    send("", "56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38", "H")
    pause(200)
    send("Set Configuration Global On (NEO2)", tmo=2000)
    result = wait("04 00", 1, 2000)
    atcmd = msgbox("Does reader support cmd 02-01?", 4)
    if vb_eq(atcmd, 6):
        if vb_ne(result, 0):
            msgbox("Place Mifare Ultralight C card on reader and then click OK", vbyesonly)
            reset()
            log("\r\n")
            log("--- cmd 02-01 ==================================================================")
            send("CLT 02-01", tmo=4000)
            if vb_eq(readercheck, 7):
                result = wait("02-01 resp", 1, 4000)
            if vb_eq(readercheck, 6):
                result = wait("02 50 (NEO4)", 1, 4000)
            if vb_ne(result, 0):
                result = wait("Tag DFEC0F (02)", 1, 4000)
            pause(200)
            if vb_ne(result, 0):
                ReadBlock()
            if vb_ne(result, 0):
                WriteBlock()
    atcmd = msgbox("Does reader support cmd 02-40?", 4)
    if vb_eq(atcmd, 6):
        if vb_ne(result, 0):
            msgbox("Place Mifare Ultralight card C on reader and then click OK", vbyesonly)
            reset()
            log("\r\n")
            log("--- cmd 02-40 ==================================================================")
            send("CLT 02-40", tmo=4000)
            if vb_eq(readercheck, 7):
                if vb_ne(readerType, "NEO2"):
                    result = wait("02-40 resp", 1, 4000)
                if vb_eq(readerType, "NEO2"):
                    result = wait("02-40 resp (NEO3)", 1, 4000)
            elif vb_eq(readercheck, 6):
                result = wait("02 50 (NEO4)", 1, 4000)
            if vb_ne(result, 0):
                result = wait("Tag DFEC0F (02)", 1, 4000)
            pause(200)
            if vb_ne(result, 0):
                ReadBlock()
            if vb_ne(result, 0):
                WriteBlock()
    if vb_eq(result, 0):
        log("\r\n")
        reset()
        log("---PT Stop")
        send("PT Stop")
        pause(200)
    send("Set Configuration Global Off (NEO2)", tmo=3000)
    resultignore = wait("04 00", 1, 3000)
    log("\r\n")
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
