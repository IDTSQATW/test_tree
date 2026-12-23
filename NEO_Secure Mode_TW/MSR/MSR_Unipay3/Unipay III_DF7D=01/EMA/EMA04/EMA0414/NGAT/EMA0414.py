# EMA0414: converted from EMA0414.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> (command, timeout ms), the same as in EMA0414.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version  Protocol 2 (29-00) ": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash  (04-F0)": ("04 F0", 5000),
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
    "Set MSR Secure Parameters (C7-38)- 08": ("C7 38 DF DE 04 01 08", 5000),
    "Set MSR Secure Parameters (C7-38)- 09": ("C7 38 DF DE 04 01 09", 5000),
    "Set MSR Secure Parameters (C7-38)- 0A": ("C7 38 DF DE 04 01 0A", 5000),
    "Set MSR Secure Parameters (C7-38)- 0B": ("C7 38 DF DE 04 01 0B", 5000),
    "Set MSR Secure Parameters (C7-38)- 0C": ("C7 38 DF DE 04 01 0C", 5000),
    "Set MSR Secure Parameters (C7-38)- 0D": ("C7 38 DF DE 04 01 0D", 5000),
    "Set MSR Secure Parameters (C7-38)- 0E": ("C7 38 DF DE 04 01 0E", 10000),
    "Set MSR Secure Parameters (C7-38)- 0F": ("C7 38 DF DE 04 01 0F", 5000),
    "Get MSR Secure Parameters (C7-39)": ("C7 39 DF DE 04", 10000),
    "Set remote key injection timeout120 (C7-2D)": ("C7 2D 00 78", 5000),
    "Set remote key injection timeout3600 (C7-2D)": ("C7 2D 0E 10", 5000),
    "Set error time less than 119  (C7-2D)": ("C7 2D 00 77", 5000),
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
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2  (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption  (C7-36)": ("C7 36 03", 2000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "03-00------Get Transaction Result": ("03 00", 5000),
    "03-40------Get Transaction Result": ("03 40", 3000),
    "Burst AutoExit (04-00)": ("04 00 FF F7 01 02", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Get MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 05 DF DE 04 01 0E ?? ??",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 0D 02 07 01 80 1F 44 28 00 B1 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 38 02 32 01 83 3F 4F 28 6B 91 B6 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C 0A AB FB DB 2E 21 95 C2 9E B9 8F 7E 4F FB 12 4A CB D3 FD 62 8D CE 7C 04 C2 BF 78 4B 0B E2 E0 8D BA 22 6F 6F A1 9B 0D F5 DA 0D EF 8C 07 D6 4B 41 D9 0C 15 0C BB 80 73 FB 4C C5 B3 C5 E5 E0 D5 34 08 1E 8B AD F9 4E B9 12 2E 25 30 32 CA FA 6D F4 61 B5 A4 0A 82 7E 52 31 37 80 F6 0C D7 1A A7 7C EC B1 97 C4 E4 D0 01 29 B1 38 D4 AE EB DC DD 9E B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 68 88 61 C1 57 C1 CE 2E 0F 72 CE 0F 3B B5 98 A6 14 EA AB B1 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AD 02 A7 00 86 1F 48 28 00 91 92 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 4D 19 79 DD 8B A6 19 6F 3D E5 D8 E0 3B 61 32 7E 83 A4 5C 5A ED 44 3F ED B5 BA CE D4 D6 75 C9 8D 11 1F 33 90 E5 AC 58 02 00 23 DB 9F E1 90 46 8E 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 85 02 7F 00 85 17 00 48 00 90 92 3F F9 17 5A E5 EF 77 68 F7 65 70 01 5D CA 90 10 4E A7 A1 66 47 C7 C2 10 48 8E FB 08 6A 93 AC BB 85 5D CB 36 96 18 37 95 7F CB 43 D3 9F 26 FB DA 5A 07 AB 38 66 A0 27 37 FE 4F 03 06 9E 66 7F DF FA C5 6B B7 64 F0 A7 4F 5C AC 58 CC F5 9E 94 60 24 58 0F 0D C0 E6 79 5C 99 D3 47 72 24 57 F8 A2 FF D6 9D 95 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 09 02 03 01 81 3F 30 23 52 91 B6 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 0B E0 70 18 8B 57 3E 1A 9B FD D2 6A 2A 2D 21 52 27 B3 A8 C8 BB 41 E9 64 DA 9F EA C9 16 A2 E7 83 2E A3 DE 89 E9 68 29 23 87 39 4D D2 C3 FD 40 50 3E 4E D1 1E AC AD F6 C6 BE CD 7A 9F 62 F6 96 51 AF 78 95 A0 F6 F7 EA E6 F8 81 F0 D6 DC AC 6E 18 61 78 6D 9E FB 22 3D 09 A1 A3 F5 4C FF 62 70 E8 ED 9E DF 0D E5 84 89 DD 10 4B 7B 80 80 65 25 FD D4 A2 C3 28 4A F3 57 8C F3 96 FD EE D5 F0 E0 9B D3 93 E0 16 36 58 F7 20 2C 39 A0 B4 EF 1F 89 9B C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 75 FB D7 D6 27 36 86 DB 32 A4 A8 43 8A 9C 51 49 A5 0D D1 86 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F6 02 F0 00 80 1F 3D 26 00 91 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 B1 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 B1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 B1 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 9A 02 94 01 80 3F 4D 27 69 91 BF 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 F6 1F BF 40 DA 13 1E 93 DE 69 61 8C 59 84 AA 75 BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C 75 B7 AD 34 1D 23 80 EC 5A 2A F0 4A 2E 9E 8D 84 56 D2 8E C1 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 0D 02 07 01 80 1F 44 28 00 B1 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 38 02 32 01 83 3F 4F 28 6B 91 B6 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C 0A AB FB DB 2E 21 95 C2 9E B9 8F 7E 4F FB 12 4A CB D3 FD 62 8D CE 7C 04 C2 BF 78 4B 0B E2 E0 8D BA 22 6F 6F A1 9B 0D F5 DA 0D EF 8C 07 D6 4B 41 D9 0C 15 0C BB 80 73 FB 4C C5 B3 C5 E5 E0 D5 34 08 1E 8B AD F9 4E B9 12 2E 25 30 32 CA FA 6D F4 61 B5 A4 0A 82 7E 52 31 37 80 F6 0C D7 1A A7 7C EC B1 97 C4 E4 D0 01 29 B1 38 D4 AE EB DC DD 9E B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 68 88 61 C1 57 C1 CE 2E 0F 72 CE 0F 3B B5 98 A6 14 EA AB B1 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AD 02 A7 00 86 1F 48 28 00 91 92 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 4D 19 79 DD 8B A6 19 6F 3D E5 D8 E0 3B 61 32 7E 83 A4 5C 5A ED 44 3F ED B5 BA CE D4 D6 75 C9 8D 11 1F 33 90 E5 AC 58 02 00 23 DB 9F E1 90 46 8E 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 85 02 7F 00 85 17 00 48 00 90 92 3F F9 17 5A E5 EF 77 68 F7 65 70 01 5D CA 90 10 4E A7 A1 66 47 C7 C2 10 48 8E FB 08 6A 93 AC BB 85 5D CB 36 96 18 37 95 7F CB 43 D3 9F 26 FB DA 5A 07 AB 38 66 A0 27 37 FE 4F 03 06 9E 66 7F DF FA C5 6B B7 64 F0 A7 4F 5C AC 58 CC F5 9E 94 60 24 58 0F 0D C0 E6 79 5C 99 D3 47 72 24 57 F8 A2 FF D6 9D 95 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 09 02 03 01 81 3F 30 23 52 91 B6 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 0B E0 70 18 8B 57 3E 1A 9B FD D2 6A 2A 2D 21 52 27 B3 A8 C8 BB 41 E9 64 DA 9F EA C9 16 A2 E7 83 2E A3 DE 89 E9 68 29 23 87 39 4D D2 C3 FD 40 50 3E 4E D1 1E AC AD F6 C6 BE CD 7A 9F 62 F6 96 51 AF 78 95 A0 F6 F7 EA E6 F8 81 F0 D6 DC AC 6E 18 61 78 6D 9E FB 22 3D 09 A1 A3 F5 4C FF 62 70 E8 ED 9E DF 0D E5 84 89 DD 10 4B 7B 80 80 65 25 FD D4 A2 C3 28 4A F3 57 8C F3 96 FD EE D5 F0 E0 9B D3 93 E0 16 36 58 F7 20 2C 39 A0 B4 EF 1F 89 9B C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 75 FB D7 D6 27 36 86 DB 32 A4 A8 43 8A 9C 51 49 A5 0D D1 86 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F6 02 F0 00 80 1F 3D 26 00 91 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 B1 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 B1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 B1 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 9A 02 94 01 80 3F 4D 27 69 91 BF 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 3D EE CE 41 E1 14 EB 05 D4 74 74 78 40 5D 5E 6C 68 A8 32 3C DA 36 3A AA FD E9 9C C6 05 E6 EE 5F 02 5F 97 88 ED 92 38 AB CF 17 97 F2 FE FD 8F 9E F8 18 25 4F 07 55 CD EA D1 6B BC 0D FB 95 71 E2 15 A6 4C E5 2D E1 3A ED 76 E7 6E C9 03 20 9B D3 3A FE FC F8 D8 6D 7F 0F EB CB A1 86 64 55 29 E2 F6 1F BF 40 DA 13 1E 93 DE 69 61 8C 59 84 AA 75 BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C 75 B7 AD 34 1D 23 80 EC 5A 2A F0 4A 2E 9E 8D 84 56 D2 8E C1 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 CA ?? ??",
}

_extra = []   # data the reader sent on its own (button presses, card data), read with GetResponse
fail_log = []   # failed items, shown in the final summary
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    elif DL.fails > 0:
        DL.SetWindowText("Red", "Result = FAILED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        text = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
        if fail_log:
            text += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
        DL.setText("RED", text)
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def _now_ms():
    return watch.Elapsed.TotalMilliseconds


def _reconnect():
    # Close and reopen the reader connection after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def send(name, tmo=None):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because DL.SendCommand failed on the real reader ("Object reference not set ...").
    del replies[:]
    key = find(name, COMMANDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    body, timeout = COMMANDS[key]
    if tmo is not None:
        timeout = max(tmo, 1000)
    received = False
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", body, timeout, 1)
            received = len(read_replies()) > 0
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + key + "]: " + str(e))
            if attempt == 0:
                _reconnect()
            else:
                warn("[" + key + "] could not be sent after reconnecting")
    if received:
        replies.extend(read_replies())
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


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
    if hits and DL.Check_RXResponse(hits[0], pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def wait_data(name, ms=10000):
    # Wait for data that the reader sends on its own (card data, buttons ...):
    # look in the last replies first, then poll GetResponse until ms is over.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    start = _now_ms()
    while True:
        received = replies + _extra
        if [r for r in received if matches(r, RX[key])] or matches(" ".join(received), RX[key]):
            DL.SetWindowText("Green", "[" + key + "] received")
            return 1
        if _now_ms() - start >= ms:
            break
        try:
            reply = DL.GetResponse()
        except Exception:
            reply = None
        if reply is not None and str(reply).strip() != "":
            _extra.append(" ".join(str(reply).upper().split()))
            continue
        time.sleep(0.2)
    DL.SetWindowText("Orange", "[" + key + "] not received in " + str(int(ms) // 1000) + " s")
    return 0


def reset():
    # Forget the data that the reader sent before
    del _extra[:]


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


def read_replies():
    # Read all reply slots of NGAT. A late reply can be in slot 1 while slot 0 is empty.
    found = []
    for i in range(10):
        try:
            reply = DL.Get_RXResponse(i)
        except Exception:
            break
        found.append(" ".join(str(reply or "").upper().split()))
    while found and found[-1] == "":
        found.pop()
    return found


result = 1
errCnt = 0
Err0BCounter = 0
RxStatus = 0
CARDS = ["IDT", "Discover", "JIS I", "JIS II", "AAMVA", "Gift card",
         "Real card (PAN=11)", "Real card (PAN=12)", "Real card (PAN=20)", "ISO4909"]
PRE_PAUSE = 200     # dl.pause after each precondition command in EMA0414.pts


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL")
    DL.SetWindowText("Red", "***** FAIL ***** " + item)


def card_fail(phase, card):
    global Err0BCounter
    DL.fails = DL.fails + 1
    fail_log.append("[" + phase + "] " + card + " card did not return the expected data")
    DL.SetWindowText("Red", "***** FAIL ***** " + card + " card does not return expected data")
    Err0BCounter = Err0BCounter + 1


def setup_step(seq, rxname, tmo, title=None, after=0, check=True, note=None):
    """If result <> 0: ResetReceiveCounter, SendSequence, result = WaitForSequence(rxname, 1, tmo)"""
    global result

    if check and not result:
        return
    reset()

    if title:
        DL.SetWindowText("Blue", title)

    if note:
        log(note)
    send(seq, tmo=tmo)
    result = wait(rxname, tmo)

    if not result:
        setup_fail(seq + " -> [" + rxname + "]")

    if after:
        pause(after)


def precondition():
    setup_step("Erase All Key (83-00)", "Erase all key successfully", 2000, after=PRE_PAUSE, note="Erase All Keys...")
    setup_step("1-use AES to encrypt (C7-32)", "Set encryption type successfully", 2000, after=PRE_PAUSE, note="Set DUKPT Key Encryption Type...")
    setup_step("Get account DUKPT encryption type (C7-33)", "Check encryption - AES", 2000, after=PRE_PAUSE, note="Get DUKPT Key Encryption Type...")
    log("Loading DUKPT key...")
    # the .pts sends the first Load Plaintext Key command without checking result
    setup_step("Load Plaintext Key - command 1 (80-00)", "Load Plaintext Key successfully", 2000, after=PRE_PAUSE, check=False)
    setup_step("Load Plaintext Key - command 2  (80-00)", "Load Plaintext Key successfully", 2000, after=PRE_PAUSE)
    setup_step("Load Encrypted KPK (80-01)", "Load Plaintext Key successfully", 2000, after=PRE_PAUSE)
    setup_step("Enter DUKPT Key (81-00)", "Load DUKPT Key successfully", 2000, after=PRE_PAUSE)
    setup_step("Enable Data Encryption  (C7-36)", "Data Encryption enable", 2000, after=PRE_PAUSE)


def POM():
    setup_step("Poll on Demand (01-01)", "Poll mode response", 10000, "Poll on Demand")


def AUTOPOL():
    setup_step("Auto Poll (01-01)", "Poll mode response", 10000, "Auto Poll")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0414")

try:
    setup_step("Set MSR Secure Parameters (C7-38)- 0E", "Set MSR Secure Parameters", 10000, "Set MSR Secure Parameters (C7-38)- 0E")
    setup_step("Get MSR Secure Parameters (C7-39)", "Get MSR Secure Parameters", 10000, "Get MSR Secure Parameters (C7-39)")
    setup_step("Burst Off (04-00)", "Burst mode response", 10000, "Burst mode OFF")
    setup_step("Poll on Demand (01-01)", "Poll mode response", 10000, "Poll on Demand")

    # ---- i = 1: Poll on Demand + Burst mode OFF, Activate Transaction (02-40) for each card
    DL.SetWindowText("Blue", "==== Poll on Demand + Burst mode OFF: Activate Transaction (02-40) ====")
    POM()

    for card in CARDS:
        precondition()
        reset()
        log("--- %s" % card)
        DL.SetWindowText("Blue", "Swipe the " + card + " card now (10 s)")
        # The reply comes when the card is swiped (a few seconds): wait for it as a normal
        # response (10 s, the Docklight limit); if it is not in the response slots, poll
        # GetResponse for the rest of the 10 s.
        t0 = _now_ms()
        send("Activate Transaction (02-40) - 9F02", tmo=10000)
        left = 10000 - int(_now_ms() - t0)

        if left < 0:
            left = 0
        RxStatus = wait_data("Activate transaction response - " + card, left)

        if not RxStatus:
            card_fail("Activate Transaction (02-40)", card)
        pause(200)

    # ---- i = 2: Auto Poll + Burst mode OFF, Get Transaction Result (03-40) 4 s after the prompt
    DL.SetWindowText("Blue", "==== Auto Poll + Burst mode OFF: Get Transaction Result (03-40) ====")
    AUTOPOL()

    for card in CARDS:
        precondition()
        reset()
        log("---  %s" % card)
        DL.SetWindowText("Blue", "Swipe the " + card + " card now (03-40 is sent in 4 s)")
        pause(4000)
        send("03-40------Get Transaction Result", tmo=3000)
        RxStatus = wait("get transaction result response - " + card, 3000)

        if not RxStatus:
            card_fail("Get Transaction Result (03-40)", card)
        pause(200)

    if Err0BCounter:
        log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
        result = 0

    log("---------- END OF TEST ----------")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    fail_log.append("Script error: " + str(e))
summary()
