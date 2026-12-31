# ST600
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "03-xx resp 1": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 2": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03 23": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "03-xx resp 3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-xx resp 3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "03-xx resp 4": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-xx resp 4": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "03-xx resp 5": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 6": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 6": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 7": "56 69 56 4F 74 65 63 68 32 00 03 57 ?? ?? ?? FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 7": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "03-xx resp 8": "FF EE 08 00",
    "02-xx resp 8": "FF EE 08 00",
    "03-xx resp 9": "56 69 56 4F 74 65 63 68 32 00 03 23",
    "02-xx resp 9": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

# Commands and timeouts (same as in ST600.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "04-09": ("IDG", "04 09", 6000),
    "Case 0.1 - Get VAS Only": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.3 - Secure Get VAS Only": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.6 - Get VAS AND Payment": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.8 - Secure Get VAS AND Payment": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.13 - Get VAS OR Payment": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.14 - Secure Get VAS OR Payment": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.5 - Push VAS Only": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "Case 0.10 - Push VAS AND Payment": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 0C 47 6F 6F 67 6C 65 20 53 74 6F 72 65 DF ED 01 00 DF ED 02 05 40 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 2000),
    "02-40 Get VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "02-40 Get VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-40 Get VAS OR Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS OR Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-40 Push VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 5000),
    "02-40 Push VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 82 01 4C DF EF 1A 01 05 DF EF 1B 82 01 41 14 03 65 73 73 72 94 03 03 6F 69 64 04 23 34 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", 5000),
    "02-40 Payment Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 05 DF EF 1A 01 03", 5000),
    "03-40": ("IDG", "03 40", 2000),
    "04-00 w/ tag DFED3F = 01 (VAS data encryption ON)": ("IDG", "04 00 DF ED 3F 01 01", 5000),
    "04-00 w/ tag DFED3F = 00 (VAS data encryption OFF)": ("IDG", "04 00 DF ED 3F 01 00", 5000),
    "02-40 Get VAS AND Payment (2)": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "04-03 w/ tag DFED49 = 00 (VAS only mode off)": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00 DF ED 49 01 00", 5000),
    "04-03 w/ tag DFED49 = 01 (VAS only mode on)": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00 DF ED 49 01 01", 5000),
    "02-40 Get VAS AND Payment (3)": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "04-00 Terminal Mode = Get VAS Only": ("IDG", "04 00 DF EF 1A 01 02 DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Secure Get VAS Only": ("IDG", "04 00 DF EF 1A 01 0A DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Get VAS AND Payment": ("IDG", "04 00 DF EF 1A 01 01 DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Secure Get VAS AND Payment": ("IDG", "04 00 DF EF 1A 01 09 DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Get VAS OR Payment": ("IDG", "04 00 DF EF 1A 01 00 DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Secure Get VAS OR Payment": ("IDG", "04 00 DF EF 1A 01 08 DF ED 28 01 00", 2000),
    "04-00 Terminal Mode = Push VAS Only": ("IDG", "04 00 DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 2000),
    "04-00 Terminal Mode = Push VAS AND Payment": ("IDG", "04 00 DF EF 1A 01 05 DF EF 1B 82 01 41 14 03 65 73 73 72 94 03 03 6F 69 64 04 23 34 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", 2000),
    "04-00 Terminal Mode = Payment Only": ("IDG", "04 00 DF EF 1A 01 03", 2000),
    "03-06 - get group 8E config": ("IDG", "03 06 FF E4 01 8E", 5000),
    "04-09 (2)": ("IDG", "04 09", 6000),
    "C7-65 set private key": ("IDG", "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 2000),
    "01-01 - Auto Poll": ("IDG", "01 01 00", 2000),
    "01-01 - Poll On Demand": ("IDG", "01 01 01", 5000),
    "Burst mode OFF": ("IDG", "04 00 FF F7 01 00", 3000),
    "01-0B - USB-HID mode": ("IDG", "01 0B 00", 5000),
    "01-0B - USB-KB mode": ("IDG", "01 0B 01", 5000),
    "01-0C - Data output = Normal mode": ("IDG", "01 0C 00", 5000),
    "01-0C - Data output = Simplified output mode": ("IDG", "01 0C 01", 5000),
    "01-0C - Data output = Tags only": ("IDG", "01 0C 02", 5000),
    "01-0D - Auto output = Off": ("IDG", "01 0D 00", 2000),
    "01-0D - Auto output = for good reads": ("IDG", "01 0D 01", 2000),
    "01-0D - Auto output = for good & bad reads": ("IDG", "01 0D 02", 2000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    del replies[:]
    warn("Send sequence not found: [" + name + "]")
    return False


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from ST600.pts
# =====================================================================
result = 1
cmd = ""
failcount = 0
i = 0
j = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST600")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        log("--- 04-09 reset to default")
        send("04-09 (2)")
        result = wait("04 00", 6000)
        pause(500)
    if result:
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll")
        result = wait("01 00", 2000)
        pause(500)
    if result:
        log("--- Burst mode OFF")
        if readerType == "GR" or readerType == "NEO1":
            send("Burst mode OFF")
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        log("--- C7-65 set private key")
        send("C7-65 set private key")
        result = wait("C7 00", 2000)
        pause(500)
    for i in range(1, 4):
        if i == 1:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = Off")
                send("01-0D - Auto output = Off")
                result = wait("01 00", 2000)
                pause(500)
        if i == 2:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = for good reads")
                send("01-0D - Auto output = for good reads")
                result = wait("01 00", 2000)
                pause(500)
        if i == 3:
            if result:
                log("=======================================================")
                log("--- 01-0D - Auto output = for good & bad reads")
                send("01-0D - Auto output = for good & bad reads")
                result = wait("01 00", 2000)
                pause(500)
        for j in range(1, 10):
            if j == 1:
                if result:
                    log("--- Case 0.1 - Get VAS Only")
                    send("Case 0.1 - Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Get VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS Only")
                    send("04-00 Terminal Mode = Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 2:
                if result:
                    log("--- Case 0.3 - Secure Get VAS Only")
                    send("Case 0.3 - Secure Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.3 - Secure Get VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS Only")
                    send("04-00 Terminal Mode = Secure Get VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 3:
                if result:
                    log("--- Case 0.6 - Get VAS AND Payment")
                    send("Case 0.6 - Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.6 - Get VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS AND Payment")
                    send("04-00 Terminal Mode = Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 4:
                if result:
                    log("--- Case 0.8 - Secure Get VAS AND Payment")
                    send("Case 0.8 - Secure Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.8 - Secure Get VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS AND Payment")
                    send("04-00 Terminal Mode = Secure Get VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 5:
                if result:
                    log("--- Case 0.13 - Get VAS OR Payment")
                    send("Case 0.13 - Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.13 - Get VAS OR Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Get VAS OR Payment")
                    send("04-00 Terminal Mode = Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 6:
                if result:
                    log("--- Case 0.14 - Secure Get VAS OR Payment")
                    send("Case 0.14 - Secure Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.14 - Secure Get VAS OR Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Secure Get VAS OR Payment")
                    send("04-00 Terminal Mode = Secure Get VAS OR Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 7:
                if result:
                    log("--- Case 0.5 - Push VAS Only")
                    send("Case 0.5 - Push VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.5 - Push VAS Only"
                if result:
                    log("--- 04-00 Terminal Mode = Push VAS Only")
                    send("04-00 Terminal Mode = Push VAS Only")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 8:
                if result:
                    log("--- Case 0.10 - Push VAS AND Payment")
                    send("Case 0.10 - Push VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.10 - Push VAS AND Payment"
                if result:
                    log("--- 04-00 Terminal Mode = Push VAS AND Payment")
                    send("04-00 Terminal Mode = Push VAS AND Payment")
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 9:
                if result:
                    log("--- 04-00 Terminal Mode = Payment Only")
                    send("04-00 Terminal Mode = Payment Only")
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Payment Only"
            if result:
                log("--- VAS data auto output")
                DL.ShowMessageBox("", "Tapped Android phone (Merchant APP: %s) --> Click OK" % cmd, 0)
                if i == 1:
                    log("--- 03-40")
                    send("03-40")
                    if j == 3 or j == 4 or j == 8:
                        result = wait("03 23", 2000)
                        if result:
                            result = wait("03-xx resp %s" % j, 2000)
                    else:
                        result = wait("03-xx resp %s" % j, 2000)
                    pause(500)
                if i >= 2:
                    if j == 3 or j == 4 or j == 8:
                        result = wait("02 23", 2000)
                        if result:
                            result = wait("02-xx resp %s" % j, 2000)
                    else:
                        result = wait("02-xx resp %s" % j, 2000)
                pause(500)
                if not result:
                    failcount = failcount + 1
                    log("** FAIL")
                    result = 1
    if failcount:
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
