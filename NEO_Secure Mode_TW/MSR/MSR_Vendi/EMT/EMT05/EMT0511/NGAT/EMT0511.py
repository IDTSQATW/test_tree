# EMT0511: converted from EMT0511.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> (command, timeout ms), the same as in EMT0511.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version  Protocol 2 (29-00) ": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash  (04-F0)": ("04 F0", 5000),
    "Expire date output_Masked": ("04 00 FF EE 1D 05 04 04 2A 0C 30", 10000),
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
    "Set error time less than 119  (C7-2D)": ("C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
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
    "Get MSR Secure Parameters": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 05 DF DE 04 01 08 ?? ??",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 86 1F 48 28 00 83 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 BC 02 B6 00 81 3F 30 23 52 87 00 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 14 02 0E 01 80 1F 3D 26 00 83 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F9 77 33 C0 CF 91 D9 6B 0C A9 4F 94 A1 A0 D2 5C C4 F6 E1 E2 FD 2C 89 95 79 E2 91 C1 61 54 FE 00 EB 36 8F 95 04 51 B8 BD F8 8C 08 4C 7B BF 7F 2C C1 DD 3E 2D 73 E0 3E 5A D5 9D 27 FA 05 0B D2 9D 7C E5 05 DC 8A 63 65 57 23 59 99 0C 93 2C F1 8A 31 A7 67 BA D1 6A 5E 94 00 9E 3F F3 6F 1A 87 BE 11 AE B2 68 1B 11 3A C0 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 81 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 A1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A FB 74 0D E9 C0 1A AA 04 78 C2 46 EC 88 C8 A1 08 3D C4 B3 A2 7A A8 E4 6C B9 D5 43 BD CA 63 7D AD 07 4C DD D3 8B 78 FA 61 28 C3 ED F7 B2 00 B7 F5 90 6D 5B 11 14 3C C5 5B 03 EF 11 A5 FA CD 00 E6 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 81 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 4D 27 00 83 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 27 C4 20 64 EA 81 19 7A FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 89 25 0C D0 4A 03 E4 2C BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 87 02 81 00 86 1F 48 28 00 83 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 5F 02 59 00 85 17 00 48 00 82 00 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 BC 02 B6 00 81 3F 30 23 52 87 00 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 14 02 0E 01 80 1F 3D 26 00 83 9B 25 2A 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 30 30 36 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 37 31 34 37 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A F9 77 33 C0 CF 91 D9 6B 0C A9 4F 94 A1 A0 D2 5C C4 F6 E1 E2 FD 2C 89 95 79 E2 91 C1 61 54 FE 00 EB 36 8F 95 04 51 B8 BD F8 8C 08 4C 7B BF 7F 2C C1 DD 3E 2D 73 E0 3E 5A D5 9D 27 FA 05 0B D2 9D 7C E5 05 DC 8A 63 65 57 23 59 99 0C 93 2C F1 8A 31 A7 67 BA D1 6A 5E 94 00 9E 3F F3 6F 1A 87 BE 11 AE B2 68 1B 11 3A C0 4F 96 8D 11 4A 72 0C 4F 3F 7F 90 8C E8 2E DC 54 F5 7D EE DF F5 7B 99 7B D5 25 11 FE 3A 50 34 80 4E 98 D6 B4 D6 2C C9 45 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 0F 3B 00 00 81 00 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 AF 02 A9 00 80 0F 3A 00 00 A1 89 25 2A 34 30 37 31 2A 2A 2A 2A 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A FB 74 0D E9 C0 1A AA 04 78 C2 46 EC 88 C8 A1 08 3D C4 B3 A2 7A A8 E4 6C B9 D5 43 BD CA 63 7D AD 07 4C DD D3 8B 78 FA 61 28 C3 ED F7 B2 00 B7 F5 90 6D 5B 11 14 3C C5 5B 03 EF 11 A5 FA CD 00 E6 2C D5 16 64 84 CA B1 DF 2A 0A 61 CB CB 1A 0C 82 05 67 C2 64 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 59 02 53 00 83 0F 42 00 00 81 00 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 4D 27 00 83 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 27 C4 20 64 EA 81 19 7A FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 89 25 0C D0 4A 03 E4 2C BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF 30 01 0C DF EE 26 01 C8 ?? ??",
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
        send("0-use TDES to encrypt (C7-32)", tmo=2000)
        result = wfs("Set encryption type successfully", 2000, "0-use TDES to encrypt (C7-32)")
        pause(200)

    if result:
        reset()
        log("Get DUKPT Key Encryption Type...")
        send("Get account DUKPT encryption type (C7-33)", tmo=2000)
        result = wfs("Check encryption - TDES", 2000, "Get account DUKPT encryption type (C7-33)")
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
        send("Enable Data Encryption  (C7-36)", tmo=2000)
        result = wfs("Data Encryption enable", 2000, "Enable Data Encryption  (C7-36)")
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
DL.SetWindowText("Blue", "TEST CASE: EMT0511")

try:
    Err0BCounter = 0
    RxStatus = 0

    if result:
        reset()
        log("Set MSR Secure Parameters (C7-38)- 08 (Default)")
        send("Set MSR Secure Parameters (C7-38)- 08", tmo=10000)
        result = wfs("Set MSR Secure Parameters", 10000, "Set MSR Secure Parameters (C7-38)- 08")

    if result:
        reset()
        log("Get MSR Secure Parameters (C7-39)")
        send("Get MSR Secure Parameters (C7-39)", tmo=10000)
        result = wfs("Get MSR Secure Parameters", 10000, "Get MSR Secure Parameters (C7-39)")
    # ----------------------------------------------------------.
    if result:
        reset()
        log("Expire date output_Masked")
        send("Expire date output_Masked", tmo=10000)
        result = wfs("Set Encrypted Output Data Parameter (Default) successfully", 10000, "Expire date output_Masked")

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
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- IDT"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - IDT", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "IDT Std MSR card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    precondition()
    reset()
    note("\r\n\r\n--- Discover")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Discover", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Discover card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(200)
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- JIS1"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - JIS I ", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "JIS I card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- JIS2"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - JIS II", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "JIS II card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- AAMVA"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - AAMVA", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "JIS II card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    precondition()
    reset()
    note("\r\n\r\n--- Gift card")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Gift card", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Gift card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(200)
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- Real card (PAN=11)"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - Real card (PAN=11)", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "Real card (PAN=11) does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    precondition()
    reset()
    note("\r\n\r\n--- Real card (PAN=12)")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - Real card (PAN=12)", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("Real card (PAN=12) does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(200)
    # DL.ClearCommWindows
    # precondition()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- Real card (PAN=20)"
    # DL.SendSequence "Activate Transaction (02-40) - 9F02"
    # RxStatus = DL.WaitForSequence("Activate transaction response - Real card (PAN=20)", 1, 10000)
    # If RxStatus = 0 then
    # DL.AddComment "Real card (PAN=20) does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    precondition()
    reset()
    note("\r\n\r\n--- ISO4909")
    _t0[0] = _now_ms()
    send("Activate Transaction (02-40) - 9F02", tmo=10000)
    RxStatus = wfs_card("Activate transaction response - ISO4909", 10000, "Activate Transaction (02-40) - 9F02")

    if not RxStatus:
        card_fail("ISO4909 card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(200)
    # Auto poll + Burst mode OFF
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "---  IDT"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - IDT", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "IDT card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    POM()
    precondition()
    AUTOPOL()
    reset()
    note("\r\n\r\n--- Discover")
    pause(4000)
    send("03-40------Get Transaction Result", tmo=3000)
    RxStatus = wfs("get transaction result response - Discover", 3000, "03-40------Get Transaction Result")

    if not RxStatus:
        card_fail("Discover card does not return expected data")
        Err0BCounter = Err0BCounter + 1
    pause(200)
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- JIS1"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - JIS I", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "JIS I card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- JIS2"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - JIS II", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "JIS II card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- AAMVA"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - AAMVA", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "AAMVA card does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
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
    pause(200)
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- Real card (PAN=11)"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - Real card (PAN=11)", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "Real card (PAN=11) does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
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
    pause(200)
    # DL.ClearCommWindows
    # POM()
    # precondition()
    # AUTOPOL()
    # DL.ClearCommWindows
    # dl.resetreceivecounter
    # DL.AddComment vbCrLf & vbCrLf & "--- Real card (PAN=20)"
    # DL.Pause 4000
    # DL.SendSequence "03-40------Get Transaction Result"
    # RxStatus = DL.WaitForSequence("get transaction result response - Real card (PAN=20)", 1, 3000)
    # If RxStatus = 0 then
    # DL.AddComment "Real card (PAN=20) does not return expected data"
    # Err0BCounter = Err0BCounter + 1
    # End If
    # Dl.pause 200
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
    pause(200)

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
