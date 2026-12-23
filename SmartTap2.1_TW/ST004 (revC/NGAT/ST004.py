# ST004: converted from ST004.pts
# The commands and their timeouts are in ST004.txt.
import re
import time

RetOfStep = True
Result = True

# Name in the script -> TID in ST004.txt
TIDS = {
    "C7-65 set private key": "C7-65 set private key",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "Set SmartTap support -FFF3-0x17": "Set SmartTap support -FFF3-0x17",
    "case 4.1": "case 4.1",
    "case 4.1 (NEO2)": "case 4.1 (NEO2)",
    "case 4.2": "case 4.2",
    "case 4.2 (NEO2)": "case 4.2 (NEO2)",
    "case 4.3": "case 4.3",
    "case 4.3 (NEO2)": "case 4.3 (NEO2)",
    "case 4.4": "case 4.4",
    "case 4.4 (NEO2)": "case 4.4 (NEO2)",
    "case 4.5": "case 4.5",
    "case 4.5 (NEO2)": "case 4.5 (NEO2)",
    "case 4.6": "case 4.6",
    "case 4.6 (NEO2)": "case 4.6 (NEO2)",
    "case 4.7": "case 4.7",
    "case 4.7 (NEO2)": "case 4.7 (NEO2)",
    "case 4.8": "case 4.8",
    "case 4.8 (NEO2)": "case 4.8 (NEO2)",
    "case 4.9": "case 4.9",
    "case 4.9 (NEO2)": "case 4.9 (NEO2)",
    "case 4.10": "case 4.10",
    "case 4.10 (NEO2)": "case 4.10 (NEO2)",
    "case 4.11": "case 4.11",
    "case 4.11 (NEO2)": "case 4.11 (NEO2)",
    "case 4.12": "case 4.12",
    "case 4.12 (NEO2)": "case 4.12 (NEO2)",
    "case 4.13": "case 4.13",
    "case 4.13 (NEO2)": "case 4.13 (NEO2)",
    "case 4.14": "case 4.14",
    "case 4.14 (NEO2)": "case 4.14 (NEO2)",
    "case 4.15": "case 4.15",
    "case 4.15 (NEO2)": "case 4.15 (NEO2)",
    "case 4.16": "case 4.16",
    "case 4.16 (NEO2)": "case 4.16 (NEO2)",
    "case 4.17": "case 4.17",
    "case 4.17 (NEO2)": "case 4.17 (NEO2)",
    "case 4.18": "case 4.18",
    "case 4.18 (NEO2)": "case 4.18 (NEO2)",
    "02-01 case 1": "02-01 case 1",
    "02-40 case 1": "02-40 case 1",
    "02-01 case 2": "02-01 case 2",
    "02-40 case 2": "02-40 case 2",
    "02-01 case 3": "02-01 case 3",
    "02-40 case 3": "02-40 case 3",
    "02-01 case 4": "02-01 case 4",
    "02-40 case 4": "02-40 case 4",
    "02-01 case 5": "02-01 case 5",
    "02-40 case 5": "02-40 case 5",
    "02-01 case 6": "02-01 case 6",
    "02-40 case 6": "02-40 case 6",
    "02-01 case 7": "02-01 case 7",
    "02-40 case 7": "02-40 case 7",
    "02-01 case 8": "02-01 case 8",
    "02-40 case 8": "02-40 case 8",
    "02-01 case 9": "02-01 case 9",
    "02-40 case 9": "02-40 case 9",
    "02-01 case 10": "02-01 case 10",
    "02-40 case 10": "02-40 case 10",
    "02-01 case 11": "02-01 case 11",
    "02-40 case 11": "02-40 case 11",
    "02-01 case 12": "02-01 case 12",
    "02-40 case 12": "02-40 case 12",
    "02-01 case 13": "02-01 case 13",
    "02-40 case 13": "02-40 case 13",
    "02-01 case 14": "02-01 case 14",
    "02-40 case 14": "02-40 case 14",
    "02-01 case 15": "02-01 case 15",
    "02-40 case 15": "02-40 case 15",
    "02-01 case 16": "02-01 case 16",
    "02-40 case 16": "02-40 case 16",
    "02-01 case 17": "02-01 case 17",
    "02-40 case 17": "02-40 case 17",
    "02-01 case 18": "02-01 case 18",
    "02-40 case 18": "02-40 case 18",
    "05-01": "05-01",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-01 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? FF EE 1F 04 ?? 6A 82",
    "02-40 case 1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04 ?? 6A 82",
    "02-40 case 1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 ?? 6A 82",
    "02-01 case 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? FF EE 1F 04 ?? 60 00",
    "02-40 case 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04 ?? 60 00",
    "02-40 case 2 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 ?? 60 00",
    "02-01 case 3": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 3": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 4": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 4": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 5": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 6": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 6": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 7": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 7": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 8": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 00",
    "02-40 case 8": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? DF EF 76 00",
    "02-40 case 8 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 08 DF EE 02 04 ?? 93 00",
    "02-01 case 9": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 00",
    "02-40 case 9": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? DF EF 76 00",
    "02-40 case 9 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 08 DF EE 02 04 ?? 93 01",
    "02-01 case 10": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 00",
    "02-40 case 10": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? DF EF 76 00",
    "02-40 case 10 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 08 DF EE 02 04 ?? 93",
    "02-01 case 11": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 11": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 12": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 12": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 13": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 13": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 14": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 14": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 15": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-40 case 15": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 ?? DF ** 30 01 00",
    "02-01 case 16": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? FF EE 1F 04 ?? 90 01",
    "02-40 case 16": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04 ?? 90 01",
    "02-40 case 16 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EF 76 00",
    "02-40 case 16 (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 ?? 95 00",
    "02-01 case 17": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? FF EE 1F 04 ?? 95 32",
    "02-40 case 17": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04 ?? 95 32",
    "02-40 case 17 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 ?? 95 32",
    "02-01 case 18": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 ** FF EE 08 ?? FF EE 1F 04 ?? 98 17",
    "02-40 case 18": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04 ?? 98 17",
    "02-40 case 18 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04 ?? 98 17",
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
end_case = 0
idtech = 0
k = 0
msgcheck = 0
r = 0
start_case = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST004")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)

if result:
    log("--- Burst mode off ***** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 5000)
    pause(1000)

if result:
    message("The case tested SmartTap 2.1 -- Test Suite 4")
    start_case = 1
    end_case = 18

    for k in range(start_case, end_case + 1):
        log("Set config -- 4.%s =============================================================" % k)

        if readerType != "NEO2":
            send("case 4.%s" % k)

        if readerType == "NEO2":
            send("case 4.%s (NEO2)" % k)
        result = wait("04-00 resp 00", 5000)

        if result:
            pause(1000)
            idtech = 1

            if idtech == 1:
                message("Click OK --> tap mobile phone (Merchant APP w/ case 4.%s)" % k)
                log("--- 02-40 case 4.%s" % k)
                send("02-40 case %s" % k)

                if readerType != "NEO2":
                    if k == 8 or k == 9 or k == 10:
                        r = wait("02-40 case %s" % k, 4000)

                        if not r:
                            usercheck = yes_no("Reader had 2 beep sound/ LED 0 still steady ON? (user can re-tap phone)")

                            if usercheck == YES:
                                r = 1
                                send("05-01")
                                pause(1000)
                    else:
                        r = wait("02-40 case %s" % k, 8000)
                elif readerType == "NEO2":
                    if k == 1 or k == 2 or k == 8 or (k == 9) or (k == 10) or (k == 17) or (k == 18):
                        r = wait("02-40 case %s (NEO2)" % k, 4000)
                    elif k == 16:
                        r = wait("02-40 case %s (NEO2)" % k, 3000)

                        if not r:
                            r = wait("02-40 case %s (NEO2) 2" % k, 4000)
                    else:
                        r = wait("02-40 case %s" % k, 4000)

                if r == 1:
                    msgcheck = yes_no("Phone APP displayed msg:\r\n\r\nSmartTap Status: ERROR\r\nPayment Status: DEACTIVATED - Link loss\r\nValidation Status: Validation succeeded")

                    if msgcheck == NO:
                        r = 0
                        log("***** RX was Passed, but APP msg was Failed *****")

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

if not result:
    fail("Final result = FAILED")
summary()
