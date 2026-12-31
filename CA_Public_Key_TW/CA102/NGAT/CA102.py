# CA102: converted from CA102.pts
# The commands and their timeouts are in CA102.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in CA102.txt
TIDS = {
    "Poll Mode": "Poll Mode",
    "Set Configuration": "Set Configuration",
    "Set Configurable Group 1": "Set Configurable Group 1",
    "Set Configurable Group 2": "Set Configurable Group 2",
    "Set Configurable Group 3": "Set Configurable Group 3",
    "Set Configurable Group 4": "Set Configurable Group 4",
    "Set Configurable Group 5": "Set Configurable Group 5",
    "Set Configurable Group 6": "Set Configurable Group 6",
    "Set Configurable Group 7": "Set Configurable Group 7",
    "Set Configurable Group 8": "Set Configurable Group 8",
    "Set Configurable Group 9": "Set Configurable Group 9",
    "Set Configurable Group 10": "Set Configurable Group 10",
    "Set Configurable Group 11": "Set Configurable Group 11",
    "Set Configurable Group 12": "Set Configurable Group 12",
    "Set Configurable Group 13": "Set Configurable Group 13",
    "Set Configurable Group 14": "Set Configurable Group 14",
    "Set Configurable Group 15": "Set Configurable Group 15",
    "Set Configurable AID 1": "Set Configurable AID 1",
    "Set Configurable AID 2": "Set Configurable AID 2",
    "Set Configurable AID 3": "Set Configurable AID 3",
    "02-40": "02-40",
    "Set Configuration (NEO1)": "Set Configuration (NEO1)",
    "Set Configurable Group 1 (NEO1)": "Set Configurable Group 1 (NEO1)",
    "Set Configurable Group 2 (NEO1)": "Set Configurable Group 2 (NEO1)",
    "Set Configurable Group 3 (NEO1)": "Set Configurable Group 3 (NEO1)",
    "Set Configurable Group 4 (NEO1)": "Set Configurable Group 4 (NEO1)",
    "Set Configurable Group 5 (NEO1)": "Set Configurable Group 5 (NEO1)",
    "Set Configurable Group 6 (NEO1)": "Set Configurable Group 6 (NEO1)",
    "Set Configurable Group 7 (NEO1)": "Set Configurable Group 7 (NEO1)",
    "Set Configurable Group 8 (NEO1)": "Set Configurable Group 8 (NEO1)",
    "Set Configurable Group 9 (NEO1)": "Set Configurable Group 9 (NEO1)",
    "Set Configurable Group 10 (NEO1)": "Set Configurable Group 10 (NEO1)",
    "Set Configurable Group 11 (NEO1)": "Set Configurable Group 11 (NEO1)",
    "Set Configurable Group 12 (NEO1)": "Set Configurable Group 12 (NEO1)",
    "Set Configurable Group 13 (NEO1)": "Set Configurable Group 13 (NEO1)",
    "Set Configurable Group 14 (NEO1)": "Set Configurable Group 14 (NEO1)",
    "Set Configurable Group 15 (NEO1)": "Set Configurable Group 15 (NEO1)",
    "Set Configurable AID 1 (NEO1)": "Set Configurable AID 1 (NEO1)",
    "Set Configurable AID 2 (NEO1)": "Set Configurable AID 2 (NEO1)",
    "Set Configurable AID 3 (NEO1)": "Set Configurable AID 3 (NEO1)",
}
# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}
YES = 6
NO = 7
# Commands and timeouts (same as in CA102.txt), used if SendCommand fails
TID_COMMANDS = {
    "Poll Mode": ("IDG", "01 01 01", 3000),
    "Set Configuration": ("IDG", "04 00 DF EE 37 01 03 DF EE 68 01 01 DF EE 34 00 DF EE 0C 01 05 DF ED 7A 04 00 00 00 05 8B 00", 3000),
    "Set Configurable Group 1": ("IDG", "04 03 DF EE 2D 01 80 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 2": ("IDG", "04 03 DF EE 2D 01 A0 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 3": ("IDG", "04 03 DF EE 2D 01 A1 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 4": ("IDG", "04 03 DF EE 2D 01 A2 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 20 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 5": ("IDG", "04 03 DF EE 2D 01 A3 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 6": ("IDG", "04 03 DF EE 2D 01 A4 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 7": ("IDG", "04 03 DF EE 2D 01 A5 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 8": ("IDG", "04 03 DF EE 2D 01 A6 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 9": ("IDG", "04 03 DF EE 2D 01 A7 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 F0 DF 81 2C 01 F0 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 10": ("IDG", "04 03 DF EE 2D 01 A8 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 11": ("IDG", "04 03 DF EE 2D 01 A9 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 12": ("IDG", "04 03 DF EE 2D 01 AA 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 13": ("IDG", "04 03 DF EE 2D 01 AB 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 14": ("IDG", "04 03 DF EE 2D 01 AC 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 15": ("IDG", "04 03 DF EE 2D 01 AD 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable AID 1": ("IDG", "04 02 DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 80 02 01 A0 02 09 A1 02 17 A2 02 20 A3 DF EE 59 01 02 DF EE 4D 01 74", 5000),
    "Set Configurable AID 2": ("IDG", "04 02 DF EE 2D 01 A4 9F 06 07 A0 00 00 00 04 30 60 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 A4 02 01 A5 02 09 A6 02 17 A7 02 20 A8 DF EE 59 01 02 DF EE 4D 01 74", 5000),
    "Set Configurable AID 3": ("IDG", "04 02 DF EE 2D 01 A9 9F 06 05 B0 12 34 56 78 DF EE 4C 01 03 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 A9 02 01 AA 02 09 AB 02 17 AC 02 20 AD DF EE 59 01 02 DF EE 4D 01 74", 5000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EF 37 01 02", 3500),
    "Set Configuration (NEO1)": ("IDG", "04 00 FF F8 01 03 DF 68 01 01 FF F1 00 DF EE 0C 01 05 DF ED 7A 04 00 00 00 05 8B 00", 3000),
    "Set Configurable Group 1 (NEO1)": ("IDG", "04 03 FF E4 01 01 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 2 (NEO1)": ("IDG", "04 03 FF E4 01 A0 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 3 (NEO1)": ("IDG", "04 03 FF E4 01 A1 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 4 (NEO1)": ("IDG", "04 03 FF E4 01 A2 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 20 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 5 (NEO1)": ("IDG", "04 03 FF E4 01 A3 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 02 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 6C FF 00 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 6 (NEO1)": ("IDG", "04 03 FF E4 01 A4 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 7 (NEO1)": ("IDG", "04 03 FF E4 01 A5 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 8 (NEO1)": ("IDG", "04 03 FF E4 01 A6 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 9 (NEO1)": ("IDG", "04 03 FF E4 01 A7 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 F0 DF 81 2C 01 F0 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 10 (NEO1)": ("IDG", "04 03 FF E4 01 A8 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 A0 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 03 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 1D 08 44 FF 80 00 00 00 00 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 11 (NEO1)": ("IDG", "04 03 FF E4 01 A9 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 00 10 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 12 (NEO1)": ("IDG", "04 03 FF E4 01 AA 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 DF EE 0F 01 01", 5000),
    "Set Configurable Group 13 (NEO1)": ("IDG", "04 03 FF E4 01 AB 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable Group 14 (NEO1)": ("IDG", "04 03 FF E4 01 AC 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 11 DF EE 0F 01 01", 5000),
    "Set Configurable Group 15 (NEO1)": ("IDG", "04 03 FF E4 01 AD 9F 01 00 9F 40 05 00 00 00 00 00 9F 09 02 00 02 DF 81 17 01 00 DF 81 18 01 60 DF 81 19 01 08 DF 81 1A 03 9F 6A 04 DF 81 08 00 DF 60 00 DF 81 09 00 DF 62 00 DF 81 0A 00 DF 63 00 DF 81 0D 00 9F 1E 08 30 30 30 30 30 30 30 30 DF 81 1B 01 20 9F 6D 02 00 01 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 DF 81 1D 01 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 DF 81 23 06 00 00 00 01 00 00 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 DF 81 26 06 00 00 00 01 00 00 DF 81 1F 01 08 DF 81 20 05 00 00 00 00 00 DF 81 21 05 00 00 00 00 00 DF 81 22 05 00 00 00 00 00 9F 33 00 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 DF EE 0F 01 01", 5000),
    "Set Configurable AID 1 (NEO1)": ("IDG", "04 02 FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E8 01 02 FF E9 0F 02 00 01 02 01 A0 02 09 A1 02 17 A2 02 20 A3 FF EA 01 02 FF E3 01 74", 5000),
    "Set Configurable AID 2 (NEO1)": ("IDG", "04 02 FF E4 01 A4 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E5 01 10 FF E8 01 02 FF E9 0F 02 00 A4 02 01 A5 02 09 A6 02 17 A7 02 20 A8 FF EA 01 02 FF E3 01 74", 5000),
    "Set Configurable AID 3 (NEO1)": ("IDG", "04 02 FF E4 01 A9 9F 06 05 B0 12 34 56 78 FF E2 01 03 FF E1 01 01 FF E5 01 10 FF E8 01 02 FF E9 0F 02 00 A9 02 01 AA 02 09 AB 02 17 AC 02 20 AD FF EA 01 02 FF E3 01 74", 5000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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
i = 0
n = 0
platform = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CA102")
platform = yes_no("Is this NEO1 project?")

if result:
    log("--- Poll Mode")
    send("Poll Mode")
    result = wait("01 00", 3000)

if result:
    log("--- Set Configuration")

    if platform == YES:
        send("Set Configuration (NEO1)")

    if platform == NO:
        send("Set Configuration")
    result = wait("04 00", 3000)

if result:
    if platform == YES:
        n = 13

    if platform == NO:
        n = 15

    for i in range(1, n + 1):
        if result:
            log("--- Set Configurable Group %s" % i)

            if platform == YES:
                send("Set Configurable Group %s (NEO1)" % i)

            if platform == NO:
                send("Set Configurable Group %s" % i)
            result = wait("04 00", 3000)

if result:
    for i in range(1, 4):
        if result:
            log("--- Set Configurable AID %s" % i)

            if platform == YES:
                send("Set Configurable AID %s (NEO1)" % i)

            if platform == NO:
                send("Set Configurable AID %s" % i)
            result = wait("04 00", 3000)

if result:
    message("Click OK --> Tap 'Card 406# Contactless MC21 PPSE long'")
    log("--- 02-40")
    send("02-40")
    result = wait("02 23", 3500)

if not result:
    fail("Final result = FAILED")
summary()
