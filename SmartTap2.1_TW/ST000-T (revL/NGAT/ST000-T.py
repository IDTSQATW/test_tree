# ST000-T: SmartTap 2.1, Test Suite 0: 18 cases. Every case: set the configuration (group 8E), then 02-40 with the phone.
# Converted from ST000-T.pts. Phone with the Merchant APP; MSR card for the last step.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in ST000-T.txt
COMMANDS = {
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 4000),
    "DFEE44": ("04 00 DF EE 44 02 9D FF", 3000),
    "Group 80": ("04 03 DF EE 2D 01 80 9F 01 00 9F 1A 02 08 40 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 5F 57 00 DF 60 00 DF 62 00 DF 63 00 DF 81 08 00 DF 81 09 00 DF 81 0A 00 DF 81 0D 00 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 1C 02 00 00 DF 81 1D 01 00 DF 81 1E 01 10 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 2C 01 00 9F 09 02 00 02 9F 15 02 11 11 9F 16 00 9F 1E 08 30 30 30 30 30 30 30 30 9F 33 00 9F 35 01 22 9F 40 05 00 00 00 00 00 9F 4E 00 9F 6D 02 00 01 9F 7E 00 DF EE 0F 01 01 DF EE 37 01 03 DF EE 38 01 00 DF 81 1B 01 00 DF EF 46 02 9F 02 DF EF 4F 02 9F 02 DF EF 4E 02 9F 02", 3000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "C7-33": ("C7 33", 5000),
    "C7-36 = 03": ("C7 36 03", 5000),
    "C7-65 set private key": ("C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 5000),
    "poll on demand": ("01 01 01", 3000),
    "burst mode off": ("04 00 FF F7 01 00", 5000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "case 0.1": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.1 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.2": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.2 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.3": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.3 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.4": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.4 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.5": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.5 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.6": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.6 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.7": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.7 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.8": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.8 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.9": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.9 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.10": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 0C 47 6F 6F 67 6C 65 20 53 74 6F 72 65 DF ED 01 00 DF ED 02 05 40 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.10 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 0C 47 6F 6F 67 6C 65 20 53 74 6F 72 65 DF ED 01 00 DF ED 02 05 40 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.11": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 00 DF ED 03 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.11 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 00 DF ED 03 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.12": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.12 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.13": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.13 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.14": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.14 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.15": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.15 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.16": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.16 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.17": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 00 DF ED 03 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.17 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 00 DF ED 03 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.18": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.18 (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 1": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-40 case 2": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-40 case 3": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "02-40 case 4": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "02-40 case 5": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 5000),
    "02-40 case 6": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-40 case 7": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-40 case 8": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-40 case 9": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-40 case 10": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 82 01 4C DF EF 1A 01 05 DF EF 1B 82 01 41 14 03 65 73 73 72 94 03 03 6F 69 64 04 23 34 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", 5000),
    "02-40 case 11": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-40 case 12": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-40 case 13": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 5000),
    "02-40 case 14": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-40 case 15": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 5000),
    "02-40 case 16": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-40 case 17": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-40 case 18": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
}

# Expected replies (?? = any byte, ** = byte that can be missing)
RX = {
    "DFEE25 = 0011": "DF EE 25 02 00 11",
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 0C": "56 69 56 4F 74 65 63 68 32 00 02 0C 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 82 01 97 DF EF 76 82 01 91 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 44 03 00 00 01 53 61 73 76 94 01 05 69 05 01 F7 97 98 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 54 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 2 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 82 01 97 DF EF 76 82 01 91 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 44 03 00 00 01 53 61 73 76 94 01 05 69 05 01 F7 97 98 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 54 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42",
    "02-40 case 3": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 4": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 82 01 97 DF EF 76 82 01 91 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 44 03 00 00 01 53 61 73 76 94 01 05 69 05 01 F7 97 98 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 54 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 4 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 82 01 97 DF EF 76 82 01 91 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 44 03 00 00 01 53 61 73 76 94 01 05 69 05 01 F7 97 98 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 14 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 ?? 54 02 19 ?? ?? 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42",
    "02-40 case 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 5 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 04 DF EF 76 00",
    "02-40 case 5 (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-40 case 6": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 6 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 7": "FF EE 08 ?? FF EE 1F 04 ?? 90 01 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 7 (NEO2)": "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 8": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 8 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 9": "FF EE 08 ?? FF EE 1F 04 ?? 90 01 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 9 (NEO2)": "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 10": "FF EE 08 00",
    "02-40 case 11": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 ?? FF EE 1F 04 ?? 91 01 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 11 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 12": "FF EE 08 ?? FF EE 1F 04 ?? 6A 82",
    "02-40 case 13": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 13 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 14": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 14 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 15": "FF EE 08 ?? FF EE 1F 04 ?? 90 01 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 15 (NEO2)": "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 16": "FF EE 08 ?? FF EE 1F 04 ?? 90 01 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 16 (NEO2)": "FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 17": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 08 ?? FF EE 1F 04 ?? 91 02 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C1",
    "02-40 case 17 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? D4 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B",
    "02-40 case 18": "FF EE 08 ?? FF EE 1F 04 ?? 6A 82",
}

# Cases with payment: the first reply must be 02 23. SmartTap data can follow it
PAYMENT_CASES = (6, 7, 8, 9, 10, 12, 15, 16, 18)
NO_SMARTTAP_DATA = (10, 12, 18)      # checked only for readers before NEO2

LINK_LOSS = "DEACTIVATED - Link loss"
# (cases, SmartTap status, payment status) shown by the phone APP
APP_MESSAGES = (
    ((1, 2, 3, 4, 5, 13, 14), "SUCCESS", LINK_LOSS),
    ((6, 8, 10), "SUCCESS", "SUCCESS"),
    ((7, 9, 15, 16), "ERROR", "SUCCESS"),
    ((11, 17), "ERROR", LINK_LOSS),
    ((12, 18), LINK_LOSS, "SUCCESS"),
)

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    if frames:
        received += " " + " ".join(frames)
        no_reply_at = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not matches(RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    # ?? = any byte, ** = byte that can be missing
    pattern = re.sub(r"(\*\* ?)+", lambda m: "(?:[0-9A-F]{2} ?){0,%d}" % m.group().count("**"), pattern)
    return re.search(pattern.replace("??", "[0-9A-F]{2}"), received) is not None


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received
    for i in range(20):
        if not listen(50):
            break
    received = ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?", 0) == 1:
        return "GR"
    return "NEO1"


def step(name, expected, limit_ms, pause_ms):
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, limit_ms)
    pause(pause_ms)
    return ok


def prepare_reader():
    # 1 = reader is ready for the test
    if not step("poll on demand", "01-01 resp 00", 3000, 500):
        return 0
    if not step("burst mode off" + neo2, "04-00 resp 00", 3000, 500):
        return 0
    if neo2:
        if not step("DFEE44", "04-00 resp 00", 3000, 500):
            return 0
        if not step("Group 80", "04-00 resp 00", 3000, 500):
            return 0
    pause(1000)
    if not step("C7-65 set private key", "C7 00", 5000, 0):
        return 0
    if not neo2:
        # SmartTap needs a TDES data key and encryption 03
        pause(1000)
        ready = step("C7-33", "C7-33 resp = TDES", 5000, 0)
        if ready:
            pause(1000)
            ready = step("Get Data Encryption (C7-37)", "C7-37 resp", 5000, 0)
        if not ready:
            log("*** Please load data key (TDES type) & enabled encryption (03) by manual first...")
            return 0
    return 1


def check_reply(k):
    name = "02-40 case %d" % k
    if k in PAYMENT_CASES:
        ok = wait("02 23", 5000)
        pause(1000)
        if not ok:
            return 0
        if neo2 and k in NO_SMARTTAP_DATA:
            return 1
        return wait(name + neo2, 10000)
    if not neo2:
        return wait(name, 10000)
    if wait(name + neo2, 5000):
        return 1
    return wait(name + " (NEO3)", 5000) if k == 5 else 0


def check_phone(k):
    for cases, smarttap, payment in APP_MESSAGES:
        if k in cases:
            if message("Phone APP displayed msg:\r\n\r\nSmartTap Status: %s\r\nPayment Status: %s\r\nValidation Status: Validation succeeded" % (smarttap, payment)):
                return 1
            log("***** RX was Passed, but APP msg was Failed *****")
    return 0


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST000-T")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
neo2 = " (NEO2)" if reader_type == "NEO2" else ""
msr = message("Does the reader support MSR?")
failures = 0
stopped = False

result = prepare_reader()
if result:
    message("The case tested SmartTap 2.1 -- Test Suite 0")
    for k in range(1, 19):
        clear_replies()
        log("Set config -- 0.%d =============================================================" % k)
        send("case 0.%d" % k + neo2)
        result = wait("04-00 resp 00", 5000)
        if not result:
            failures += 1
            continue
        pause(1000)
        # OK = continue, Cancel = stop the script and mark the test as FAIL
        if not message("Click OK --> tap mobile phone (Merchant APP w/ case 0.%d)" % k):
            DL.SetWindowText("Red", "***** FAIL ***** Operator selected Cancel at case 0.%d, script stopped" % k)
            result = 0
            stopped = True
            break
        clear_replies()
        log("--- 02-40 case 0.%d" % k)
        send("02-40 case %d" % k)
        if not (check_reply(k) and check_phone(k)):
            failures += 1
            DL.SetWindowText("Red", "***** FAIL ***** case 0.%d" % k)
        pause(500)

if result and msr and not stopped:
    clear_replies()
    message("Click OK --> Swipe card")
    log("--- 02-40, swipe card")
    send("02-40")
    if not wait("DFEE25 = 0011", 4000):
        failures += 1
        DL.SetWindowText("Red", "***** FAIL ***** swipe card")
    pause(500)

# ---------------- RESULT ----------------
if failures or not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
