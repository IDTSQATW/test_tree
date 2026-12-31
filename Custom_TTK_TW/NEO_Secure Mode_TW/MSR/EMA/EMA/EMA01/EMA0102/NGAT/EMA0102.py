# EMA0102: converted from EMA0102.pts
# The commands and their timeouts are in EMA0102.txt.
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
    "Data Encryption disable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Encryption flag - 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 71 01 00 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "Activate transaction response - IDT": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 75 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 28 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - JIS II": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 4D 00 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 AA 00 00 30 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 23 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 52 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - Gift card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 68 00 00 3D 25 42 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 31 31 30 54 4C 36 3F 5F 26 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F 3A 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 25 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F",
    "Activate transaction response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 40 00 00 3B 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 3F 01 00 3A 25 42 34 30 37 31 36 36 32 31 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 39 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "Activate transaction response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 47 00 00 42 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E2 00 00 4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 69 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 26 00 00 00 00 DF EF 4D 26 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F",
    "get transaction result response - Discover": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 71 01 00 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "get transaction result response - IDT": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - JIS I": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 75 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 28 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - JIS II": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 4D 00 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 AA 00 00 30 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 23 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 52 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - Gift card": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 68 00 00 3D 25 42 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 31 31 30 54 4C 36 3F 5F 26 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F 3A 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 25 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F",
    "get transaction result response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 40 00 00 3B 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 3F 01 00 3A 25 42 34 30 37 31 36 36 32 31 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 39 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "get transaction result response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 47 00 00 42 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E2 00 00 4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 69 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 26 00 00 00 00 DF EF 4D 26 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F",
    "Burst mode response - Discover": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 71 01 00 44 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 25 28 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 30 32 36 3D 31 37 31 32 32 30 31 31 30 30 30 30 32 31 30 30 30 30 30 30 3F",
    "Burst mode response - IDT": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 28 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 6B 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - JIS I ": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 75 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 28 3B 34 33 32 32 30 36 31 30 30 30 38 37 32 38 33 33 3D 31 31 30 38 32 30 31 38 38 36 34 30 38 32 35 31 30 30 30 30 3F 3B 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - JIS II": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 4D 00 00 00 48 7F 61 39 30 30 30 30 30 30 30 32 31 31 31 31 31 32 33 34 35 36 37 38 39 30 31 32 32 32 32 32 33 33 33 33 33 34 34 34 34 34 35 35 35 35 35 36 36 36 36 36 37 37 37 37 37 38 38 38 38 38 39 39 39 39 39 30 30 30 30 7F 15 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - AAMVA": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 AA 00 00 30 25 4E 59 4E 45 57 20 59 4F 52 4B 5E 4C 45 45 24 42 52 55 43 45 24 4A 52 5E 36 35 35 20 4E 2E 20 42 45 52 52 59 20 53 54 2E 2C 20 23 4B 5E 3F 52 23 3B 33 35 35 35 35 35 31 31 31 31 31 31 31 31 31 31 31 31 31 3D 30 30 30 39 31 39 37 37 30 33 30 33 3F 3F 52 25 23 23 39 32 38 32 31 2D 30 30 34 34 30 41 41 42 42 42 42 42 42 42 42 42 42 54 54 54 54 46 35 30 37 31 32 35 42 52 57 42 4C 4B 30 31 32 33 34 35 36 37 38 39 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 43 43 43 43 43 43 53 53 53 53 53 3F 25 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - Gift card": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 68 00 00 3D 25 42 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 5E 30 37 36 37 35 30 30 39 39 30 32 24 30 30 30 30 30 24 20 20 20 20 20 20 20 20 5E 38 30 31 32 31 31 30 54 4C 36 3F 5F 26 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F 3A 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 25 3B 36 30 30 36 34 39 31 37 39 37 35 37 35 35 31 37 31 34 37 3D 38 30 31 32 31 31 30 31 35 32 30 38 35 36 36 3F",
    "Burst mode response - Real card (PAN=11)": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 40 00 00 3B 25 42 34 30 37 31 36 36 32 31 30 34 36 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 20 3F 3F 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - Real card (PAN=12)": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 3F 01 00 3A 25 42 34 30 37 31 36 36 32 31 30 34 36 39 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 39 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 00 00 00 00 00 DF EF 4D 00",
    "Burst mode response - Real card (PAN=20)": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 47 00 00 42 25 42 34 30 37 31 36 36 32 31 30 34 36 39 31 32 33 34 35 36 37 38 5E 44 4F 57 2F 4A 4F 48 4E 20 5E 31 37 31 31 32 30 31 31 32 37 38 37 31 31 30 30 30 30 30 30 30 30 38 34 39 30 30 30 30 30 30 3F 31 00 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Burst mode response - ISO4909": "56 69 56 4F 74 65 63 68 32 00 EE 00 ?? ?? 0A DF EE 25 02 00 11 DF 4B 81 E2 00 00 4D 25 42 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 31 30 31 30 30 30 30 30 30 30 34 30 30 30 30 30 30 30 33 30 36 30 30 30 30 30 30 3F 2E 27 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F 38 69 3B 30 31 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 37 39 37 38 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 33 30 31 39 30 31 38 30 34 30 32 30 30 30 31 31 30 32 34 3D 33 30 32 35 30 30 30 31 31 34 31 34 30 31 30 35 38 35 39 38 3D 3D 31 3D 30 30 30 30 30 30 32 36 30 30 30 30 30 30 30 30 30 30 30 30 3F 35 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 0A DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 26 00 00 00 00 DF EF 4D 26 3B 34 35 34 37 35 37 30 30 30 31 30 37 30 30 30 30 3D 31 31 30 32 31 30 31 30 30 30 30 30 33 30 36 30 30 30 30 3F",
}
# Commands and timeouts (same as in EMA0102.txt), used if SendCommand fails
TID_COMMANDS = {
    "Ping (18-01)": ("IDG", "18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("IDG", "29 00", 5000),
    "Set Param to Default (04-09)": ("IDG", "04 09", 5000),
    "Get Params (03-02)": ("IDG", "03 02", 5000),
    "Clean the flash (04-F0)": ("IDG", "04 F0", 5000),
    "Encrypted Output Data Parameter Default": ("IDG", "04 00 FF EE 1D 04 04 04 2A 0C", 5000),
    "PrePAN 00 04 2A 0C": ("IDG", "04 00 FF EE 1D 04 00 04 2A 0C", 5000),
    "PrePAN 06 04 2A 0C": ("IDG", "04 00 FF EE 1D 04 06 04 2A 0C", 5000),
    "PrePAN 07 04 2A 0C": ("IDG", "04 00 FF EE 1D 04 07 04 2A 0C", 5000),
    "PosPAN 04 00 2A 0C": ("IDG", "04 00 FF EE 1D 04 04 00 2A 0C", 5000),
    "PosPAN 04 04 2A 0C": ("IDG", "04 00 FF EE 1D 04 04 04 2A 0C", 5000),
    "PosPAN 04 05 2A 0C": ("IDG", "04 00 FF EE 1D 04 04 05 2A 0C", 5000),
    "MaskAscii 04 04 20 0C": ("IDG", "04 00 FF EE 1D 04 04 04 20 0C", 5000),
    "MaskAscii 04 04 7E 0C": ("IDG", "04 00 FF EE 1D 04 04 04 7E 0C", 5000),
    "MaskAscii 04 04 7F 0C": ("IDG", "04 00 FF EE 1D 04 04 04 7F 0C", 5000),
    "MaskHex 04 04 2A 0A": ("IDG", "04 00 FF EE 1D 04 04 04 2A 0A", 5000),
    "MaskHex 04 04 2A 0F": ("IDG", "04 00 FF EE 1D 04 04 04 2A 0F", 5000),
    "MaskHex 04 04 2A 4B": ("IDG", "04 00 FF EE 1D 04 04 04 2A 4B", 5000),
    "Set MSR Secure Parameters (C7-38)- 00": ("IDG", "C7 38 DF DE 04 01 00", 5000),
    "Set MSR Secure Parameters (C7-38)- 01": ("IDG", "C7 38 DF DE 04 01 01", 5000),
    "Set MSR Secure Parameters (C7-38)- 02": ("IDG", "C7 38 DF DE 04 01 02", 5000),
    "Set MSR Secure Parameters (C7-38)- 03": ("IDG", "C7 38 DF DE 04 01 03", 5000),
    "Set MSR Secure Parameters (C7-38)- 04": ("IDG", "C7 38 DF DE 04 01 04", 5000),
    "Set MSR Secure Parameters (C7-38)- 05": ("IDG", "C7 38 DF DE 04 01 05", 5000),
    "Set MSR Secure Parameters (C7-38)- 06": ("IDG", "C7 38 DF DE 04 01 06", 5000),
    "Set MSR Secure Parameters (C7-38)- 07": ("IDG", "C7 38 DF DE 04 01 07", 5000),
    "Set MSR Secure Parameters (C7-38)- 08": ("IDG", "C7 38 DF DE 04 01 08", 10000),
    "Set MSR Secure Parameters (C7-38)- 09": ("IDG", "C7 38 DF DE 04 01 09", 5000),
    "Set MSR Secure Parameters (C7-38)- 0A": ("IDG", "C7 38 DF DE 04 01 0A", 5000),
    "Set MSR Secure Parameters (C7-38)- 0B": ("IDG", "C7 38 DF DE 04 01 0B", 5000),
    "Set MSR Secure Parameters (C7-38)- 0C": ("IDG", "C7 38 DF DE 04 01 0C", 5000),
    "Set MSR Secure Parameters (C7-38)- 0D": ("IDG", "C7 38 DF DE 04 01 0D", 5000),
    "Set MSR Secure Parameters (C7-38)- 0E": ("IDG", "C7 38 DF DE 04 01 0E", 5000),
    "Set MSR Secure Parameters (C7-38)- 0F": ("IDG", "C7 38 DF DE 04 01 0F", 5000),
    "Get MSR Secure Parameters (C7-39)": ("IDG", "C7 39 DF DE 04", 10000),
    "Set remote key injection timeout120 (C7-2D)": ("IDG", "C7 2D 00 78", 5000),
    "Set remote key injection timeout3600 (C7-2D)": ("IDG", "C7 2D 0E 10", 5000),
    "Set error time less than 119 (C7-2D)": ("IDG", "C7 2D 00 77", 5000),
    "Get remote key injection timeou (C7-2E)": ("IDG", "C7 2E", 5000),
    "Get Key Status - (C7-2F)": ("IDG", "C7 2F", 5000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "***** Check DUKPT Key *****": ("IDG", "81 02", 5000),
    "Check DUKPT Keys (81-02)": ("IDG", "81 02", 5000),
    "Check DUKPT Key (81-04) - 05": ("IDG", "81 04 05", 5000),
    "Check DUKPT Key (81-04) - 06": ("IDG", "81 04 06", 5000),
    "Check DUKPT Key (81-04) - 07": ("IDG", "81 04 07", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A)": ("IDG", "81 0A 06", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A) (2)": ("IDG", "81 0A 05", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36)": ("IDG", "C7 36 01", 5000),
    "Dis-able Data Encryption (C7-36)": ("IDG", "C7 36 00", 10000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 10000),
    "Auto Poll (01-01)": ("IDG", "01 01 00", 10000),
    "Burst On (04-00)": ("IDG", "04 00 FF F7 01 01", 10000),
    "Poll on Demand (01-01)": ("IDG", "01 01 01", 10000),
    "Burst Off (04-00)": ("IDG", "04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "Activate Transaction (02-40) - 9F02": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Auto Poll (01-01) (2)": ("IDG", "01 01 00", 10000),
    "Burst Off (04-00) (2)": ("IDG", "04 00 FF F7 01 00", 10000),
    "03-00------Get Transaction Result": ("IDG", "03 00", 3000),
    "Burst AutoExit (04-00)": ("IDG", "04 00 FF F7 01 02", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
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
        send("Dis-able Data Encryption (C7-36)")
        result = wait("Data Encryption disable", 2000)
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


def BURSTON():
    global result
    if result:
        log("Auto Poll")
        send("Auto Poll (01-01) (2)")
        result = wait("Poll mode response", 10000)

    if result:
        log("Burst On")
        send("Burst On (04-00)")
        result = wait("Burst mode response", 10000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0102")
Err0BCounter = 0
RxStatus = 0

if result:
    log("Set MSR Secure Parameters (C7-38)- 08")
    send("Set MSR Secure Parameters (C7-38)- 08")
    result = wait("Set MSR Secure Parameters", 10000)

if result:
    log("Get MSR Secure Parameters (C7-39)")
    send("Get MSR Secure Parameters (C7-39)")
    result = wait("Get MSR Secure Parameters", 10000)

if result:
    log("Dis-able Data Encryption (C7-36)")
    send("Dis-able Data Encryption (C7-36)")
    result = wait("Data Encryption disable", 10000)

if result:
    log("Get Data Encryption (C7-37)")
    send("Get Data Encryption (C7-37)")
    result = wait("Encryption flag - 00", 10000)
precondition()

if result:
    log("Burst mode Off")
    send("Burst Off (04-00) (2)")
    result = wait("Burst mode response", 10000)
POM()
log("--- IDT")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - IDT", 10000)

if not RxStatus:
    log("IDT Std MSR card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- Discover")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - Discover", 10000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- JIS1")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - JIS I ", 10000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- JIS2")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - JIS II", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- AAMVA")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - AAMVA", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- Gift card")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - Gift card", 10000)

if not RxStatus:
    log("Gift card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- Real card (PAN=11)")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=11)", 10000)

if not RxStatus:
    log("Real card (PAN=11) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- Real card (PAN=12)")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=12)", 10000)

if not RxStatus:
    log("Real card (PAN=12) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- Real card (PAN=20)")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - Real card (PAN=20)", 10000)

if not RxStatus:
    log("Real card (PAN=20) does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
log("--- ISO4909")
send("Activate Transaction (02-01) - 9F02")
RxStatus = wait("Activate transaction response - ISO4909", 10000)

if not RxStatus:
    log("ISO4909 card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
AUTOPOL()
log("---  IDT")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - IDT", 3000)

if not RxStatus:
    log("IDT card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Discover")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - Discover", 3000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- JIS1")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - JIS I", 3000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- JIS2")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - JIS II", 3000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- AAMVA")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - AAMVA", 3000)

if not RxStatus:
    log("AAMVA card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Gift card")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - Gift card", 3000)

if not RxStatus:
    log("Gift card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=11)")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=11)", 3000)

if not RxStatus:
    log("Real card (PAN=11) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=12)")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=12)", 3000)

if not RxStatus:
    log("Real card (PAN=12) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=20)")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - Real card (PAN=20)", 3000)

if not RxStatus:
    log("Real card (PAN=20) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- ISO4909")
pause(4000)
send("03-00------Get Transaction Result")
RxStatus = wait("get transaction result response - ISO4909", 3000)

if not RxStatus:
    log("ISO4909 card does not return expected data")
    Err0BCounter = Err0BCounter + 1
BURSTON()
log("---  IDT")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - IDT", 3000)

if not RxStatus:
    log("IDT card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Discover")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - Discover", 3000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- JIS1")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - JIS I ", 3000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- JIS2")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - JIS II", 3000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- AAMVA")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - AAMVA", 3000)

if not RxStatus:
    log("AAMVA card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Gift card")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - Gift card", 3000)

if not RxStatus:
    log("Gift card does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=11)")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - Real card (PAN=11)", 3000)

if not RxStatus:
    log("Real card (PAN=11) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=12)")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - Real card (PAN=12)", 3000)

if not RxStatus:
    log("Real card (PAN=12) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- Real card (PAN=20)")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - Real card (PAN=20)", 3000)

if not RxStatus:
    log("Real card (PAN=20) does not return expected data")
    Err0BCounter = Err0BCounter + 1
log("--- ISO4909")
pause(100)
log("---  Please swipe card")
pause(3000)
RxStatus = wait("Burst mode response - ISO4909", 3000)

if not RxStatus:
    log("ISO4909 card does not return expected data")
    Err0BCounter = Err0BCounter + 1

if Err0BCounter:
    log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
