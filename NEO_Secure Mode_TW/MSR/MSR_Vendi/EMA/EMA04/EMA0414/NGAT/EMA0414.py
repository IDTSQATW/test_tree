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
    "Encrypted Output Data Parameter Default": ("04 00 FF EE 1D 04 04 04 2A 0C", 5000),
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
    "Dis-able Data Encryption (C7-36) - 00": ("C7 36 00", 5000),
    "Enable Data Encryption  (C7-36) - 01": ("C7 36 01", 5000),
    "Enable Data Encryption  (C7-36) - 02": ("C7 36 02", 5000),
    "Enable Data Encryption  (C7-36) - 03": ("C7 36 03", 2000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "03-00------Get Transaction Result": ("03 00", 5000),
    "03-40------Get Transaction Result": ("03 40", 10000),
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
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 0D 02 07 01 80 1F 44 28 00 B1 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 B4 02 AE 00 83 1F 4F 28 00 91 92 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AD 02 A7 00 86 1F 48 28 00 91 92 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 4D 19 79 DD 8B A6 19 6F 3D E5 D8 E0 3B 61 32 7E 83 A4 5C 5A ED 44 3F ED B5 BA CE D4 D6 75 C9 8D 11 1F 33 90 E5 AC 58 02 00 23 DB 9F E1 90 46 8E 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 85 02 7F 00 85 17 00 48 00 90 92 AD 3C 22 E2 C6 2F 85 92 BC 92 E0 02 49 84 BF 76 01 B7 56 66 82 79 1E 13 A9 8C E7 D5 80 D3 5E DB BE 08 75 39 E5 B4 56 B8 AF BC 64 19 0C 41 86 84 AB CA 43 D6 3C BB 07 34 CE E5 C2 2D 4E 01 1E AD 31 3D E0 85 16 26 87 CA 3B 0F 45 BD 6D BB 78 CC 22 53 BB 7F 5A 95 59 55 40 72 53 C1 06 B4 33 86 42 44 BF EC ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 95 02 8F 00 81 1F 30 23 00 91 92 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 0B E0 70 18 8B 57 3E 1A 9B FD D2 6A 2A 2D 21 52 27 B3 A8 C8 BB 41 E9 64 DA 9F EA C9 16 A2 E7 83 2E A3 DE 89 E9 68 29 23 87 39 4D D2 C3 FD 40 50 C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F6 02 F0 00 80 1F 3D 26 00 91 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 91 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 B1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 91 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 16 02 10 01 80 1F 4D 27 00 91 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 0D 02 07 01 80 1F 44 28 00 B1 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 B4 02 AE 00 83 1F 4F 28 00 91 92 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AD 02 A7 00 86 1F 48 28 00 91 92 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 4D 19 79 DD 8B A6 19 6F 3D E5 D8 E0 3B 61 32 7E 83 A4 5C 5A ED 44 3F ED B5 BA CE D4 D6 75 C9 8D 11 1F 33 90 E5 AC 58 02 00 23 DB 9F E1 90 46 8E 69 E4 C5 3F F7 53 B0 2E 12 21 1F 5E 75 13 6C 76 51 C4 63 62 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 85 02 7F 00 85 17 00 48 00 90 92 AD 3C 22 E2 C6 2F 85 92 BC 92 E0 02 49 84 BF 76 01 B7 56 66 82 79 1E 13 A9 8C E7 D5 80 D3 5E DB BE 08 75 39 E5 B4 56 B8 AF BC 64 19 0C 41 86 84 AB CA 43 D6 3C BB 07 34 CE E5 C2 2D 4E 01 1E AD 31 3D E0 85 16 26 87 CA 3B 0F 45 BD 6D BB 78 CC 22 53 BB 7F 5A 95 59 55 40 72 53 C1 06 B4 33 86 42 44 BF EC ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 95 02 8F 00 81 1F 30 23 00 91 92 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 0B E0 70 18 8B 57 3E 1A 9B FD D2 6A 2A 2D 21 52 27 B3 A8 C8 BB 41 E9 64 DA 9F EA C9 16 A2 E7 83 2E A3 DE 89 E9 68 29 23 87 39 4D D2 C3 FD 40 50 C6 43 6C 69 1F 94 5A A3 C8 0D A2 0E 46 A0 28 5F 0C BA 2A 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F6 02 F0 00 80 1F 3D 26 00 91 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 2A 2A 2A 2A 2A 2A 3F 2A E0 4D 8F BE B3 93 13 D2 2C 08 74 3D A8 CE 58 33 B7 78 FC 72 B7 25 08 0F 5E 8C 6F 1C 76 C8 39 DA 3C E5 1F E5 54 C5 F1 84 54 2D 58 6B 7B CC 70 A9 B7 5C 96 BE 0B 1F B9 A6 6A 5C 98 19 79 36 C9 F4 F3 5B 62 F8 16 11 B5 DE B1 1E 8B 5F 66 A1 3E 68 3E D5 52 15 E3 A7 46 0E 15 C4 20 92 B0 9C 85 3C 9C 8B B6 6E 9E B2 28 FE D6 F8 FA 04 D4 1A D6 E9 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 91 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 B1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 91 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 16 02 10 01 80 1F 4D 27 00 91 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "DFEF4C - Discover ": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D - Discover ": "DF EF 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 B7 1A B8 7F AC E6 E2 4A C3 20 46 B2 D2 5A 73 9F",
}

_extra = []   # data the reader sent on its own (button presses, card data), read with GetResponse
fail_log = []   # failed items, shown in the final summary
replies = []         # replies of the last command
watch = Stopwatch.StartNew()
check_point = []


def cat(*parts):
    return "".join(str(p) for p in parts)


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
RxStatus1 = 0
RxStatus2 = 0
RxStatus3 = 0
_miss = []      # WaitForSequence calls that did not get the expected data
_t0 = [0]       # time the last card command was sent


def note(*a):
    """DL.AddComment of a card title / swipe prompt: shown in blue for the operator"""

    for ln in cat(*a).replace("\r\n", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Blue", ln)


def card_fail(*a):
    """DL.AddComment inside "If RxStatus = 0": the card did not return the expected data"""
    txt = cat(*a).strip()
    DL.fails = DL.fails + 1
    fail_log.append(txt)
    DL.SetWindowText("Red", "***** FAIL ***** " + txt)


def _miss_add(seq, rxname, ok):
    if not ok:
        _miss.append(" ".join(seq.split()) + " -> [" + rxname + "]")
    return ok


def wfs(rxname, tmo, seq):
    """WaitForSequence(rxname, 1, tmo) on the reply of the command just sent"""
    return _miss_add(seq, rxname, wait(rxname, tmo))


def wfs_card(rxname, tmo, seq):
    """WaitForSequence(rxname, 1, tmo) after a command the reader answers when the card is
    swiped (a few seconds): the command was sent with the same limit; if the reply is not in
    the response slots, poll GetResponse for the rest of the limit."""
    left = int(tmo) - int(_now_ms() - _t0[0])

    if left < 0:
        left = 0
    return _miss_add(seq, rxname, wait_data(rxname, left))


def wfs_more(rxname, tmo, seq):
    """another WaitForSequence on the same card reply (Docklight waits up to tmo again)"""
    return _miss_add(seq, rxname, wait_data(rxname, tmo))


def wfs_data(rxname, ms):
    """WaitForSequence for data the reader sends on its own (Burst mode): poll GetResponse"""
    return _miss_add("(data sent by the reader)", rxname, wait_data(rxname, ms))


def report_miss():
    """before the verdict: list the WaitForSequence calls that failed"""

    if result and not errCnt:
        return

    for m in _miss:
        DL.SetWindowText("Orange", "Not received: " + m)

    if not fail_log and _miss:
        fail_log.append("Not received: " + _miss[-1])
def precondition():
    global result, RxStatus, RxStatus1, RxStatus2, RxStatus3, Err0BCounter

    if result:
        reset()
        log("Erase All Keys...")
        send("Erase All Key (83-00)", tmo=2000)
        result = wfs("Erase all key successfully", 2000, "Erase All Key (83-00)")
        pause(200)

    if result:
        reset()
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)", tmo=2000)
        result = wfs("Set encryption type successfully", 2000, "1-use AES to encrypt (C7-32)")
        pause(200)

    if result:
        reset()
        log("Get DUKPT Key Encryption Type...")
        send("Get account DUKPT encryption type (C7-33)", tmo=2000)
        result = wfs("Check encryption - AES", 2000, "Get account DUKPT encryption type (C7-33)")
        pause(200)
    log("Loading DUKPT key...")
    reset()
    send("Load Plaintext Key - command 1 (80-00)", tmo=2000)
    result = wfs("Load Plaintext Key successfully", 2000, "Load Plaintext Key - command 1 (80-00)")
    pause(200)

    if result:
        reset()
        send("Load Plaintext Key - command 2  (80-00)", tmo=2000)
        result = wfs("Load Plaintext Key successfully", 2000, "Load Plaintext Key - command 2  (80-00)")
        pause(200)

    if result:
        reset()
        send("Load Encrypted KPK (80-01)", tmo=2000)
        result = wfs("Load Plaintext Key successfully", 2000, "Load Encrypted KPK (80-01)")
        pause(200)

    if result:
        reset()
        send("Enter DUKPT Key (81-00)", tmo=2000)
        result = wfs("Load DUKPT Key successfully", 2000, "Enter DUKPT Key (81-00)")
        pause(200)

    if result:
        reset()
        send("Enable Data Encryption  (C7-36) - 03", tmo=2000)
        result = wfs("Data Encryption enable", 2000, "Enable Data Encryption  (C7-36) - 03")
        pause(200)


def POM():
    global result, RxStatus, RxStatus1, RxStatus2, RxStatus3, Err0BCounter

    if result:
        reset()
        log("Poll on Demand")
        send("Poll on Demand (01-01)", tmo=10000)
        result = wfs("Poll mode response", 10000, "Poll on Demand (01-01)")


def AUTOPOL():
    global result, RxStatus, RxStatus1, RxStatus2, RxStatus3, Err0BCounter

    if result:
        reset()
        log("Auto Poll")
        send("Auto Poll (01-01)", tmo=10000)
        result = wfs("Poll mode response", 10000, "Auto Poll (01-01)")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0414")

try:
    Err0BCounter = 0
    RxStatus = 0

    if result:
        reset()
        log("Set MSR Secure Parameters (C7-38)- 0E")
        send("Set MSR Secure Parameters (C7-38)- 0E", tmo=10000)
        result = wfs("Set MSR Secure Parameters", 10000, "Set MSR Secure Parameters (C7-38)- 0E")

    if result:
        reset()
        log("Get MSR Secure Parameters (C7-39)")
        send("Get MSR Secure Parameters (C7-39)", tmo=10000)
        result = wfs("Get MSR Secure Parameters", 10000, "Get MSR Secure Parameters (C7-39)")

    if result:
        reset()
        log("Burst mode OFF")
        send("Burst Off (04-00)", tmo=10000)
        result = wfs("Burst mode response", 10000, "Burst Off (04-00)")

    if result:
        reset()
        log("Poll on Demand")
        send("Poll on Demand (01-01)", tmo=10000)
        result = wfs("Poll mode response", 10000, "Poll on Demand (01-01)")
    # Poll on Demand + Burst mode Off
    POM()
    precondition()
    reset()
    note("\r\n\r\n--- IDT")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - IDT", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("IDT Std MSR card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- Discover")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus1 = wfs_card("Activate transaction response - Discover", 10000, "Activate Transaction (02-40) - 9F02")
    RxStatus2 = wfs_more("DFEF4C - Discover", 10000, "Activate Transaction (02-40) - 9F02")
    RxStatus3 = wfs_more("DFEF4D - Discover", 10000, "Activate Transaction (02-40) - 9F02")

    if RxStatus1 == 1 and RxStatus2 == 1 and RxStatus3 == 1:
        result = 1

        if not RxStatus1:
            card_fail("Discover card does not return expected data")
            Err0BCounter = Err0BCounter + 1

        if not RxStatus2:
            card_fail("Tag DFEF4C : Error")
            Err0BCounter = Err0BCounter + 1

        if not RxStatus3:
            card_fail("Tag DFEF4D : Error")
            Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- JIS1")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - JIS I ", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("JIS I card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- JIS2")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - JIS II", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("JIS II card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- AAMVA")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - AAMVA", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("JIS II card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- Gift card")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Gift card", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Gift card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- Real card (PAN=11)")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Real card (PAN=11)", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Real card (PAN=11) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- Real card (PAN=12)")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Real card (PAN=12)", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Real card (PAN=12) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- Real card (PAN=20)")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Real card (PAN=20)", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Real card (PAN=20) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    precondition()
    reset()
    note("\r\n\r\n--- ISO4909")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - ISO4909", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("ISO4909 card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    # Auto poll + Burst mode OFF
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n---  IDT")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - IDT", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("IDT card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Discover")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=10000)
    RxStatus1 = wfs("get transaction result response - Discover", 10000, "03-40------Get Transaction Result")
    RxStatus2 = wfs("DFEF4C - Discover", 10000, "03-40------Get Transaction Result")
    RxStatus3 = wfs("DFEF4D - Discover", 10000, "03-40------Get Transaction Result")

    if RxStatus1 == 1 and RxStatus2 == 1 and RxStatus3 == 1:
        result = 1

        if not RxStatus1:
            card_fail("Discover card does not return expected data")
            Err0BCounter = Err0BCounter + 1

        if not RxStatus2:
            card_fail("Tag DFEF4C : Error")
            Err0BCounter = Err0BCounter + 1

        if not RxStatus3:
            card_fail("Tag DFEF4D : Error")
            Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- JIS1")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - JIS I", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("JIS I card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- JIS2")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - JIS II", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("JIS II card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- AAMVA")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - AAMVA", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("AAMVA card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Gift card")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - Gift card", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("Gift card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Real card (PAN=11)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - Real card (PAN=11)", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("Real card (PAN=11) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Real card (PAN=12)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - Real card (PAN=12)", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("Real card (PAN=12) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Real card (PAN=20)")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - Real card (PAN=20)", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("Real card (PAN=20) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- ISO4909")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - ISO4909", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("ISO4909 card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(500)

    if Err0BCounter:
        log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
        result = 0
    note("---------- END OF TEST ----------\r\n")
    report_miss()
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    fail_log.append("Script error: " + str(e))
summary()
