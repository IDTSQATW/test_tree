# EMA0507: converted from EMA0507.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> (command, timeout ms), the same as in EMA0507.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version  Protocol 2 (29-00) ": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash  (04-F0)": ("04 F0", 5000),
    "Encrypted Output Data Parameter Default": ("04 00 FF EE 1D 05 04 04 2A 0C 31", 5000),
    "PrePAN1PosPAN1MaskAscii4FMaskHex0D": ("04 00 FF EE 1D 05 01 01 4F 0D 31", 5000),
    "PrePAN 00 04 2A 0C 31": ("04 00 FF EE 1D 05 00 04 2A 0C 31", 5000),
    "PrePAN 02 04 2A 0C 31": ("04 00 FF EE 1D 05 02 04 2A 0C 31", 5000),
    "PrePAN 06 04 2A 0C 31": ("04 00 FF EE 1D 05 06 04 2A 0C 31", 5000),
    "PrePAN 07 04 2A 0C 31": ("04 00 FF EE 1D 05 07 04 2A 0C 31", 5000),
    "PosPAN 04 00 2A 0C 31": ("04 00 FF EE 1D 05 04 00 2A 0C 31", 5000),
    "PosPAN 04 02 2A 0C 31": ("04 00 FF EE 1D 05 04 02 2A 0C 31", 5000),
    "PosPAN 04 04 2A 0C 31": ("04 00 FF EE 1D 05 04 04 2A 0C 31", 5000),
    "PosPAN 04 05 2A 0C 31": ("04 00 FF EE 1D 05 04 05 2A 0C 31", 5000),
    "MaskAscii 04 04 20 0C 31": ("04 00 FF EE 1D 05 04 04 20 0C 31", 10000),
    "MaskAscii 04 04 7E 0C 31": ("04 00 FF EE 1D 05 04 04 7E 0C 31", 5000),
    "MaskAscii 04 04 7F 0C 31": ("04 00 FF EE 1D 05 04 04 7F 0C 31", 5000),
    "MaskHex 04 04 2A 0A 31": ("04 00 FF EE 1D 05 04 04 2A 0A 31", 5000),
    "MaskHex 04 04 2A 0F 31": ("04 00 FF EE 1D 05 04 04 2A 0F 31", 5000),
    "MaskHex 04 04 2A 4B 31": ("04 00 FF EE 1D 05 04 04 2A 4B 31", 5000),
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
    "Get MSR Secure Parameters (C7-39)": ("C7 39 DF DE 04", 5000),
    "Set remote key injection timeout120 (C7-2D)": ("C7 2D 00 78", 5000),
    "Set remote key injection timeout3600 (C7-2D)": ("C7 2D 0E 10", 5000),
    "Set error time less than 119  (C7-2D)": ("C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 10000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 10000),
    "Erase All Key (83-00)": ("83 00", 10000),
    "***** Check DUKPT Key *****": ("81 02", 5000),
    "Check DUKPT Key  Type (81-02)": ("81 02", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 10000),
    "Load Plaintext Key - command 2  (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 10000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 10000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 10000),
    "Enable Data Encryption  (C7-36)": ("C7 36 03", 10000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "03-00------Get Transaction Result": ("03 00", 5000),
    "03-40------Get Transaction Result": ("03 40", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Set MSR Secure Parameters (C7-38) Default successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set Encrypted Output Data Parameter - Incorrect": "56 69 56 4F 74 65 63 68 32 00 04 05 00 00 45 E6",
    "GET Encrypted Output Data Parameter - 04 04 2A 0C 31": "FF EE 1D 05 04 04 2A 0C 31",
    "GET Encrypted Output Data Parameter - 01 01 4F 0D 31": "FF EE 1D 05 01 01 4F 0D 31",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 ?? ??",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Burst mode response - Encrypt ON": "56 69 56 4F 74 65 63 68 32 00 04 0B 00 00 5E E7",
    "Activate transaction response - Discover (FFEE1D=04 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=00 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=02 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=06 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 00 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 02 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 04 20 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 20 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 3B 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 3D 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 04 7E 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F1 02 EB 00 83 1F 4F 28 00 92 9B 3B 32 31 32 31 32 31 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 31 32 31 32 3F 30 FD 3C 22 B8 2C 4E 86 67 DF C1 94 6D AB 96 0F A7 CC 13 3E 4A 0A 69 DF C8 66 86 BC E9 76 33 27 86 3A E4 A7 89 A3 0C 15 D6 1A 86 B0 95 C0 D6 AF 17 72 F5 7E 00 D5 83 6A 68 51 FA 16 42 71 A1 3B 70 41 8D 6F D1 07 1E 57 90 4F 0C B3 02 EE 8B 23 C8 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
    "get transaction result response - Discover (FFEE1D=04 04 2A 0C 31)": "02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=00 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=02 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=06 04 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 00 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 02 2A 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 04 20 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 20 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 3B 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 3D 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 04 7E 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 81 F1 02 EB 00 83 1F 4F 28 00 92 9B 3B 32 31 32 31 32 31 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 31 32 31 32 3F 30 FD 3C 22 B8 2C 4E 86 67 DF C1 94 6D AB 96 0F A7 CC 13 3E 4A 0A 69 DF C8 66 86 BC E9 76 33 27 86 3A E4 A7 89 A3 0C 15 D6 1A 86 B0 95 C0 D6 AF 17 72 F5 7E 00 D5 83 6A 68 51 FA 16 42 71 A1 3B 70 41 8D 6F D1 07 1E 57 90 4F 0C B3 02 EE 8B 23 C8 CE 2E 41 6A A3 D1 24 D8 10 7C 70 9C A7 EF 78 02 CF 85 F1 E3 F6 4B D4 E3 2B 90 B6 CC A4 3A 26 50 F7 FE 71 E4 6B 42 95 67 4A 3E E2 93 32 32 80 1C 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA ?? ??",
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


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL")
    DL.SetWindowText("Red", "***** FAIL ***** " + item)


def card_fail(msg):
    """DL.AddComment msg: Err0BCounter = Err0BCounter + 1"""
    global Err0BCounter
    DL.fails = DL.fails + 1
    fail_log.append(msg)
    DL.SetWindowText("Red", "***** FAIL ***** " + msg)
    Err0BCounter = Err0BCounter + 1


def prompt(*a):
    """DL.AddComment of a step / card name: shown in blue for the operator"""
    txt = cat(*a)

    for ln in txt.replace("\r\n", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Blue", ln)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0507")

try:

    def precondition():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        prompt("\r\n\r\n--- Erase all Key")
        send("Erase All Key (83-00)", tmo=10000)
        result = wait("Erase all key successfully", 10000)

        if not result:
            setup_fail("Erase All Key (83-00) -> [Erase all key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Encryption type = AES ")
        send("1-use AES to encrypt (C7-32)", tmo=10000)
        result = wait("Set encryption type successfully", 10000)

        if not result:
            setup_fail("1-use AES to encrypt (C7-32) -> [Set encryption type successfully]")
        pause(500)
        prompt("\r\n\r\n--- Check encryption")
        send("Get account DUKPT encryption type (C7-33)", tmo=10000)
        result = wait("Check encryption - AES", 10000)

        if not result:
            setup_fail("Get account DUKPT encryption type (C7-33) -> [Check encryption - AES]")
        pause(500)
        prompt("\r\n\r\n--- Load Plaintext Key - command 1 (80-00)")
        send("Load Plaintext Key - command 1 (80-00)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 10000)

        if not result:
            setup_fail("Load Plaintext Key - command 1 (80-00) -> [Load Plaintext Key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Load Plaintext Key - command 2  (80-00)")
        send("Load Plaintext Key - command 2  (80-00)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 10000)

        if not result:
            setup_fail("Load Plaintext Key - command 2 (80-00) -> [Load Plaintext Key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Load Encrypted KPK (80-01)")
        send("Load Encrypted KPK (80-01)", tmo=10000)
        result = wait("Load Plaintext Key successfully", 10000)

        if not result:
            setup_fail("Load Encrypted KPK (80-01) -> [Load Plaintext Key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Enter DUKPT Key (81-00)")
        send("Enter DUKPT Key (81-00)", tmo=10000)
        result = wait("Load DUKPT Key successfully", 10000)

        if not result:
            setup_fail("Enter DUKPT Key (81-00) -> [Load DUKPT Key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption  (C7-36)", tmo=10000)
        result = wait("Data Encryption enable", 10000)

        if not result:
            setup_fail("Enable Data Encryption (C7-36) -> [Data Encryption enable]")
        pause(300)
        prompt("\r\n--- Set MSR Secure Parameters (C7-38)- 08 (Default)")
        send("Set MSR Secure Parameters (C7-38)- 08", tmo=10000)
        result = wait("Set MSR Secure Parameters (C7-38) Default successfully", 10000)

        if not result:
            setup_fail("Set MSR Secure Parameters (C7-38)- 08 -> [Set MSR Secure Parameters (C7-38) Default successfully]")
        pause(300)


    def POM():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        log("1. Poll on Demand")
        send("Poll on Demand (01-01)", tmo=10000)
        result = wait("Poll mode response", 10000)

        if not result:
            setup_fail("Poll on Demand (01-01) -> [Poll mode response]")
        pause(300)
        log("2. Burst OFF")
        send("Burst Off (04-00)", tmo=10000)
        result = wait("Burst mode response", 10000)

        if not result:
            setup_fail("Burst Off (04-00) -> [Burst mode response]")
        pause(300)


    def ATP():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        log("1. Auto poll")
        send("Auto Poll (01-01)", tmo=10000)
        result = wait("Poll mode response", 10000)

        if not result:
            setup_fail("Auto Poll (01-01) -> [Poll mode response]")
        pause(300)
        log("2. Burst OFF")
        send("Burst Off (04-00)", tmo=10000)
        result = wait("Burst mode response", 10000)

        if not result:
            setup_fail("Burst Off (04-00) -> [Burst mode response]")
        pause(300)

    prompt("\r\n--- Tag FFEE1D = 04 04 20 0C 31")

    if result:
        reset()
        send("MaskAscii 04 04 20 0C 31", tmo=10000)
        result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)

        if not result:
            setup_fail("MaskAscii 04 04 20 0C 31 -> [Set Encrypted Output Data Parameter (Default) successfully]")

    if result:
        reset()
        send("Poll on Demand (01-01)", tmo=10000)
        result = wait("Poll mode response", 10000)

        if not result:
            setup_fail("Poll on Demand (01-01) -> [Poll mode response]")

    if result:
        reset()
        log("***Poll on Demand + Activate Transaction***")

    if result:
        precondition()

    if result:
        POM()

    if result:
        reset()
        log("3. Activate Transaction")
        # (swipe prompt shown before the send: SendIOCommand blocks until the card is swiped)
        prompt("\r\n\r\n4. Please swipe Discover Card")
        t0 = _now_ms()
        send("Activate Transaction (02-40) - 9F02", tmo=10000)
        result = wait_data("Activate transaction response - Discover (FFEE1D=04 04 20 0C 31)", max(0, 10000 - int(_now_ms() - t0)))

        if not result:
            setup_fail("Activate Transaction (02-40) - 9F02 -> [Activate transaction response - Discover (FFEE1D=04 04 20 0C 31)]")
        pause(200)

    if result:
        precondition()

    if result:
        POM()

    if result:
        reset()
        log("3. Activate Transaction")
        # (swipe prompt shown before the send: SendIOCommand blocks until the card is swiped)
        prompt("\r\n\r\n4. Please swipe IDT Std MSR Card")
        t0 = _now_ms()
        send("Activate Transaction (02-40) - 9F02", tmo=10000)
        result = wait_data("Activate transaction response - IDT", max(0, 10000 - int(_now_ms() - t0)))

        if not result:
            setup_fail("Activate Transaction (02-40) - 9F02 -> [Activate transaction response - IDT]")
        pause(200)

    if result:
        reset()
        prompt("\r\n\r\n---Auto poll + burst mode off ---")

    if result:
        precondition()

    if result:
        ATP()

    if result:
        reset()
        prompt("\r\n\r\n3. Please swipe Discover Card")
        pause(3000)
        log("4. Get transaction result in AutoPoll")
        send(" 03-40------Get Transaction Result", tmo=10000)
        result = wait("get transaction result response - Discover (FFEE1D=04 04 20 0C 31)", 10000)

        if not result:
            setup_fail("03-40------Get Transaction Result -> [get transaction result response - Discover (FFEE1D=04 04 20 0C 31)]")

    if result:
        precondition()

    if result:
        ATP()

    if result:
        reset()
        prompt("\r\n\r\n3. Please swipe Std MSR Card")
        pause(3000)
        log("4. Get transaction result in AutoPoll")
        send(" 03-40------Get Transaction Result", tmo=10000)
        result = wait("get transaction result response - IDT", 10000)

        if not result:
            setup_fail("03-40------Get Transaction Result -> [get transaction result response - IDT]")
    prompt("\r\n\r\n--- PrePAN 04 04 2A 0C(Default)")
    send("Encrypted Output Data Parameter Default")   # the .pts does not wait for / check the reply
    pause(300)
    prompt("---------- END OF TEST ----------\r\n")
    PrintMyResult(result)
except Exception as e:
    fail("Script error: %s" % str(e))
    fail_log.append("Script error: " + str(e))
summary()
