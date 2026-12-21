import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in SGP006.txt, command body, original frame)
SEQ = {
    "Get EMV Parameters": ("Get EMV Parameters", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Get Default EMV Parameters": ("Get Default EMV Parameters", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Default NVM": ("Default NVM", "04 09", "56 69 56 4F 74 65 63 68 32 00 04 09 00 00 87 30"),
    "9f 4e": ("9f 4e", "04 00 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 21 9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 00 00"),
    "9f 02": ("9f 02", "04 00 9F 02 06 00 00 00 00 10 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 02 06 00 00 00 00 10 00 A0 AA"),
    "9f 03": ("9f 03", "04 00 9F 03 06 00 00 00 00 20 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 9F 03 06 00 00 00 00 20 00 E6 E8"),
    "9f 33": ("9f 33", "04 00 9F 33 03 00 09 E8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 9F 33 03 00 09 E8 88 BD"),
    "9f 40": ("9f 40", "04 00 9F 40 05 60 00 00 30 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 9F 40 05 60 00 00 30 31 78 1A"),
    "9f 1a": ("9f 1a", "04 00 9F 1A 02 09 78", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 1A 02 09 78 EB 81"),
    "9f 1b": ("9f 1b", "04 00 9F 1B 04 00 00 18 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 1B 04 00 00 18 00 6B 6B"),
    "9f 35": ("9f 35", "04 00 9F 35 01 26", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 35 01 26 58 7B"),
    "5f 2a": ("5f 2a", "04 00 5F 2A 02 09 78", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 5F 2A 02 09 78 BA 9E"),
    "9c": ("9c", "04 00 9C 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 03 9C 01 01 DC BA"),
    "ff fc": ("ff fc", "04 00 FF FC 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FC 01 00 48 DE"),
    "ff fc (NEO2)": ("ff fc (NEO2)", "04 00 DF 81 1B 01 40", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF 81 1B 01 40 00 00"),
    "ff fd": ("ff fd", "04 00 FF FD 05 F8 50 AC F8 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FD 05 F8 50 AC F8 01 71 BF"),
    "ff fd (NEO2)": ("ff fd (NEO2)", "04 00 DF 81 22 05 F8 50 AC F8 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 DF 81 22 05 F8 50 AC F8 01 00 00"),
    "ff fe": ("ff fe", "04 00 FF FE 05 F8 50 AC A0 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FE 05 F8 50 AC A0 01 E5 E0"),
    "ff fe (NEO2)": ("ff fe (NEO2)", "04 00 DF 81 20 05 F8 50 AC A0 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 DF 81 20 05 F8 50 AC A0 01 00 00"),
    "ff ff": ("ff ff", "04 00 FF FF 05 00 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 08 FF FF 05 00 00 00 00 01 47 C5"),
    "ff ff (NEO2)": ("ff ff (NEO2)", "04 00 DF 81 21 05 00 00 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 DF 81 21 05 00 00 00 00 01 00 00"),
    "ff fb 02": ("ff fb 02", "04 00 FF FB 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FB 01 02 9A 7B"),
    "ff fb 02 (NEO2)": ("ff fb 02 (NEO2)", "04 00 DF EE 38 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 38 01 02 00 00"),
    "ff fb 01": ("ff fb 01", "04 00 FF FB 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FB 01 01 F9 4B"),
    "ff fb 01 (NEO2)": ("ff fb 01 (NEO2)", "04 00 DF EE 38 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 38 01 01 00 00"),
    "ff fb 03": ("ff fb 03", "04 00 FF FB 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF FB 01 03 BB 6B"),
    "ff fb 03 (NEO2)": ("ff fb 03 (NEO2)", "04 00 DF EE 38 01 03", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 38 01 03 00 00"),
    "ff fa": ("ff fa", "04 00 FF FA 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF FA 02 00 00 DA 59"),
    "ff fa (NEO2)": ("ff fa (NEO2)", "04 00 DF EF 29 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF EF 29 02 00 00 00 00"),
    "ff f9 ": ("ff f9", "04 00 FF F9 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F9 01 02 FA 15"),
    "ff f9 (NEO2)": ("ff f9 (NEO2)", "04 00 DF EE 1C 01 02", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 1C 01 02 00 00"),
    "ff f8": ("ff f8", "04 00 FF F8 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F8 01 00 88 02"),
    "ff f8 (NEO2)": ("ff f8 (NEO2)", "04 00 DF EE 37 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 37 01 00 00 00"),
    "ff f7 ": ("ff f7", "04 00 FF F7 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 FF F7 01 01 98 3E"),
    "ff f7 (NEO2)": ("ff f7 (NEO2)", "04 00 DF EE 7E 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 01 00 00"),
    "ff f7 (NEO2_SRED)": ("ff f7 (NEO2_SRED)", "04 00 DF EE 7E 01 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 7E 01 00 00 00"),
    "ff f5 ": ("ff f5", "04 00 FF F5 06 00 00 00 00 90 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF F5 06 00 00 00 00 90 00 88 C3"),
    "ff f5 (NEO2)": ("ff f5 (NEO2)", "04 00 DF 81 26 06 00 00 00 00 90 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0A DF 81 26 06 00 00 00 00 90 00 00 00"),
    "ff f4": ("ff f4", "04 00 FF F4 03 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F4 03 00 00 00 42 70"),
    "ff f4 (NEO2)": ("ff f4 (NEO2)", "04 00 DF EE 35 03 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EE 35 03 00 00 00 00 00"),
    "9f 66": ("9f 66", "04 00 9F 66 04 A0 00 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 9F 66 04 A0 00 00 00 18 00"),
    "ff f2": ("ff f2", "04 00 FF F2 08 30 30 30 30 30 30 30 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0B FF F2 08 30 30 30 30 30 30 30 31 E7 0A"),
    "ff f2 (NEO2)": ("ff f2 (NEO2)", "04 00 DF EE 6B 08 30 30 30 30 30 30 30 31", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0C DF EE 6B 08 30 30 30 30 30 30 30 31 00 00"),
    "ff f1": ("ff f1", "04 00 FF F1 06 00 00 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 09 FF F1 06 00 00 00 01 00 01 1F F3"),
    "ff f1 (NEO2)": ("ff f1 (NEO2)", "04 00 DF EE 34 06 00 00 00 01 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 0A DF EE 34 06 00 00 00 01 00 01 00 00"),
    "ff f3": ("ff f3", "04 00 FF F3 02 04 FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 FF F3 02 04 FF 99 78"),
    "ff f3 (NEO2)": ("ff f3 (NEO2)", "04 00 DF EE 44 02 04 FF", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF EE 44 02 04 FF 00 00"),
    "ff f0 ": ("ff f0", "04 00 FF F0 03 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 FF F0 03 00 00 01 65 E9"),
    "ff f0 (NEO2)": ("ff f0 (NEO2)", "04 00 DF EE 67 03 00 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EE 67 03 00 00 01 00 00"),
    "df 63": ("df 63", "04 00 DF 63 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 63 01 01 2F AD"),
    "df 63 (NEO2)": ("df 63 (NEO2)", "04 00 DF EE 63 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 63 01 01 00 00"),
    "df 64": ("df 64", "04 00 DF 64 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 64 01 01 BF 28"),
    "df 64 (NEO2)": ("df 64 (NEO2)", "04 00 DF EE 64 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 64 01 01 00 00"),
    "df 65 ": ("df 65", "04 00 DF 65 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 65 01 01 8F 1F"),
    "df 65 (NEO2)": ("df 65 (NEO2)", "04 00 DF EE 65 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 65 01 01 00 00"),
    "df 66 ": ("df 66", "04 00 DF 66 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 DF 66 01 01 DF 46"),
    "df 66 (NEO2)": ("df 66 (NEO2)", "04 00 DF EE 66 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 DF EE 66 01 01 00 00"),
    "5f 36": ("5f 36", "04 00 5F 36 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 5F 36 01 01 29 C5"),
    "9f 09": ("9f 09", "04 00 9F 09 02 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 09 02 00 01 B6 54"),
    "9f 15": ("9f 15", "04 00 9F 15 02 00 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 15 02 00 01 23 00"),
    "9f 53": ("9f 53", "04 00 9F 53 01 01", "56 69 56 4F 74 65 63 68 32 00 04 00 00 04 9F 53 01 01 16 06"),
    "9f 6d ": ("9f 6d", "04 00 9F 6D 02 00 00", "56 69 56 4F 74 65 63 68 32 00 04 00 00 05 9F 6D 02 00 00 B4 D7"),
    "df 28 ": ("df 28", "04 00 DF 28 03 00 08 B8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF 28 03 00 08 B8 F9 56"),
    "df 28 (NEO2)": ("df 28 (NEO2)", "04 00 DF EE 28 03 00 08 B8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EE 28 03 00 08 B8 00 00"),
    "df 29": ("df 29", "04 00 DF 29 03 00 68 B8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 06 DF 29 03 00 68 B8 82 F7"),
    "df 29 (NEO2)": ("df 29 (NEO2)", "04 00 DF EE 29 03 00 68 B8", "56 69 56 4F 74 65 63 68 32 00 04 00 00 07 DF EE 29 03 00 68 B8 00 00"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "9f 4e Response": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01",
    "9f 02 Response": "9F 02 06 00 00 00 00 10 00",
    "9f 03 Response": "9F 03 06 00 00 00 00 20 00",
    "9f 33 Response": "9F 33 03 00 09 E8",
    "9f 40 Response": "9F 40 05 60 00 00 30 31",
    "9f 1a Response": "9F 1A 02 09 78",
    "9f 1b Response": "9F 1B 04 00 00 18 00",
    "9f 35 Response": "9F 35 01 26",
    "5f 2a Response": "5F 2A 02 09 78",
    "9c Response": "9C 01 01",
    "ff fc Response": "FF FC 01 00",
    "ff fc Response (NEO2)": "DF 81 1B 01 40",
    "ff fd Response": "FF FD 05 F8 50 AC F8 01",
    "ff fd Response (NEO2)": "DF 81 22 05 F8 50 AC F8 01",
    "ff fe Response": "FF FE 05 F8 50 AC A0 01",
    "ff fe Response (NEO2)": "DF 81 20 05 F8 50 AC A0 01",
    "ff ff Response": "FF FF 05 00 00 00 00 01",
    "ff ff Response (NEO2)": "DF 81 21 05 00 00 00 00 01",
    "ff fb Response 02": "FF FB 01 02",
    "ff fb Response 02 (NEO2)": "DF EE 38 01 02",
    "ff fb Response 01": "FF FB 01 01",
    "ff fb Response 01 (NEO2)": "DF EE 38 01 01",
    "ff fb Response 03": "FF FB 01 03",
    "ff fb Response 03 (NEO2)": "DF EE 38 01 03",
    "ff fa Response": "FF FA 02 00 00",
    "ff fa Response (NEO2)": "DF EF 29 02 00 00",
    "ff f9 Response": "FF F9 01 02",
    "ff f9 Response (NEO2)": "DF EE 1C 01 02",
    "ff f8 Response": "FF F8 01 00",
    "ff f8 Response (NEO2)": "DF EE 37 01 00",
    "ff f7 Response": "FF F7 01 01",
    "ff f7 Response (NEO2)": "DF EE 7E 01 01",
    "ff f7 Response (NEO2_SRED)": "DF EE 7E 01 00",
    "ff f5 Response": "FF F5 06 00 00 00 00 90 00",
    "ff f5 Response (NEO2)": "DF 81 26 06 00 00 00 00 90 00",
    "ff f4 Response": "FF F4 03 00 00 00",
    "ff f4 Response (NEO2)": "DF EE 35 03 00 00 00",
    "9f 66 Response": "9F 66 04 A0 00 00 00",
    "ff f2 Response": "FF F2 08 30 30 30 30 30 30 30 31",
    "ff f2 Response (NEO2)": "DF EE 6B 08 30 30 30 30 30 30 30 31",
    "ff f1 Response": "FF F1 06 00 00 00 01 00 01",
    "ff f1 Response (NEO2)": "DF EE 34 06 00 00 00 01 00 01",
    "ff f3 Response": "FF F3 02 04 FF",
    "ff f3 Response (NEO2)": "DF EE 44 02 04 FF",
    "ff f0 Response": "FF F0 03 00 00 01",
    "ff f0 Response (NEO2)": "DF EE 67 03 00 00 01",
    "df 63 Response": "DF 63 01 01",
    "df 63 Response (NEO2)": "DF EE 63 01 01",
    "df 64 Response": "DF 64 01 01",
    "df 64 Response (NEO2)": "DF EE 64 01 01",
    "df 65 Response": "DF 65 01 01",
    "df 65 Response (NEO2)": "DF EE 65 01 01",
    "df 66 Response": "DF 66 01 01",
    "df 66 Response (NEO2)": "DF EE 66 01 01",
    "5f 36 Response": "5F 36 01 01",
    "9f 09 Response": "9F 09 02 00 01",
    "9f 15 Response": "9F 15 02 00 01",
    "9f 53 Response": "9F 53 01 01",
    "9f 6d Response": "9F 6D 02 00 00",
    "df 28 Response": "DF 28 03 00 08 B8",
    "df 28 Response (NEO2)": "DF EE 28 03 00 08 B8",
    "df 29 Response": "DF 29 03 00 68 B8",
    "df 29 Response (NEO2)": "DF EE 29 03 00 68 B8",
    "9f 02 Default Response": "9F 02 06 00 00 00 00 00 01",
    "9f 03 Default Response": "9F 03 06 00 00 00 00 00 00",
    "9f 33 Default Response": "9F 33 03 00 08 E8",
    "9f 40 Default Response": "9F 40 05 60 00 00 30 00",
    "9f 1a Default Response": "9F 1A 02 08 40",
    "9f 1b Default Response": "9F 1B 04 00 00 17 70",
    "9f 35 Default Response": "9F 35 01 22",
    "5f 2a Default Response": "5F 2A 02 08 40",
    "9c Default Response": "9C 01 00",
    "ff fc Default Response": "FF FC 01 01",
    "ff fc Default Response (NEO2)": "DF EE 39 01 01",
    "ff fd Default Response": "FF FD 05 F8 50 AC F8 00",
    "ff fd Default Response (NEO2)": "DF 81 22 05 F8 50 AC F8 00",
    "ff fd Default Response (NEO2_SRED)": "DF 81 22 05 F8 50 AC F8 00",
    "ff fe Default Response": "FF FE 05 F8 50 AC A0 00",
    "ff fe Default Response (NEO2)": "DF 81 20 05 F8 50 AC A0 00",
    "ff fe Default Response (NEO2_SRED)": "DF 81 20 05 F8 50 AC A0 00",
    "ff ff Default Response": "FF FF 05 00 00 00 00 00",
    "ff ff Default Response (NEO2)": "DF 81 21 05 00 00 00 00 00",
    "ff ff Default Response (NEO2_SRED)": "DF 81 21 05 00 00 00 00 00",
    "ff fb Default Response": "FF FB 01 00",
    "ff fb Default Response (NEO2)": "DF EE 38 01 00",
    "ff fa Default Response": "FF FA 02 03 E8",
    "ff fa Default Response (NEO2)": "DF EF 29 02 00 00",
    "ff f9 Default Response": "FF F9 01 03",
    "ff f9 Default Response (NEO2)": "DF EE 1C 01 03",
    "ff f8 Default Response": "FF F8 01 00",
    "ff f8 Default Response (NEO2)": "DF EE 37 01 03",
    "ff f7 Default Response": "FF F7 01 02",
    "ff f7 Default Response (NEO2)": "DF EE 7E 01 00",
    "ff f5 Default Response": "FF F5 06 00 00 00 00 80 00",
    "ff f5 Default Response (NEO2)": "DF 81 26 06 00 00 00 00 80 00",
    "ff f5 Default Response (NEO2_SRED)": "DF 81 26 06 00 00 00 00 20 00",
    "ff f4 Default Response": "FF F4 03 00 06 01",
    "ff f4 Default Response (NEO2)": "DF EE 35 03 00 06 01",
    "ff f4 Default Response (NEO2_SRED)": "DF EE 35 03 00 06 01",
    "9f 66 Default Response": "9F 66 04 80 00 40 00",
    "9f 66 Default Response (NEO2)": "9F 66 04 30 00 40 00",
    "ff f2 Default Response": "FF F2 08 30 30 30 30 30 30 30 30",
    "ff f2 Default Response (NEO2)": "DF EE 6B 08 00 00 00 00 00 00 00 00",
    "ff f1 Default Response": "FF F1 06 00 00 00 01 00 00",
    "ff f1 Default Response (NEO2)": "DF EE 34 06 00 00 00 01 00 00",
    "ff f3 Default Response": "FF F3 02 07 FF",
    "ff f3 Default Response (NEO2)": "DF EE 44 02 9D FF",
    "ff f0 Default Response": "FF F0 03 02 00 00",
    "ff f0 Default Response (NEO2)": "DF EE 67 03 02 00 00",
    "df 63 Default Response": "DF 63 01 00",
    "df 63 Default Response (NEO2)": "DF EE 63 01 00",
    "df 64 Default Response": "DF 64 01 00",
    "df 64 Default Response (NEO2)": "DF EE 64 01 00",
    "df 65 Default Response": "DF 65 01 00",
    "df 65 Default Response (NEO2)": "DF EF 2A 01 00",
    "df 65 Default Response (NEO2_SRED)": "DF EF 06 01 00",
    "df 66 Default Response": "DF 66 01 00",
    "df 66 Default Response (NEO2)": "DF EF 2B 01 00",
    "df 66 Default Response (NEO2_SRED)": "DF EF 07 01 00",
    "5f 36 Default Response": "5F 36 01 02",
    "9f 09 Default Response": "9F 09 02 00 02",
    "9f 15 Default Response": "9F 15 02 00 00",
    "9f 53 Default Response": "9F 53 01 00",
    "9f 6d Default Response": "9F 6D 02 00 01",
    "df 28 Default Response": "DF 28 03 00 08 E8",
    "df 28 Default Response (NEO2)": "DF EE 28 03 00 08 E8",
    "df 29 Default Response": "DF 29 03 00 68 E8",
    "df 29 Default Response (NEO2)": "DF EE 29 03 00 68 E8",
}
RX_ORDER = ["Set Parameter Response", "9f 4e Response", "9f 02 Response", "9f 03 Response", "9f 33 Response", "9f 40 Response", "9f 1a Response", "9f 1b Response", "9f 35 Response", "5f 2a Response", "9c Response", "ff fc Response", "ff fc Response (NEO2)", "ff fd Response", "ff fd Response (NEO2)", "ff fe Response", "ff fe Response (NEO2)", "ff ff Response", "ff ff Response (NEO2)", "ff fb Response 02", "ff fb Response 02 (NEO2)", "ff fb Response 01", "ff fb Response 01 (NEO2)", "ff fb Response 03", "ff fb Response 03 (NEO2)", "ff fa Response", "ff fa Response (NEO2)", "ff f9 Response", "ff f9 Response (NEO2)", "ff f8 Response", "ff f8 Response (NEO2)", "ff f7 Response", "ff f7 Response (NEO2)", "ff f7 Response (NEO2_SRED)", "ff f5 Response", "ff f5 Response (NEO2)", "ff f4 Response", "ff f4 Response (NEO2)", "9f 66 Response", "ff f2 Response", "ff f2 Response (NEO2)", "ff f1 Response", "ff f1 Response (NEO2)", "ff f3 Response", "ff f3 Response (NEO2)", "ff f0 Response", "ff f0 Response (NEO2)", "df 63 Response", "df 63 Response (NEO2)", "df 64 Response", "df 64 Response (NEO2)", "df 65 Response", "df 65 Response (NEO2)", "df 66 Response", "df 66 Response (NEO2)", "5f 36 Response", "9f 09 Response", "9f 15 Response", "9f 53 Response", "9f 6d Response", "df 28 Response", "df 28 Response (NEO2)", "df 29 Response", "df 29 Response (NEO2)", "9f 02 Default Response", "9f 03 Default Response", "9f 33 Default Response", "9f 40 Default Response", "9f 1a Default Response", "9f 1b Default Response", "9f 35 Default Response", "5f 2a Default Response", "9c Default Response", "ff fc Default Response", "ff fc Default Response (NEO2)", "ff fd Default Response", "ff fd Default Response (NEO2)", "ff fd Default Response (NEO2_SRED)", "ff fe Default Response", "ff fe Default Response (NEO2)", "ff fe Default Response (NEO2_SRED)", "ff ff Default Response", "ff ff Default Response (NEO2)", "ff ff Default Response (NEO2_SRED)", "ff fb Default Response", "ff fb Default Response (NEO2)", "ff fa Default Response", "ff fa Default Response (NEO2)", "ff f9 Default Response", "ff f9 Default Response (NEO2)", "ff f8 Default Response", "ff f8 Default Response (NEO2)", "ff f7 Default Response", "ff f7 Default Response (NEO2)", "ff f5 Default Response", "ff f5 Default Response (NEO2)", "ff f5 Default Response (NEO2_SRED)", "ff f4 Default Response", "ff f4 Default Response (NEO2)", "ff f4 Default Response (NEO2_SRED)", "9f 66 Default Response", "9f 66 Default Response (NEO2)", "ff f2 Default Response", "ff f2 Default Response (NEO2)", "ff f1 Default Response", "ff f1 Default Response (NEO2)", "ff f3 Default Response", "ff f3 Default Response (NEO2)", "ff f0 Default Response", "ff f0 Default Response (NEO2)", "df 63 Default Response", "df 63 Default Response (NEO2)", "df 64 Default Response", "df 64 Default Response (NEO2)", "df 65 Default Response", "df 65 Default Response (NEO2)", "df 65 Default Response (NEO2_SRED)", "df 66 Default Response", "df 66 Default Response (NEO2)", "df 66 Default Response (NEO2_SRED)", "5f 36 Default Response", "9f 09 Default Response", "9f 15 Default Response", "9f 53 Default Response", "9f 6d Default Response", "df 28 Default Response", "df 28 Default Response (NEO2)", "df 29 Default Response", "df 29 Default Response (NEO2)"]

# =====================================================================
#  Docklight -> NGAT helper functions (auto generated, do not edit)
# =====================================================================
class _EmptyT(object):
    def __str__(self): return ""
    def __repr__(self): return "Empty"
    def __nonzero__(self): return False
    def __bool__(self): return False
    def __int__(self): return 0
    def __float__(self): return 0.0
EMPTY = _EmptyT()

def vb_isempty(x): return x is EMPTY

def vb_num(x):
    if x is EMPTY or x is None or x == "": return 0
    if x is True: return -1
    if x is False: return 0
    if isinstance(x, (int, long, float)): return x
    s = str(x).strip()
    try:
        if s.lower().startswith("&h"): return int(s[2:], 16)
        if "." in s: return float(s)
        return int(s)
    except Exception:
        return x

def _isnum(x):
    if isinstance(x, bool): return True
    if isinstance(x, (int, long, float)): return True
    return False

def _cmpv(a, b):
    if a is EMPTY: a = 0 if _isnum(b) else ""
    if b is EMPTY: b = 0 if _isnum(a) else ""
    if _isnum(a) and not _isnum(b):
        try: b = float(str(b))
        except Exception: a = str(a)
    elif _isnum(b) and not _isnum(a):
        try: a = float(str(a))
        except Exception: b = str(b)
    if a is True: a = -1
    if b is True: b = -1
    if a is False: a = 0
    if b is False: b = 0
    return a, b

def vb_eq(a, b): a, b = _cmpv(a, b); return a == b
def vb_ne(a, b): a, b = _cmpv(a, b); return a != b
def vb_lt(a, b): a, b = _cmpv(a, b); return a < b
def vb_gt(a, b): a, b = _cmpv(a, b); return a > b
def vb_le(a, b): a, b = _cmpv(a, b); return a <= b
def vb_ge(a, b): a, b = _cmpv(a, b); return a >= b

def truthy(x):
    if x is EMPTY or x is None: return False
    if isinstance(x, basestring):
        n = vb_num(x)
        if isinstance(n, basestring): return len(n) > 0
        return n != 0
    return bool(x)

def vb_and(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) and truthy(b)
    try: return int(vb_num(a)) & int(vb_num(b))
    except Exception: return truthy(a) and truthy(b)

def vb_or(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) or truthy(b)
    try: return int(vb_num(a)) | int(vb_num(b))
    except Exception: return truthy(a) or truthy(b)

def vb_add(a, b):
    if isinstance(a, basestring) and isinstance(b, basestring): return a + b
    return vb_num(a) + vb_num(b)

def vb_sub(a, b): return vb_num(a) - vb_num(b)

def vb_str(x):
    if x is True: return "True"
    if x is False: return "False"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return str(x)

def cat(*a): return "".join(vb_str(x) for x in a)
def vb_int(x): return int(vb_num(x))
def vb_fix(x): return int(vb_num(x))
def vb_float(x): return float(vb_num(x))
def vb_asc(x): return ord(str(x)[0])
def vb_len(x): return len(vb_str(x))
def vb_left(s, n): return vb_str(s)[:int(vb_num(n))]
def vb_right(s, n):
    n = int(vb_num(n)); s = vb_str(s)
    return s[-n:] if n > 0 else ""
def vb_mid(s, st, n=None):
    s = vb_str(s); st = int(vb_num(st)) - 1
    return s[st:] if n is None else s[st:st + int(vb_num(n))]
def vb_hex(x): return "%X" % int(vb_num(x))
def vb_trim(x): return vb_str(x).strip()
def vb_ltrim(x): return vb_str(x).lstrip()
def vb_rtrim(x): return vb_str(x).rstrip()
def vb_ucase(x): return vb_str(x).upper()
def vb_lcase(x): return vb_str(x).lower()
def vb_instr(a, b, c=None):
    if c is None: return vb_str(a).find(vb_str(b)) + 1
    return vb_str(b).find(vb_str(c), int(vb_num(a)) - 1) + 1
def vb_replace(s, a, b): return vb_str(s).replace(vb_str(a), vb_str(b))
def vb_split(s, d=" "): return vb_str(s).split(vb_str(d))
def vb_join(a, d=" "): return vb_str(d).join(vb_str(x) for x in a)
def vb_isnumeric(x): return not isinstance(vb_num(x), basestring)
def vb_rnd(*a):
    import random
    return random.random()
def vb_noop(*a): return None
def vb_timer():
    t = time.localtime()
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec + (time.time() % 1)
def vb_array(*a): return list(a)
def vb_ubound(a): return len(a) - 1
def vb_lbound(a): return 0
def vb_space(n): return " " * int(vb_num(n))
def vb_now(): return time.strftime("%Y/%m/%d %H:%M:%S")
def vb_sqr(x): return vb_num(x) ** 0.5
def vb_strreverse(x): return vb_str(x)[::-1]
def vb_dim(*n):
    if not n: return []
    if len(n) == 1: return [EMPTY] * (int(vb_num(n[0])) + 1)
    return [vb_dim(*n[1:]) for i in range(int(vb_num(n[0])) + 1)]
def vb_quit(*a): raise SystemExit()
def vb_unsupported(txt):
    warn("Docklight statement not converted: " + txt)
    return 0

# ---------------- log / dialogs ----------------
def log(*a):
    txt = "".join(vb_str(x) for x in a)
    for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Black", ln)

def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + vb_str(msg))

def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + vb_str(msg))

def pause(ms=0):
    time.sleep(vb_num(ms) / 1000.0)

def msgbox(text, flags=0, title=""):
    flags = int(vb_num(flags)) & 7
    text = vb_str(text)
    r = DL.ShowMessageBox(vb_str(title), text, 0)
    ok = (r == 1)
    if flags == 0: return 1
    if flags == 1: return 1 if ok else 2
    if flags in (3, 4): return 6 if ok else 7
    if flags == 5: return 4 if ok else 2
    return 1 if ok else 2

def inputbox(prompt, title="", default=""):
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(vb_str(prompt), vb_str(title), vb_str(default), -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + vb_str(default))
        return default

def StepPrompt(txt):
    log(txt)
    msgbox(txt, 0, "Test Step")

def MyDebug(txt):
    log(txt, " = ", result)

def ReverseResult(x):
    global result
    if vb_eq(x, 1): result = 0
    elif vb_eq(x, 0): result = 1

_step = [0]
def PrintMyResult(x):
    _step[0] = _step[0] + 1
    if (not truthy(x)) or vb_ne(errCnt, 0):
        fail("Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- Docklight send / receive emulation ----------------
_last = {"tid": None, "name": "", "rsp": [], "tx": [], "rxname": "", "rx": [], "ms": None}

try:
    import clr
    from System.Diagnostics import Stopwatch as _SW
    _sw = _SW.StartNew()
    def _now_ms(): return _sw.Elapsed.TotalMilliseconds
except Exception:
    def _now_ms(): return time.time() * 1000.0

def _norm(name):
    return " ".join(vb_str(name).split()).lower()

def _find_seq(name):
    name = vb_str(name)
    if name in SEQ: return name
    n = _norm(name)
    for k in SEQ:
        if _norm(k) == n: return k
    return None

def _find_rx(name):
    name = vb_str(name)
    if name in RX: return name
    n = _norm(name)
    for k in RX:
        if _norm(k) == n: return k
    return None

def _param_bytes(param, fmt):
    fmt = vb_str(fmt).upper() if fmt is not None else "A"
    p = vb_str(param)
    if fmt == "D":
        return ["%02X" % (int(x) & 0xFF) for x in p.split()]
    if fmt == "H":
        return [x.upper().zfill(2) for x in p.split()]
    return ["%02X" % ord(c) for c in p]

def _resp_list():
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            break
        out.append(" ".join(vb_str(r).upper().split()))
    return out

def _bytes(r):
    h = "".join(vb_str(r).split())
    return [h[i:i + 2] for i in range(0, len(h), 2)]

def _match(resp, pat):
    import re
    rx = ""
    for tk in pat.split():
        if tk == "??": rx += "[0-9A-F]{2} ?"
        elif tk == "**": rx += "(?:[0-9A-F]{2} ?)?"
        else: rx += re.escape(tk) + " ?"
    return re.search(rx, resp + " ") is not None

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = None
    if (name is None or vb_str(name).strip() == "") and param is not None:
        key = "RAW " + " ".join(vb_str(param).upper().split())
        if key not in SEQ: key = None
    else:
        key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, tmpl, frame = SEQ[key]
    body = tmpl
    if "??" in tmpl and key[:4] != "RAW ":
        pb = _param_bytes(param, fmt) if param is not None else []
        out = []
        for b in tmpl.split():
            if b == "??":
                out.append(pb.pop(0) if pb else "00")
            else:
                out.append(b)
        body = " ".join(out)
    hdr = "56 69 56 4F 74 65 63 68 32 00".split()
    bb = body.split()
    ln = len(bb) - 2
    _last["tx"] = hdr + bb[:2] + ["%02X" % (ln >> 8), "%02X" % (ln & 0xFF)] + bb[2:] + ["00", "00"]
    _last["txname"] = key
    if "DL_OnSend" in globals():
        try: DL_OnSend()
        except Exception as e: warn("DL_OnSend: " + str(e))
    t0 = _now_ms()
    if body != tmpl:
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, ms=ms)
    if "DL_OnReceive" in globals():
        for r in rsp:
            nm = ""
            for k in RX_ORDER:
                if _match(r, RX[k]):
                    nm = k
                    break
            if nm:
                _last["rxname"] = nm
                _last["rx"] = _bytes(r)
                try: DL_OnReceive()
                except Exception as e: warn("DL_OnReceive: " + str(e))
    return ok

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: checks the responses of the last sent TID"""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    if _last["tid"] is None:
        DL.SetWindowText("Orange", "No command sent before waiting for [" + key + "]")
        return 0
    rsp = _last["rsp"]
    hit = [i for i, r in enumerate(rsp) if _match(r, pat)]
    idx = hit[0] if hit else 0
    ok = DL.Check_RXResponse(idx, pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        # response time is NOT enforced (only the data is checked)
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

def reset(*a):
    return None

def rx_peek(pos, fmt=None):
    b = _last.get("rx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0

def rx_name(): return _last.get("rxname", "")
def rx_data(fmt=None): return " ".join(_last.get("rx", []))
def tx_peek(pos, fmt=None):
    b = _last.get("tx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0
def tx_name(): return _last.get("txname", "")
def tx_data(fmt=None): return " ".join(_last.get("tx", []))
def rx_count(*a): return len(_last.get("rsp", []))

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from SGP006.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "SGP006"
counter = EMPTY
fffb = EMPTY
P1 = EMPTY
P2 = EMPTY
P3 = EMPTY
P4 = EMPTY
prompt2 = EMPTY
readercheck = EMPTY

# ---------------- failed tag list ----------------
PHASE_NAME = {
    1: "Set parameter",
    2: "Get parameter after set",
    3: "Get parameter after reboot",
    4: "Get parameter after 04-09 default",
}
FAILED_TAGS = {1: [], 2: [], 3: [], 4: []}

def fail_tag(phase, tag):
    """One tag failed: show it in red and remember it for the summary"""
    FAILED_TAGS[phase].append(tag)
    DL.SetWindowText("Red", "***** FAIL ***** [" + PHASE_NAME[phase] + "] tag " + tag)

def show_phase_fails(phase):
    """Red line with the failed tags of one phase"""
    tags = FAILED_TAGS[phase]
    if tags:
        DL.SetWindowText("Red", "FAIL items (" + PHASE_NAME[phase] + ") = " + str(len(tags)) + ": " + ", ".join(tags))

def show_all_fails():
    """Final summary: every failed tag, per phase"""
    total = sum(len(v) for v in FAILED_TAGS.values())
    if total == 0:
        log("FAIL tags: none")
        return
    DL.SetWindowText("Red", "========== FAIL tags (" + str(total) + ") ==========")
    for ph in (1, 2, 3, 4):
        if FAILED_TAGS[ph]:
            DL.SetWindowText("Red", PHASE_NAME[ph] + ": " + ", ".join(FAILED_TAGS[ph]))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP006")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    readercheck = msgbox("Is this SRED reader?", 4)
    counter = 0
    fffb = 0
    P1 = 0
    P2 = 0
    P3 = 0
    P4 = 0
    if vb_ne(result, 0):
        log("===================================== Set parameter")
        log("===================================================")
        reset()
        log("--- 9f 4e")
        send(" 9f 4e", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 4E")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 02")
        send(" 9f 02", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 02")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 03")
        send(" 9f 03", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 03")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 33")
        send(" 9f 33", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 33")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 40")
        send(" 9f 40", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 40")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 1a")
        send(" 9f 1a", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 1A")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 1b")
        send(" 9f 1b", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 1B")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 35")
        send(" 9f 35", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 35")
        pause(200)
        reset()
        log("\r\n")
        log("--- 5f 2a")
        send(" 5f 2a", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "5F 2A")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9c")
        send(" 9c", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9C")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff fc")
        if vb_ne(readerType, "NEO2"):
            send("ff fc")
        elif vb_eq(readerType, "NEO2"):
            send("ff fc (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FC")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff fd")
        if vb_ne(readerType, "NEO2"):
            send(" ff fd")
        elif vb_eq(readerType, "NEO2"):
            send(" ff fd (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FD")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff fe")
        if vb_ne(readerType, "NEO2"):
            send(" ff fe")
        elif vb_eq(readerType, "NEO2"):
            send(" ff fe (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FE")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff ff")
        if vb_ne(readerType, "NEO2"):
            send(" ff ff")
        elif vb_eq(readerType, "NEO2"):
            send(" ff ff (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FF")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff fb")
        if vb_ne(readerType, "NEO2"):
            send(" ff fb 02")
        elif vb_eq(readerType, "NEO2"):
            send(" ff fb 02 (NEO2)", tmo=1000)
        result = wait("Set Parameter Response", 1, 1000)
        if vb_eq(result, 1):
            fffb = 2
        else:
            if vb_ne(readerType, "NEO2"):
                send("ff fb 01")
            elif vb_eq(readerType, "NEO2"):
                send("ff fb 01 (NEO2)", tmo=1000)
            result = wait("Set Parameter Response", 1, 1000)
            if vb_eq(result, 1):
                fffb = 1
            else:
                if vb_ne(readerType, "NEO2"):
                    send("ff fb 03")
                elif vb_eq(readerType, "NEO2"):
                    send("ff fb 03 (NEO2)", tmo=1000)
                result = wait("Set Parameter Response", 1, 1000)
                if vb_eq(result, 1):
                    fffb = 3
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FB")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff fa")
        if vb_ne(readerType, "NEO2"):
            send(" ff fa")
        elif vb_eq(readerType, "NEO2"):
            send(" ff fa (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF FA")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f9")
        if vb_ne(readerType, "NEO2"):
            send(" ff f9")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f9 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F9")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f8")
        if vb_ne(readerType, "NEO2"):
            send(" ff f8")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f8 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F8")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f7")
        if vb_ne(readerType, "NEO2"):
            send(" ff f7")
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                send("ff f7 (NEO2_SRED)")
            if vb_eq(readercheck, 7):
                send("ff f7 (NEO2)")
        else:
            send(" ff f7", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F7")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f5")
        if vb_ne(readerType, "NEO2"):
            send(" ff f5")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f5 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F5")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f4")
        if vb_ne(readerType, "NEO2"):
            send(" ff f4")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f4 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F4")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 66")
        send(" 9f 66", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 66")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f2")
        if vb_ne(readerType, "NEO2"):
            send(" ff f2")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f2 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F2")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f1")
        if vb_ne(readerType, "NEO2"):
            send(" ff f1")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f1 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F1")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f3")
        if vb_ne(readerType, "NEO2"):
            send(" ff f3")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f3 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F3")
        pause(200)
        reset()
        log("\r\n")
        log("--- ff f0")
        if vb_ne(readerType, "NEO2"):
            send(" ff f0")
        elif vb_eq(readerType, "NEO2"):
            send(" ff f0 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "FF F0")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 63")
        if vb_ne(readerType, "NEO2"):
            send(" df 63")
        elif vb_eq(readerType, "NEO2"):
            send(" df 63 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 63")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 64")
        if vb_ne(readerType, "NEO2"):
            send(" df 64")
        elif vb_eq(readerType, "NEO2"):
            send(" df 64 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 64")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 65")
        if vb_ne(readerType, "NEO2"):
            send(" df 65")
        elif vb_eq(readerType, "NEO2"):
            send(" df 65 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 65")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 66")
        if vb_ne(readerType, "NEO2"):
            send(" df 66")
        elif vb_eq(readerType, "NEO2"):
            send(" df 66 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 66")
        pause(200)
        reset()
        log("\r\n")
        log("--- 5f 36")
        send(" 5f 36", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "5F 36")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 09")
        send(" 9f 09", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 09")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 15")
        send(" 9f 15", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 15")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 53")
        send(" 9f 53", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 53")
        pause(200)
        reset()
        log("\r\n")
        log("--- 9f 6d")
        send(" 9f 6d", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "9F 6D")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 28")
        if vb_ne(readerType, "NEO2"):
            send(" df 28")
        elif vb_eq(readerType, "NEO2"):
            send(" df 28 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 28")
        pause(200)
        reset()
        log("\r\n")
        log("--- df 29")
        if vb_ne(readerType, "NEO2"):
            send(" df 29")
        elif vb_eq(readerType, "NEO2"):
            send(" df 29 (NEO2)", tmo=3000)
        result = wait("Set Parameter Response", 1, 3000)
        if vb_eq(result, 0):
            P1 = vb_add(P1, 1)
            log("\r\n")
            fail_tag(1, "DF 29")
    if vb_eq(P1, 0):
        result = 1
    else:
        result = 1
        log("\r\n")
        show_phase_fails(1)
    if vb_ne(result, 0):
        log("\r\n")
        log("===================================== Get parameter")
        log("===================================================")
        pause(500)
        reset()
        log("\r\n")
        log("--- Get EMV Parameters")
        send(" Get EMV Parameters", tmo=3000)
        pause(500)
        log("\r\n")
        result = wait("9f 4e Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 4E")
        else:
            log("--- 9f 4e: PASS")
        result = wait("9f 02 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 02")
        else:
            log("--- 9f 02: PASS")
        result = wait("9f 03 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 03")
        else:
            log("--- 9f 03: PASS")
        result = wait("9f 33 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 33")
        else:
            log("--- 9f 33: PASS")
        result = wait("9f 40 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 40")
        else:
            log("--- 9f 40: PASS")
        result = wait("9f 1a Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 1A")
        else:
            log("--- 9f 1a: PASS")
        result = wait("9f 1b Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 1B")
        else:
            log("--- 9f 1b: PASS")
        result = wait("9f 35 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 35")
        else:
            log("--- 9f 35: PASS")
        result = wait("5f 2a Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "5F 2A")
        else:
            log("--- 5f 2a: PASS")
        result = wait("9c Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9C")
        else:
            log("--- 9c: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fc Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fc Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FC")
        else:
            log("--- ff fc: PSSS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fd Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fd Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FD")
        else:
            log("--- ff fd: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fe Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fe Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FE")
        else:
            log("--- ff fe: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff ff Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff ff Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FF")
        else:
            log("--- ff ff: PASS")
        if vb_eq(fffb, 2):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 02", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 02 (NEO2)", 1, 3000)
        elif vb_eq(fffb, 1):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 01", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 01 (NEO2)", 1, 3000)
        elif vb_eq(fffb, 3):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 03", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 03 (NEO2)", 1, 3000)
        else:
            result = 0
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FB")
        else:
            log("--- ff fb: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fa Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fa Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF FA")
        else:
            log("--- ff fa: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f9 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f9 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F9")
        else:
            log("--- ff f9: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f8 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f8 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F8")
        else:
            log("--- ff f8: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f7 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff f7 Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff f7 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F7")
        else:
            log("--- ff f7: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f5 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f5 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F5")
        else:
            log("--- ff f5: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f4 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f4 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F4")
        else:
            log("--- ff f4: PASS")
        result = wait("9f 66 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 66")
        else:
            log("--- 9f 66: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f2 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f2 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F2")
        else:
            log("--- ff f2: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f1 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f1 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F1")
        else:
            log("--- ff f1: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f3 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f3 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F3")
        else:
            log("--- ff f3: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f0 Response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("ff f0 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "FF F0")
        else:
            log("--- ff f0: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 63 Response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("df 63 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 63")
        else:
            log("--- df 63: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 64 Response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("df 64 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 64")
        else:
            log("--- df 64: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 65 Response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("df 65 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 65")
        else:
            log("--- df 65: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 66 Response", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            result = wait("df 66 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 66")
        else:
            log("--- df 66: PASS")
        result = wait("5f 36 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "5F 36")
        else:
            log("--- 5f 36: PASS")
        result = wait("9f 09 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 09")
        else:
            log("--- 9f 09: PASS")
        result = wait("9f 15 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 15")
        else:
            log("--- 9f 15: PASS")
        result = wait("9f 53 Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 53")
        else:
            log("--- 9f 53: PASS")
        result = wait("9f 6d Response", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "9F 6D")
        else:
            log("--- 9f 6d: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 28 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 28 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 28")
        else:
            log("--- df 28: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 29 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 29 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P2 = vb_add(P2, 1)
            log("\r\n")
            fail_tag(2, "DF 29")
        else:
            log("--- df 29: PASS")
    if vb_eq(P2, 0):
        result = 1
    else:
        result = 1
        log("\r\n")
        show_phase_fails(2)
    if vb_ne(result, 0):
        prompt2 = "Power cycle the reader by manually. After rebooting Press OK."
        result = msgbox(prompt2, 0, "Test")
        log(cat("\r\n", "Reader has rebooted ...", "\r\n"))
        pause(12000)
    if vb_ne(result, 0):
        log("\r\n")
        log("=================== Reboot DUT, get parameter again")
        log("===================================================")
        reset()
        log("\r\n")
        log("--- Get EMV Parameters")
        send(" Get EMV Parameters", tmo=3000)
        pause(500)
        log("\r\n")
        result = wait("9f 4e Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 4E")
        else:
            log("--- 9f 4e: PASS")
        result = wait("9f 02 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 02")
        else:
            log("--- 9f 02: PASS")
        result = wait("9f 03 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 03")
        else:
            log("--- 9f 03: PASS")
        result = wait("9f 33 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 33")
        else:
            log("--- 9f 33: PASS")
        result = wait("9f 40 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 40")
        else:
            log("--- 9f 40: PASS")
        result = wait("9f 1a Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 1A")
        else:
            log("--- 9f 1a: PASS")
        result = wait("9f 1b Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 1B")
        else:
            log("--- 9f 1b: PASS")
        result = wait("9f 35 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 35")
        else:
            log("--- 9f 35: PASS")
        result = wait("5f 2a Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "5F 2A")
        else:
            log("--- 5f 2a: PSSS")
        result = wait("9c Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9C")
        else:
            log("--- 9c: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fc Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fc Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FC")
        else:
            log("--- ff fc: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fd Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fd Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FD")
        else:
            log("--- ff fd: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fe Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fe Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FE")
        else:
            log("--- ff fe: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff ff Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff ff Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FF")
        else:
            log("--- ff ff: PASS")
        if vb_eq(fffb, 2):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 02", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 02 (NEO2)", 1, 3000)
        elif vb_eq(fffb, 1):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 01", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 01 (NEO2)", 1, 3000)
        elif vb_eq(fffb, 3):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fb Response 03", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fb Response 03 (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FB")
        else:
            log("--- ff fb: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fa Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fa Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF FA")
        else:
            log("--- ff fa: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f9 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f9 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F9")
        else:
            log("--- ff f9: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f8 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f8 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F8")
        else:
            log("--- ff f8: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f7 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff f7 Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff f7 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F7")
        else:
            log("--- ff f7: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f5 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f5 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F5")
        else:
            log("--- ff f5: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f4 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f4 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F4")
        else:
            log("--- ff f4: PASS")
        result = wait("9f 66 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 66")
        else:
            log("--- 9f 66: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f2 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f2 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F2")
        else:
            log("--- ff f2: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f1 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f1 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F1")
        else:
            log("--- ff f1: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f3 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f3 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F3")
        else:
            log("--- ff f3: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f0 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f0 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "FF F0")
        else:
            log("--- ff f0: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 63 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 63 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 63")
        else:
            log("--- df 63: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 64 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 64 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 64")
        else:
            log("--- df 64: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 65 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 65 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 65")
        else:
            log("--- df 65: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 66 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 66 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 66")
        else:
            log("--- df 66: PASS")
        result = wait("5f 36 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "5F 36")
        else:
            log("--- 5f 36: PASS")
        result = wait("9f 09 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 09")
        else:
            log("--- 9f 09: PASS")
        result = wait("9f 15 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 15")
        else:
            log("--- 9f 15: PASS")
        result = wait("9f 53 Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 53")
        else:
            log("--- 9f 53: PASS")
        result = wait("9f 6d Response", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "9F 6D")
        else:
            log("--- 9f 6d: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 28 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 28 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 28")
        else:
            log("--- df 28: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 29 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 29 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P3 = vb_add(P3, 1)
            log("\r\n")
            fail_tag(3, "DF 29")
        else:
            log("--- df 29: PASS")
    if vb_eq(P3, 0):
        result = 1
    else:
        result = 1
        log("\r\n")
        show_phase_fails(3)
    if vb_ne(result, 0):
        log("\r\n")
        log("======== 04-09 set config as default, get parameter")
        log("===================================================")
        pause(300)
        reset()
        log("\r\n")
        log(" Default NVM")
        send(" Default NVM", tmo=15000)
        result = wait("Set Parameter Response", 1, 15000)
        pause(1000)
    if vb_ne(result, 0):
        reset()
        log("\r\n")
        log("--- Get EMV Parameters")
        send(" Get EMV Parameters", tmo=3000)
        pause(500)
        log("\r\n")
        result = wait("9f 4e Response", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "9F 4E")
        else:
            log("--- 9f 4e Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        result = wait("9f 02 Default Response", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "9F 02")
        else:
            log("--- 9f 02 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 03 Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 03")
            else:
                log("--- 9f 03 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 33 Default Response", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 33")
            else:
                log("--- 9f 33 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 40 Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 40")
            else:
                log("--- 9f 40 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 1a Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 1A")
            else:
                log("--- 9f 1a Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 1b Default Response", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 1B")
            else:
                log("--- 9f 1b Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 35 Default Response", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 35")
            else:
                log("--- 9f 35 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("5f 2a Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "5F 2A")
            else:
                log("--- 5f 2a Default: PASS")
        result = wait("9c Default Response", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "9C")
        else:
            log("--- 9c Default: PASS")
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff fc Default Response", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff fc Default Response (NEO2)", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "FF FC")
            else:
                log("--- ff fc Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fd Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff fd Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff fd Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF FD")
        else:
            log("--- ff fd Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fe Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff fe Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff fe Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF FE")
        else:
            log("--- ff fe Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff ff Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff ff Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff ff Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF FF")
        else:
            log("--- ff ff Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fb Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fb Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF FB")
        else:
            log("--- ff fb Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff fa Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff fa Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF FA")
        else:
            log("--- ff fa Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f9 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f9 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F9")
        else:
            log("--- ff f9 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f8 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f8 Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F8")
        else:
            log("--- ff f8 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f7 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff f7 Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff f7 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F7")
        else:
            log("--- ff f7 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f5 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff f5 Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff f5 Default Response (NEO2)", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            ReverseResult(result)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F5")
        else:
            log("--- ff f5 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f4 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("ff f4 Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("ff f4 Default Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F4")
        else:
            log("--- ff f4 Default: PASS")
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("9f 66 Default Response", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("9f 66 Default Response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 66")
            else:
                log("--- 9f 66 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f2 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f2 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F2")
        else:
            log("--- ff f2 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff f1 Default Response", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff f1 Default Response (NEO2)", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "FF F1")
            else:
                log("--- ff f1 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("ff f3 Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("ff f3 Response (NEO2)", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "FF F3")
        else:
            log("--- ff f3 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("ff f0 Default Response", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("ff f0 Default Response (NEO2)", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "FF F0")
            else:
                log("--- ff f0 Default: PASS")
        if vb_eq(readercheck, 7):
            if vb_ne(readerType, "NEO2"):
                result = wait("df 63 Default Response", 1, 3000)
            elif vb_eq(readerType, "NEO2"):
                result = wait("df 63 Default Response (NEO2)", 1, 3000)
            if vb_eq(readerType, "NEO2"):
                ReverseResult(result)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "DF 63")
            else:
                log("--- df 63 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 64 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 64 Default Response (NEO2)", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            ReverseResult(result)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "DF 64")
        else:
            log("--- df 64 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 65 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("df 65 Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("df 65 Default Response (NEO2)", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            ReverseResult(result)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "DF 65")
        else:
            log("--- df 65 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 66 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            if vb_eq(readercheck, 6):
                result = wait("df 66 Default Response (NEO2_SRED)", 1, 3000)
            if vb_eq(readercheck, 7):
                result = wait("df 66 Default Response (NEO2)", 1, 3000)
        if vb_eq(readerType, "NEO2"):
            ReverseResult(result)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "DF 66")
        else:
            log("--- df 66 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("5f 36 Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "5F 36")
            else:
                log("--- 5f 36 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 09 Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 09")
            else:
                log("--- 9f 09 Default: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 15 Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 15")
            else:
                log("--- 9f 15 Default: PASS")
        result = wait("9f 53 Response", 1, 3000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "9F 53")
        else:
            log("--- 9f 53 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
        if vb_eq(readercheck, 7):
            result = wait("9f 6d Default Response", 1, 3000)
            if vb_eq(result, 0):
                P4 = vb_add(P4, 1)
                log("\r\n")
                fail_tag(4, "9F 6D")
            else:
                log("--- 9f 6d Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 28 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 28 Default Response (NEO2)", 1, 5000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "DF 28")
        else:
            log("--- df 28 Default: PASS")
        if vb_ne(readerType, "NEO2"):
            result = wait("df 29 Default Response", 1, 3000)
        elif vb_eq(readerType, "NEO2"):
            result = wait("df 29 Default Response (NEO2)", 1, 5000)
        if vb_eq(result, 0):
            P4 = vb_add(P4, 1)
            log("\r\n")
            fail_tag(4, "DF 29")
        else:
            log("--- df 29 Default: PASS")
    else:
        P4 = 1
        fail_tag(4, "Default NVM (04-09)")
    if vb_eq(P4, 0):
        result = 1
    else:
        log("\r\n")
        show_phase_fails(4)
    if truthy(vb_or(vb_or(vb_or(vb_ne(P1, 0), vb_ne(P2, 0)), vb_ne(P3, 0)), vb_ne(P4, 0))):
        result = 0
    else:
        result = 1
    log("\r\n")
    show_all_fails()
    PrintMyResult(result)
except SystemExit:
    pass
summary()
