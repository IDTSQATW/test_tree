# EMA0302: converted from EMA0302.pts
# The commands and their timeouts are in EMA0302.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Get MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 05 DF DE 04 01 08",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 85 01 01 50 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 B7 1A B8 7F AC E6 E2 4A C3 20 46 B2 D2 5A 73 9F",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 75 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 28 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 4D 00 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 AA 00 00 30 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 23 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 52 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 75 00 01 40 E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 30 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 13 36 30 30 36 34 39 2A 2A 2A 2A 2A 2A 35 35 31 37 31 34 37 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 30 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 6B C0 1C 66 91 2B EB 34 3F D4 2F 6D 65 61 32 23",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 40 00 00 3B 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0C 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 47 00 00 42 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 F5 00 01 50 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 70 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 F6 1F BF 40 DA 13 1E 93 DE 69 61 8C 59 84 AA 75 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 34 35 34 37 35 37 2A 2A 2A 2A 2A 2A 30 30 30 30 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 26 00 00 00 00 DF EF 4D 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 C6 74 07 E1 E7 5A 26 0C 84 30 70 6F 77 B9 7A 45",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 85 01 01 50 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 B7 1A B8 7F AC E6 E2 4A C3 20 46 B2 D2 5A 73 9F",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 75 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 28 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 4D 00 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 AA 00 00 30 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 23 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 52 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 75 00 01 40 E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 30 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 13 36 30 30 36 34 39 2A 2A 2A 2A 2A 2A 35 35 31 37 31 34 37 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 30 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 6B C0 1C 66 91 2B EB 34 3F D4 2F 6D 65 61 32 23",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 40 00 00 3B 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0C 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 47 00 00 42 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 F5 00 01 50 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 70 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 F6 1F BF 40 DA 13 1E 93 DE 69 61 8C 59 84 AA 75 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 34 35 34 37 35 37 2A 2A 2A 2A 2A 2A 30 30 30 30 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 26 00 00 00 00 DF EF 4D 30 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 C6 74 07 E1 E7 5A 26 0C 84 30 70 6F 77 B9 7A 45",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EMA0302.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash (04-F0)": ("04 F0", 5000),
    "Expire date output_Masked": ("04 00 FF EE 1D 05 04 04 2A 0C 30", 5000),
    "PrePAN 00 04 2A 0C": ("04 00 FF EE 1D 04 00 04 2A 0C", 5000),
    "PrePAN 06 04 2A 0C": ("04 00 FF EE 1D 04 06 04 2A 0C", 5000),
    "PrePAN 07 04 2A 0C": ("04 00 FF EE 1D 04 07 04 2A 0C", 5000),
    "PosPAN 04 00 2A 0C": ("04 00 FF EE 1D 04 04 00 2A 0C", 5000),
    "PosPAN 04 04 2A 0C": ("04 00 FF EE 1D 04 04 04 2A 0C", 5000),
    "PosPAN 04 05 2A 0C": ("04 00 FF EE 1D 04 04 05 2A 0C", 5000),
    "MaskAscii 04 04 20 0C": ("04 00 FF EE 1D 04 04 04 20 0C", 5000),
    "MaskAscii 04 04 7E 0C": ("04 00 FF EE 1D 04 04 04 7E 0C", 5000),
    "MaskAscii 04 04 7F 0C": ("04 00 FF EE 1D 04 04 04 7F 0C", 5000),
    "MaskHex 04 04 2A 0A": ("04 00 FF EE 1D 04 04 04 2A 0A", 5000),
    "MaskHex 04 04 2A 0F": ("04 00 FF EE 1D 04 04 04 2A 0F", 5000),
    "MaskHex 04 04 2A 4B": ("04 00 FF EE 1D 04 04 04 2A 4B", 5000),
    "Set MSR Secure Parameters (C7-38)- 00": ("C7 38 DF DE 04 01 00", 5000),
    "Set MSR Secure Parameters (C7-38)- 01": ("C7 38 DF DE 04 01 01", 5000),
    "Set MSR Secure Parameters (C7-38)- 02": ("C7 38 DF DE 04 01 02", 5000),
    "Set MSR Secure Parameters (C7-38)- 03": ("C7 38 DF DE 04 01 03", 5000),
    "Set MSR Secure Parameters (C7-38)- 04": ("C7 38 DF DE 04 01 04", 5000),
    "Set MSR Secure Parameters (C7-38)- 05": ("C7 38 DF DE 04 01 05", 5000),
    "Set MSR Secure Parameters (C7-38)- 06": ("C7 38 DF DE 04 01 06", 5000),
    "Set MSR Secure Parameters (C7-38)- 07": ("C7 38 DF DE 04 01 07", 5000),
    "Set MSR Secure Parameters (C7-38)- 08": ("C7 38 DF DE 04 01 08", 10000),
    "Set MSR Secure Parameters (C7-38)- 09": ("C7 38 DF DE 04 01 09", 5000),
    "Set MSR Secure Parameters (C7-38)- 0A": ("C7 38 DF DE 04 01 0A", 5000),
    "Set MSR Secure Parameters (C7-38)- 0B": ("C7 38 DF DE 04 01 0B", 5000),
    "Set MSR Secure Parameters (C7-38)- 0C": ("C7 38 DF DE 04 01 0C", 5000),
    "Set MSR Secure Parameters (C7-38)- 0D": ("C7 38 DF DE 04 01 0D", 5000),
    "Set MSR Secure Parameters (C7-38)- 0E": ("C7 38 DF DE 04 01 0E", 5000),
    "Set MSR Secure Parameters (C7-38)- 0F": ("C7 38 DF DE 04 01 0F", 5000),
    "Get MSR Secure Parameters (C7-39)": ("C7 39 DF DE 04", 10000),
    "Set remote key injection timeout120 (C7-2D)": ("C7 2D 00 78", 5000),
    "Set remote key injection timeout3600 (C7-2D)": ("C7 2D 0E 10", 5000),
    "Set error time less than 119 (C7-2D)": ("C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "***** Check DUKPT Key *****": ("81 02", 5000),
    "Check DUKPT Keys (81-02)": ("81 02", 5000),
    "Check DUKPT Key (81-04) - 05": ("81 04 05", 5000),
    "Check DUKPT Key (81-04) - 06": ("81 04 06", 5000),
    "Check DUKPT Key (81-04) - 07": ("81 04 07", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A)": ("81 0A 06", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A) (2)": ("81 0A 05", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36) - 03": ("C7 36 03", 2000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "Auto Poll (01-01) (2)": ("01 01 00", 10000),
    "Burst Off (04-00) (2)": ("04 00 FF F7 01 00", 10000),
    "03-00------Get Transaction Result": ("03 00", 5000),
    "03-40------Get Transaction Result": ("03 40", 3000),
    "Burst AutoExit (04-00)": ("04 00 FF F7 01 02", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
Err0BCounter = 0
RxStatus = 0

def precondition():
    global result
    if result:
        log("Erase All Keys...")
        send("Erase All Key (83-00)")
        result = wait("Erase all key successfully", 2000)
        pause(200)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)")
        result = wait("Set encryption type successfully", 2000)
        pause(200)

    if result:
        log("Get DUKPT Key Encryption Type...")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("Check encryption - AES", 2000)
        pause(200)
    log("Loading DUKPT key...")
    send("Load Plaintext Key - command 1 (80-00)")
    result = wait("Load Plaintext Key successfully", 2000)
    pause(200)

    if result:
        send("Load Plaintext Key - command 2 (80-00)")
        result = wait("Load Plaintext Key successfully", 2000)
        pause(200)

    if result:
        send("Load Encrypted KPK (80-01)")
        result = wait("Load Plaintext Key successfully", 2000)
        pause(200)

    if result:
        send("Enter DUKPT Key (81-00)")
        result = wait("Load DUKPT Key successfully", 2000)
        pause(200)

    if result:
        send("Enable Data Encryption (C7-36) - 03")
        result = wait("Data Encryption enable", 2000)
        pause(200)


def POM():
    global result
    if result:
        log("Poll on Demand")
        send("Poll on Demand (01-01)")
        result = wait("Poll mode response", 10000)


def AUTOPOL():
    global result
    if result:
        log("Auto Poll")
        send("Auto Poll (01-01) (2)")
        result = wait("Poll mode response", 10000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0302")
Err0BCounter = 0
RxStatus = 0

if result:
    log("Set MSR Secure Parameters (C7-38)- 08 (Default)")
    send("Set MSR Secure Parameters (C7-38)- 08")
    result = wait("Set MSR Secure Parameters", 10000)

if result:
    log("Get MSR Secure Parameters (C7-39)")
    send("Get MSR Secure Parameters (C7-39)")
    result = wait("Get MSR Secure Parameters", 10000)

if result:
    log("Burst mode Off")
    send("Burst Off (04-00) (2)")
    result = wait("Burst mode response", 10000)

if result:
    log("Poll on Demand")
    send("Poll on Demand (01-01)")
    result = wait("Poll mode response", 10000)
POM()
precondition()
log("--- IDT")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - IDT", 10000)

if not RxStatus:
    log("IDT Std MSR card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- Discover")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - Discover", 10000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- JIS1")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - JIS I ", 10000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- JIS2")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - JIS II", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- AAMVA")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - AAMVA", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- Gift card")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - Gift card", 10000)

if not RxStatus:
    log("Gift card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- Real card (PAN=11)")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=11)", 10000)

if not RxStatus:
    log("Real card (PAN=11) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- Real card (PAN=12)")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=12)", 10000)

if not RxStatus:
    log("Real card (PAN=12) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- Real card (PAN=20)")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=20)", 10000)

if not RxStatus:
    log("Real card (PAN=20) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- ISO4909")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - ISO4909", 10000)

if not RxStatus:
    log("ISO4909 card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("---  IDT")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - IDT", 3000)

if not RxStatus:
    log("IDT card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- Discover")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - Discover", 3000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- JIS1")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - JIS I", 3000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- JIS2")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - JIS II", 3000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- AAMVA")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - AAMVA", 3000)

if not RxStatus:
    log("AAMVA card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- Gift card")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - Gift card", 3000)

if not RxStatus:
    log("Gift card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- Real card (PAN=11)")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=11)", 3000)

if not RxStatus:
    log("Real card (PAN=11) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- Real card (PAN=12)")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=12)", 3000)

if not RxStatus:
    log("Real card (PAN=12) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- Real card (PAN=20)")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=20)", 3000)

if not RxStatus:
    log("Real card (PAN=20) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- ISO4909")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - ISO4909", 3000)

if not RxStatus:
    log("ISO4909 card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)

if Err0BCounter:
    log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
