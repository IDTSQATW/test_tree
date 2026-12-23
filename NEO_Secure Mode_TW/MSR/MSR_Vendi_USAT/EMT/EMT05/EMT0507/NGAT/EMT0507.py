# EMT0507: converted from EMT0507.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> (command, timeout ms), the same as in EMT0507.txt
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
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 10000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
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
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Burst mode response - Encrypt ON": "56 69 56 4F 74 65 63 68 32 00 04 0B 00 00 5E E7",
    "Activate transaction response - Discover (FFEE1D=04 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=00 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=02 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=06 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 00 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 02 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 04 20 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 20 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 3B 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 3D 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - Discover (FFEE1D=04 04 7E 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E9 02 E3 00 83 1F 4F 28 00 82 9B 3B 32 31 32 31 32 31 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 31 32 31 32 3F 30 1A C4 1D 38 F3 82 4A 91 39 12 AC 21 57 37 F0 ED 81 B5 54 F8 FF 7C BF C4 0B 05 CD 25 E2 E1 EB 56 10 F8 D7 D5 4D FF 92 44 73 AC D5 6B 67 1F F1 BA B7 07 C9 90 63 9B 43 B0 5F DA 56 2C A5 7A 40 88 EE 1C 00 0B BD 24 40 AC 32 03 4A E9 1A D7 3D 70 E0 78 1B 29 C8 1C B3 77 DF 89 75 44 C5 B4 8F E7 18 7D 23 EE 38 95 AE 66 5D C0 F5 8D 6B 97 2D E3 0A D3 6C A9 F9 20 A6 23 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
    "get transaction result response - Discover (FFEE1D=04 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=00 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=02 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=06 04 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 00 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 02 2A 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 32 36 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 04 20 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 20 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 3B 36 35 31 30 20 20 20 20 20 20 20 20 30 30 32 36 3D 31 37 31 32 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 3F 20 C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 04 7E 0C 31)": "02 1F 01 80 1F 44 28 00 A3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E C7 27 B0 60 AB FC 2B 62 4C 4D 6E 59 96 E2 2D 84 8D 87 D6 E3 82 0D 57 37 4F 6D 3F B3 1F 75 06 1A DC 17 89 FB C3 C7 50 C7 5D 06 65 00 04 08 CA B4 CA 0C 62 47 62 EE 86 0F BD 54 17 E0 FD D5 7E 1D A9 C9 FA 98 FB DF 49 CA CE 1B DC 33 AA 1A DD A5 D6 52 C6 FC CF C5 DC A9 46 A8 07 1F 1C 13 1B 7F E6 5F 75 06 01 CE C6 1E 8A 64 0E 1C 2B EC 80 D4 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 81 E9 02 E3 00 83 1F 4F 28 00 82 9B 3B 32 31 32 31 32 31 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 31 32 31 32 3F 30 1A C4 1D 38 F3 82 4A 91 39 12 AC 21 57 37 F0 ED 81 B5 54 F8 FF 7C BF C4 0B 05 CD 25 E2 E1 EB 56 10 F8 D7 D5 4D FF 92 44 73 AC D5 6B 67 1F F1 BA B7 07 C9 90 63 9B 43 B0 5F DA 56 2C A5 7A 40 88 EE 1C 00 0B BD 24 40 AC 32 03 4A E9 1A D7 3D 70 E0 78 1B 29 C8 1C B3 77 DF 89 75 44 C5 B4 8F E7 18 7D 23 EE 38 95 AE 66 5D C0 F5 8D 6B 97 2D E3 0A D3 6C A9 F9 20 A6 23 58 78 7F 9D EB 10 29 7D F1 08 DE 4F C8 BC 7C DA 57 A9 E4 54 B4 BE BA 5E 9A C8 4F CF 5C F2 4B 10 B9 72 1D A8 8F 82 59 C6 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 C8 ?? ??",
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
DL.SetWindowText("Blue", "TEST CASE: EMT0507")

try:

    def precondition():
        global result, Err0BCounter, RxStatus, RxStatus1, RxStatus2, RxStatus3
        prompt("\r\n\r\n--- Erase all Key")
        send("Erase All Key (83-00)", tmo=10000)
        result = wait("Erase all key successfully", 10000)

        if not result:
            setup_fail("Erase All Key (83-00) -> [Erase all key successfully]")
        pause(500)
        prompt("\r\n\r\n--- Encryption type = TDES ")
        send("0-use TDES to encrypt (C7-32)", tmo=10000)
        result = wait("Set encryption type successfully", 10000)

        if not result:
            setup_fail("0-use TDES to encrypt (C7-32) -> [Set encryption type successfully]")
        pause(500)
        prompt("\r\n\r\n--- Check encryption")
        send("Get account DUKPT encryption type (C7-33)", tmo=10000)
        result = wait("Check encryption - TDES", 10000)

        if not result:
            setup_fail("Get account DUKPT encryption type (C7-33) -> [Check encryption - TDES]")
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
