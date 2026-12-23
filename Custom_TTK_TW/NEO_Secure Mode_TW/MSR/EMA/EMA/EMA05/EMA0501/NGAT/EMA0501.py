# EMA0501: converted from EMA0501.pts
# The commands and their timeouts are in EMA0501.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Set MSR Secure Parameters (C7-38) Default successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "ACT - Discover (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 85 01 01 50 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 B7 1A B8 7F AC E6 E2 4A C3 20 46 B2 D2 5A 73 9F",
    "GTR - Discover (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 85 01 01 50 EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 36 35 31 30 30 30 2A 2A 2A 2A 2A 2A 30 30 32 36 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 B7 1A B8 7F AC E6 E2 4A C3 20 46 B2 D2 5A 73 9F",
    "ACT - PAN12 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0C 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "GTR - PAN12 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 F0 0E FF E6 79 1D 1A E1 DB C2 A6 AE FF 6A E1 B5 B1 9F AD DA 2C 90 CD 5B 71 AC EA CC AD 6F 05 1B C0 C9 15 01 B2 6E B3 29 18 44 51 C5 9E 6B 65 1F 50 55 55 75 8C D8 26 E9 4D 70 7B AF 8E E1 FF 11 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0C 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "ACT - PAN13 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 5C 3F 74 E6 96 F2 B0 40 6F 8A 28 D4 26 F8 96 0B 74 28 57 F7 B5 B2 1E AD 62 D0 3F 29 95 4C 10 CF BD 8C 5E 86 B3 1A 6E 10 FC 28 95 FB 7B 15 7B 41 76 82 65 3A B4 90 92 2C 83 F4 FF 36 E5 6B 4C 09 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0D 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "GTR - PAN13 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 5C 3F 74 E6 96 F2 B0 40 6F 8A 28 D4 26 F8 96 0B 74 28 57 F7 B5 B2 1E AD 62 D0 3F 29 95 4C 10 CF BD 8C 5E 86 B3 1A 6E 10 FC 28 95 FB 7B 15 7B 41 76 82 65 3A B4 90 92 2C 83 F4 FF 36 E5 6B 4C 09 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0D 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "ACT - PAN14 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA 26 27 04 9A A4 D9 72 55 C3 E2 16 52 80 4D B9 30 90 18 5C 4F 33 34 FD 0D 04 04 51 0D A8 50 09 72 1D E0 44 E6 78 CD F5 3C D0 54 2A 24 A5 FE C8 CA 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0E 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "GTR - PAN14 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA 26 27 04 9A A4 D9 72 55 C3 E2 16 52 80 4D B9 30 90 18 5C 4F 33 34 FD 0D 04 04 51 0D A8 50 09 72 1D E0 44 E6 78 CD F5 3C D0 54 2A 24 A5 FE C8 CA 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0E 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "ACT - PAN15 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA D4 09 A9 D1 25 68 3A 75 07 DC 16 90 BA 3D 50 E4 50 6E 48 33 6E 7D 46 7F 40 28 D8 47 D3 B7 50 AD F3 5D E9 71 08 59 44 94 0A 0A 0C 35 A5 BE FE AA 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0F 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 33 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "GTR - PAN15 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA D4 09 A9 D1 25 68 3A 75 07 DC 16 90 BA 3D 50 E4 50 6E 48 33 6E 7D 46 7F 40 28 D8 47 D3 B7 50 AD F3 5D E9 71 08 59 44 94 0A 0A 0C 35 A5 BE FE AA 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 0F 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 33 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "ACT - PAN16 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA 1A F8 BF EB F5 0D C3 D7 36 F7 14 3F 87 16 0B 70 BE F7 11 BD 0E 47 9F A1 BF D4 43 09 D9 53 2B 3E 80 5B BB C6 15 38 82 F6 3B 46 5C 2F 75 BA AA DC 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 33 34 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "GTR - PAN16 (FFEE1D=06 04 2A 0C 31)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 45 01 01 40 A2 30 89 65 0E 16 38 28 51 BC 9A 54 64 E4 2C EA 1A F8 BF EB F5 0D C3 D7 36 F7 14 3F 87 16 0B 70 BE F7 11 BD 0E 47 9F A1 BF D4 43 09 D9 53 2B 3E 80 5B BB C6 15 38 82 F6 3B 46 5C 2F 75 BA AA DC 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 34 30 37 31 36 36 2A 2A 2A 2A 2A 2A 31 32 33 34 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EMA0501.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash (04-F0)": ("04 F0", 5000),
    "Encrypted Output Data Parameter Default": ("04 00 FF EE 1D 05 06 04 2A 0C 31", 10000),
    "PrePAN1PosPAN1MaskAscii4FMaskHex0D": ("04 00 FF EE 1D 05 01 01 4F 0D 31", 5000),
    "PrePAN 00 04 2A 0C 31": ("04 00 FF EE 1D 05 00 04 2A 0C 31", 5000),
    "PrePAN 02 04 2A 0C 31": ("04 00 FF EE 1D 05 02 04 2A 0C 31", 5000),
    "PrePAN 06 04 2A 0C 31": ("04 00 FF EE 1D 05 06 04 2A 0C 31", 5000),
    "PrePAN 07 04 2A 0C 31": ("04 00 FF EE 1D 05 07 04 2A 0C 31", 5000),
    "PosPAN 06 00 2A 0C 31": ("04 00 FF EE 1D 05 06 00 2A 0C 31", 5000),
    "PosPAN 06 02 2A 0C 31": ("04 00 FF EE 1D 05 06 02 2A 0C 31", 5000),
    "PosPAN 06 05 2A 0C 31": ("04 00 FF EE 1D 05 06 05 2A 0C 31", 5000),
    "MaskAscii 06 04 20 0C 31": ("04 00 FF EE 1D 05 06 04 20 0C 31", 5000),
    "MaskAscii 06 04 7E 0C 31": ("04 00 FF EE 1D 05 06 04 7E 0C 31", 5000),
    "MaskAscii 06 04 7F 0C 31": ("04 00 FF EE 1D 05 06 04 7F 0C 31", 5000),
    "MaskHex 06 04 2A 0A 31": ("04 00 FF EE 1D 05 06 04 2A 0A 31", 5000),
    "MaskHex 06 04 2A 0F 31": ("04 00 FF EE 1D 05 06 04 2A 0F 31", 5000),
    "MaskHex 06 04 2A 4B 31": ("04 00 FF EE 1D 05 06 04 2A 4B 31", 5000),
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
    "Set error time less than 119 (C7-2D)": ("C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 10000),
    "Erase All Key (83-00)": ("83 00", 10000),
    "***** Check DUKPT Key *****": ("81 02", 5000),
    "Check DUKPT Key Type (81-02)": ("81 02", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 10000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 10000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 10000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 10000),
    "Enable Data Encryption (C7-36)": ("C7 36 03", 10000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "ACT (02-01)": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "ACT (02-40)": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "Auto Poll (01-01) (2)": ("01 01 00", 10000),
    "Burst Off (04-00) (2)": ("04 00 FF F7 01 00", 10000),
    "GTR (03-00)": ("03 00", 5000),
    "GTR (03-40)": ("03 40", 10000),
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

def precondition():
    global result
    log("--- Erase all Key")
    send("Erase All Key (83-00)")
    result = wait("Erase all key successfully", 10000)
    pause(300)
    log("--- Check encryption")
    send("Get account DUKPT encryption type (C7-33)")
    result = wait("Check encryption - AES", 10000)
    pause(300)
    log("--- Load Plaintext Key - command 1 (80-00)")
    send("Load Plaintext Key - command 1 (80-00)")
    result = wait("Load Plaintext Key successfully", 10000)
    pause(400)
    log("--- Load Plaintext Key - command 2  (80-00)")
    send("Load Plaintext Key - command 2 (80-00)")
    result = wait("Load Plaintext Key successfully", 10000)
    pause(400)
    log("--- Load Encrypted KPK (80-01)")
    send("Load Encrypted KPK (80-01)")
    result = wait("Load Plaintext Key successfully", 10000)
    pause(400)
    log("--- Enter DUKPT Key (81-00)")
    send("Enter DUKPT Key (81-00)")
    result = wait("Load DUKPT Key successfully", 10000)
    pause(400)
    log("--- Enable Data Encryption  (C7-36)")
    send("Enable Data Encryption (C7-36)")
    result = wait("Data Encryption enable", 10000)
    pause(300)
    log("--- Set MSR Secure Parameters (C7-38)- 08 (Default)")
    send("Set MSR Secure Parameters (C7-38)- 08")
    result = wait("Set MSR Secure Parameters (C7-38) Default successfully", 10000)
    pause(300)


def POM():
    global result
    log("Poll on Demand")
    send("Poll on Demand (01-01)")
    result = wait("Poll mode response", 10000)
    pause(300)
    log("Burst Off")
    send("Burst Off (04-00) (2)")
    result = wait("Burst mode response", 10000)
    pause(300)


def ATP():
    global result
    log("Auto poll")
    send("Auto Poll (01-01) (2)")
    result = wait("Poll mode response", 10000)
    pause(300)
    log("Burst Off")
    send("Burst Off (04-00) (2)")
    result = wait("Burst mode response", 10000)
    pause(300)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0501")
log("--- Tag FFEE1D = 06 04 2A 0C 31 (Default)")

if result:
    send("Encrypted Output Data Parameter Default")
    result = wait("Set Encrypted Output Data Parameter (Default) successfully", 10000)

if result:
    send("Poll on Demand (01-01)")
    result = wait("Poll mode response", 10000)

if result:
    log("***Poll on Demand + Activate Transaction***")

if result:
    POM()

if result:
    precondition()

if result:
    log("ACT_Discover")
    send("ACT (02-40)")
    result = wait("ACT - Discover (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    precondition()

if result:
    log("ACT_PAN=12")
    send("ACT (02-40)")
    result = wait("ACT - PAN12 (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    precondition()

if result:
    log("ACT_PAN=13")
    send("ACT (02-40)")
    result = wait("ACT - PAN13 (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    precondition()

if result:
    log("ACT_PAN=14")
    send("ACT (02-40)")
    result = wait("ACT - PAN14 (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    precondition()

if result:
    log("ACT_PAN=15")
    send("ACT (02-40)")
    result = wait("ACT - PAN15 (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    precondition()

if result:
    log("ACT_PAN=16")
    send("ACT (02-40)")
    result = wait("ACT - PAN16 (FFEE1D=06 04 2A 0C 31)", 10000)
    pause(200)

if result:
    log("---Auto poll + burst mode off ---")

if result:
    ATP()

if result:
    precondition()

if result:
    log("GTR_Discover")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - Discover (FFEE1D=06 04 2A 0C 31)", 10000)

if result:
    precondition()

if result:
    log("GTR_PAN=12")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - PAN12 (FFEE1D=06 04 2A 0C 31)", 10000)

if result:
    precondition()

if result:
    log("GTR_PAN=13")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - PAN13 (FFEE1D=06 04 2A 0C 31)", 10000)

if result:
    precondition()

if result:
    log("GTR_PAN=14")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - PAN14 (FFEE1D=06 04 2A 0C 31)", 10000)

if result:
    precondition()

if result:
    log("GTR_PAN=15")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - PAN15 (FFEE1D=06 04 2A 0C 31)", 10000)

if result:
    precondition()

if result:
    log("GTR_PAN=16")
    log("Please swipe Card")
    pause(3000)
    send("GTR (03-40)")
    result = wait("GTR - PAN16 (FFEE1D=06 04 2A 0C 31)", 10000)

if not result:
    fail("Final result = FAILED")
summary()
