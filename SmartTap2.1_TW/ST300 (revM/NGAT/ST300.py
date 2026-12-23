# ST300: converted from ST300.pts
# The commands and their timeouts are in ST300.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in ST300.txt
TIDS = {
    "81-02": "81-02",
    "Check DUKPT Keys Extended (81-0C) AR": "Check DUKPT Keys Extended (81-0C) AR",
    "C7-65 set private key": "C7-65 set private key",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "04-00 w/ tag DFED3F = 01 (VAS data encryption ON)": "04-00 w/ tag DFED3F = 01 (VAS data encryption ON)",
    "04-00 w/ tag DFED3F = 00": "04-00 w/ tag DFED3F = 00",
    "case 0.1": "case 0.1",
    "case 0.1 (NEO2)": "case 0.1 (NEO2)",
    "case 0.3": "case 0.3",
    "case 0.3 (NEO2)": "case 0.3 (NEO2)",
    "case 0.5": "case 0.5",
    "case 0.5 (NEO2)": "case 0.5 (NEO2)",
    "case 0.6": "case 0.6",
    "case 0.6 (NEO2)": "case 0.6 (NEO2)",
    "case 0.8": "case 0.8",
    "case 0.8 (NEO2)": "case 0.8 (NEO2)",
    "case 0.10": "case 0.10",
    "case 0.10 (NEO2)": "case 0.10 (NEO2)",
    "case 0.13": "case 0.13",
    "case 0.13 (NEO2)": "case 0.13 (NEO2)",
    "case 0.14": "case 0.14",
    "case 0.14 (NEO2)": "case 0.14 (NEO2)",
    "02-01 case 1": "02-01 case 1",
    "02-01 case 3": "02-01 case 3",
    "02-01 case 5": "02-01 case 5",
    "02-01 case 6": "02-01 case 6",
    "02-01 case 8": "02-01 case 8",
    "02-01 case 10": "02-01 case 10",
    "02-01 case 13": "02-01 case 13",
    "02-01 case 14": "02-01 case 14",
    "02-40 case 1": "02-40 case 1",
    "02-40 case 3": "02-40 case 3",
    "02-40 case 5": "02-40 case 5",
    "02-40 case 6": "02-40 case 6",
    "02-40 case 8": "02-40 case 8",
    "02-40 case 10": "02-40 case 10",
    "02-40 case 13": "02-40 case 13",
    "02-40 case 14": "02-40 case 14",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "81-02 data key": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 00 FF FF 01",
    "81-0C data key": "02 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 0C": "56 69 56 4F 74 65 63 68 32 00 02 0C 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-01 case 1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-40 case 1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 21 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-01 case 3": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-01 case 3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 3": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-40 case 3 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 21 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-01 case 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-01 case 5 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 04 DF EF 76 00 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-40 case 5 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 21 ** ** ** ** ** ** FF EE 08 04 DF EF 76 00 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-01 case 6": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 6 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 6": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 6 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 8": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 8 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 8": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 8 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-01 case 10": "FF EE 08 00",
    "02-40 case 10": "FF EE 08 00",
    "02-01 case 13": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-01 case 13 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 13": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-40 case 13 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 21 ** ** ** ** ** ** FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-01 case 14": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-01 case 14 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 14": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01",
    "02-40 case 14 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 21 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
caseNO = ""
cmdcheck = 0
countf = 0
end_case = 0
idtech = 0
k = 0
r = 0
start_case = 0
vivotech = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST300")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        pause(1000)
        log("--- 81-02")
        send("81-02")
        result = wait("81-02 data key", 1500)
        result = invert(result)

        if not result:
            DL.SetWindowText("Red", "Please remove data key and then restart test.....")
elif result:
    pause(1000)
    log("--- Check DUKPT Keys Extended (81-0C) AR")
    send("Check DUKPT Keys Extended (81-0C) AR")
    result = wait("81-0C data key", 1500)
    result = invert(result)

    if not result:
        DL.SetWindowText("Red", "Please remove data key and then restart test.....")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)

if result:
    pause(1000)
    log("--- Burst mode off  ** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")
    else:
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    pause(1000)
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 5000)

if result:
    pause(1000)
    log("--- 04-00 w/ tag DFED3F = 01 (VAS data encryption ON)")
    send("04-00 w/ tag DFED3F = 01 (VAS data encryption ON)")
    result = wait("04-00 resp 00", 5000)

if result:
    message("The case tested SmartTap 2.1 -- Test Suite 0")
    start_case = 1
    end_case = 14

    for k in range(1, 9):
        if k == 1:
            caseNO = "1"

        if k == 2:
            caseNO = "3"

        if k == 3:
            caseNO = "5"

        if k == 4:
            caseNO = "6"

        if k == 5:
            caseNO = "8"

        if k == 6:
            caseNO = "10"

        if k == 7:
            caseNO = "13"

        if k == 8:
            caseNO = "14"
        log("Set config -- case 0.%s =============================================================" % caseNO)

        if readerType != "NEO2":
            send("case 0.%s" % caseNO)
        else:
            send("case 0.%s (NEO2)" % caseNO)
        result = wait("04-00 resp 00", 5000)

        if result:
            pause(1000)

            if k == start_case:
                cmdcheck = yes_no("Does reader support cmd 02-01?")

                if cmdcheck == YES:
                    vivotech = 1

            if vivotech == 1:
                message("Click OK --> tap mobile phone (Merchant APP w/ case 0.%s)" % caseNO)
                log("--- 02-01 case %s" % caseNO)
                send("02-01 case %s" % caseNO)

                if k >= 4 and k <= 6:
                    r = wait("02 23", 5000)

                    if readerType == "NEO2":
                        if r:
                            if not k == 6:
                                r = wait("02-01 case %s (NEO2)" % caseNO, 10000)
                    else:
                        r = wait("02-01 case %s" % caseNO, 10000)
                else:
                    if readerType == "NEO2":
                        r = wait("02-01 case %s (NEO2)" % caseNO, 10000)

                    if readerType != "NEO2":
                        r = wait("02-01 case %s" % caseNO, 10000)

                if not r:
                    countf = countf + 1
                    log("***** FAIL *****")
                pause(500)
            else:
                log("cmd 02-01: NA")

            if k == start_case:
                cmdcheck = yes_no("Does reader support cmd 02-40?")

                if cmdcheck == YES:
                    idtech = 1

            if idtech == 1:
                message("Click OK --> tap mobile phone (Merchant APP w/ case 0.%s)" % caseNO)
                log("--- 02-40 case %s" % caseNO)
                send("02-40 case %s" % caseNO)

                if k >= 4 and k <= 6:
                    r = wait("02 23", 5000)

                    if readerType == "NEO2":
                        if r:
                            if not k == 6:
                                r = wait("02-40 case %s (NEO2)" % caseNO, 10000)
                    else:
                        r = wait("02-40 case %s" % caseNO, 10000)
                else:
                    if readerType == "NEO2":
                        r = wait("02-40 case %s (NEO2)" % caseNO, 10000)

                    if readerType != "NEO2":
                        r = wait("02-40 case %s" % caseNO, 10000)

                if not r:
                    countf = countf + 1
                    log("***** FAIL *****")
                pause(500)
            else:
                log("cmd 02-40: NA")
        else:
            countf = countf + 1

if countf:
    result = 0
send("04-00 w/ tag DFED3F = 00")
pause(300)

if not result:
    fail("Final result = FAILED")
summary()
