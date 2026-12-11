#!/usr/bin/env python3
"""
Automation script to render terminal execution figures for Laboratory Work No. 4.
Renders high-resolution terminal captures with Catppuccin Mocha theme.
"""

import os
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/share/fonts/TTF/MesloLGMNerdFontMono-Regular.ttf"
FONT_SIZE = 14
LINE_HEIGHT = 22
PADDING_X = 24
PADDING_Y = 16
HEADER_HEIGHT = 38

# Color Palette (Catppuccin Mocha)
BG_COLOR = (30, 30, 46, 255)         # Base
HEADER_BG = (24, 24, 37, 255)        # Mantle
TEXT_MAIN = (205, 214, 244)         # Text
TEXT_PROMPT = (166, 227, 161)       # Green
TEXT_CMD = (137, 220, 235)          # Cyan
TEXT_INPUT = (249, 226, 175)        # Yellow
TEXT_LABEL = (180, 190, 254)        # Lavender
TEXT_RESULT = (166, 227, 161)       # Green
TEXT_ERROR = (243, 139, 168)        # Red
TEXT_GRID = (147, 153, 178)         # Overlay0
TEXT_GRID_BORDER = (108, 112, 134)  # Surface2
TITLE_COLOR = (166, 173, 200, 255)  # Subtext0


def render_terminal(title: str, lines: list, output_path: str):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    # Compute required width
    max_len = 0
    for line_parts in lines:
        total_len = sum(len(part[0]) for part in line_parts)
        if total_len > max_len:
            max_len = total_len

    char_width = 8.5
    width = max(int(max_len * char_width) + PADDING_X * 2, 740)
    height = HEADER_HEIGHT + PADDING_Y * 2 + len(lines) * LINE_HEIGHT

    img = Image.new("RGBA", (width, height), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Window header background
    draw.rectangle([(0, 0), (width, HEADER_HEIGHT)], fill=HEADER_BG)

    # Window control buttons
    draw.ellipse([(14, 13), (26, 25)], fill=(243, 139, 168, 255))  # Red
    draw.ellipse([(34, 13), (46, 25)], fill=(249, 226, 175, 255))  # Yellow
    draw.ellipse([(54, 13), (66, 25)], fill=(166, 227, 161, 255))  # Green

    # Window title centered
    title_bbox = draw.textbbox((0, 0), title, font=font)
    title_w = title_bbox[2] - title_bbox[0]
    draw.text(((width - title_w) // 2, 10), title, fill=TITLE_COLOR, font=font)

    # Render lines
    y = HEADER_HEIGHT + PADDING_Y
    for line_parts in lines:
        x = PADDING_X
        for text, color in line_parts:
            draw.text((x, y), text, fill=color, font=font)
            bbox = draw.textbbox((x, y), text, font=font)
            x += (bbox[2] - bbox[0])
        y += LINE_HEIGHT

    # Save output PNG
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG")
    print(f"Generated: {output_path}")


def main():
    img_dir = "report/images"
    os.makedirs(img_dir, exist_ok=True)

    # -----------------------------------------------------------------------
    # 1. Standard FIPS-46 Test Vector Demonstration (Round 1, S1)
    # -----------------------------------------------------------------------
    lines_test_vec = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("====================================================================", TEXT_GRID)],
        [("  Laboratory Work No. 4: DES Algorithm — S-Box Evaluation (Task 2.9)", TEXT_LABEL)],
        [("====================================================================", TEXT_GRID)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("4", TEXT_INPUT)],
        [("[Standard FIPS-46 Test Vector — Round 1]", TEXT_LABEL)],
        [("  Key       : 0x133457799BBCDFF1", TEXT_MAIN)],
        [("  Plaintext : 0x0123456789ABCDEF", TEXT_MAIN)],
        [("  R0        : 0xF0AAF0AA  |  E(R0): 0x7A15557A1555", TEXT_MAIN)],
        [("  K1        : 0x1B02EFFC7072", TEXT_MAIN)],
        [("  K1+E(R0)  : 0x6117BA866527", TEXT_INPUT)],
        [("  Selected S-box index j: 1", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("[Step 1] Input 48-bit Vector (Ki + E(Ri-1)):", TEXT_LABEL)],
        [("  Hexadecimal : 0x6117BA866527", TEXT_RESULT)],
        [("  Binary (raw): 011000010001011110111010100001100110010100100111", TEXT_MAIN)],
        [("  Grouped (8x6): 011000 010001 011110 111010 100001 100110 010100 100111", TEXT_MAIN)],
        [("", TEXT_MAIN)],
        [("[Step 2] Decomposition into 8 Blocks of 6 Bits (B1..B8):", TEXT_LABEL)],
        [("  B1 = 011000 <== Target Block Bj", TEXT_INPUT)],
        [("  B2 = 010001  |  B3 = 011110  |  B4 = 111010", TEXT_GRID)],
        [("  B5 = 100001  |  B6 = 100110  |  B7 = 010100  |  B8 = 100111", TEXT_GRID)],
        [("", TEXT_MAIN)],
        [("[Step 3] Structure and Bit Extraction for B1:", TEXT_LABEL)],
        [("  Block B1         : 011000 (b1=0, b2=1, b3=1, b4=0, b5=0, b6=0)", TEXT_MAIN)],
        [("  Outer Bits (b1, b6): '0' + '0' = '00' -> Row index r    = 0 (decimal)", TEXT_INPUT)],
        [("  Inner Bits (b2..b5): '1100'       -> Column index c = 12 (decimal)", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("S-Box S1 Substitution Matrix (4 rows x 16 columns):", TEXT_LABEL)],
        [("Row \\ Col |  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15", TEXT_GRID_BORDER)],
        [("----------+----------------------------------------------------------------", TEXT_GRID_BORDER)],
        [("  0 (0b00) | 14   4  13   1   2  15  11   8   3  10   6  12 [ 5]  9   0   7", TEXT_MAIN)],
        [("  1 (0b01) |  0  15   7   4  14   2  13   1  10   6  12  11   9   5   3   8", TEXT_GRID)],
        [("  2 (0b10) |  4   1  14   8  13   6   2  11  15  12   9   7   3  10   5   0", TEXT_GRID)],
        [("  3 (0b11) | 15  12   8   2   4   9   1   7   5  11   3  14  10   0   6  13", TEXT_GRID)],
        [("----------+----------------------------------------------------------------", TEXT_GRID_BORDER)],
        [("  Selected Element : S1[row=0][col=12] = 5 (decimal)", TEXT_RESULT)],
        [("", TEXT_MAIN)],
        [("[Step 4] Final Substitution Result for S1(B1):", TEXT_LABEL)],
        [("  S1(B1) [Decimal]     : 5", TEXT_RESULT)],
        [("  S1(B1) [4-bit Binary]: 0101", TEXT_RESULT)],
        [("  S1(B1) [Hexadecimal] : 0x5", TEXT_RESULT)],
        [("", TEXT_MAIN)],
        [("[Step 5] Full Round Context (All S-Boxes & P-Box):", TEXT_LABEL)],
        [("  Combined 32-bit S-Box Output : 01011100100000101011010110010111 (0x5C82B597)", TEXT_MAIN)],
        [("  After Permutation P (f out)  : 00100011010010101010100110111011 (0x234AA9BB)", TEXT_RESULT)],
    ]
    render_terminal("des_task.py — Standard Test Vector (Round 1, S1)", lines_test_vec, f"{img_dir}/des_test_vector.png")

    # -----------------------------------------------------------------------
    # 2. Manual Input Mode (Hexadecimal Input, Target S4)
    # -----------------------------------------------------------------------
    lines_manual = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("====================================================================", TEXT_GRID)],
        [("  Laboratory Work No. 4: DES Algorithm — S-Box Evaluation (Task 2.9)", TEXT_LABEL)],
        [("====================================================================", TEXT_GRID)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("1", TEXT_INPUT)],
        [("Enter 48-bit vector (binary or 12 hex chars): ", TEXT_MAIN), ("6117BA866527", TEXT_INPUT)],
        [("Enter S-box index j (1-8): ", TEXT_MAIN), ("4", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("[Step 1] Input 48-bit Vector (Ki + E(Ri-1)):", TEXT_LABEL)],
        [("  Hexadecimal : 0x6117BA866527", TEXT_RESULT)],
        [("  Binary (raw): 011000010001011110111010100001100110010100100111", TEXT_MAIN)],
        [("", TEXT_MAIN)],
        [("[Step 2] Decomposition into 8 Blocks of 6 Bits (B1..B8):", TEXT_LABEL)],
        [("  B1 = 011000  |  B2 = 010001  |  B3 = 011110", TEXT_GRID)],
        [("  B4 = 111010 <== Target Block Bj", TEXT_INPUT)],
        [("  B5 = 100001  |  B6 = 100110  |  B7 = 010100  |  B8 = 100111", TEXT_GRID)],
        [("", TEXT_MAIN)],
        [("[Step 3] Structure and Bit Extraction for B4:", TEXT_LABEL)],
        [("  Block B4         : 111010 (b1=1, b2=1, b3=1, b4=0, b5=1, b6=0)", TEXT_MAIN)],
        [("  Outer Bits (b1, b6): '1' + '0' = '10' -> Row index r    = 2 (decimal)", TEXT_INPUT)],
        [("  Inner Bits (b2..b5): '1101'       -> Column index c = 13 (decimal)", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("S-Box S4 Substitution Matrix (4 rows x 16 columns):", TEXT_LABEL)],
        [("Row \\ Col |  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15", TEXT_GRID_BORDER)],
        [("----------+----------------------------------------------------------------", TEXT_GRID_BORDER)],
        [("  0 (0b00) |  7  13  14   3   0   6   9  10   1   2   8   5  11  12   4  15", TEXT_GRID)],
        [("  1 (0b01) | 13   8  11   5   6  15   0   3   4   7   2  12   1  10  14   9", TEXT_GRID)],
        [("  2 (0b10) | 10   6   9   0  12  11   7  13  15   1   3  14   5 [ 2]  8   4", TEXT_MAIN)],
        [("  3 (0b11) |  3  15   0   6  10   1  13   8   9   4   5  11  12   7   2  14", TEXT_GRID)],
        [("----------+----------------------------------------------------------------", TEXT_GRID_BORDER)],
        [("  Selected Element : S4[row=2][col=13] = 2 (decimal)", TEXT_RESULT)],
        [("", TEXT_MAIN)],
        [("[Step 4] Final Substitution Result for S4(B4):", TEXT_LABEL)],
        [("  S4(B4) [Decimal]     : 2", TEXT_RESULT)],
        [("  S4(B4) [4-bit Binary]: 0010", TEXT_RESULT)],
        [("  S4(B4) [Hexadecimal] : 0x2", TEXT_RESULT)],
    ]
    render_terminal("des_task.py — Manual Hex Input (Target S4)", lines_manual, f"{img_dir}/des_manual_hex.png")

    # -----------------------------------------------------------------------
    # 3. Derive Mode (Ki and Ri-1 via E-Box)
    # -----------------------------------------------------------------------
    lines_derive = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("2", TEXT_INPUT)],
        [("Enter round key Ki (48-bit binary or 12 hex chars): ", TEXT_MAIN), ("1B02EFFC7072", TEXT_INPUT)],
        [("Enter right half Ri-1 (32-bit binary or 8 hex chars): ", TEXT_MAIN), ("F0AAF0AA", TEXT_INPUT)],
        [("Enter S-box index j (1-8): ", TEXT_MAIN), ("2", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("[Derivation]", TEXT_LABEL)],
        [("  Ri-1 (32 bits)       : 11110000101010101111000010101010 (0xF0AAF0AA)", TEXT_MAIN)],
        [("  E(Ri-1) (48 bits)    : 011110100001010101010101011110100001010101010101 (0x7A15557A1555)", TEXT_MAIN)],
        [("  Ki (48 bits)         : 000110110000001011101111111111000111000001110010 (0x1B02EFFC7072)", TEXT_MAIN)],
        [("  Ki + E(Ri-1) (XOR)   : 011000010001011110111010100001100110010100100111 (0x6117BA866527)", TEXT_RESULT)],
        [("", TEXT_MAIN)],
        [("[Step 3] Structure and Bit Extraction for B2:", TEXT_LABEL)],
        [("  Block B2         : 010001 (b1=0, b2=1, b3=0, b4=0, b5=0, b6=1)", TEXT_MAIN)],
        [("  Outer Bits (b1, b6): '0' + '1' = '01' -> Row index r    = 1 (decimal)", TEXT_INPUT)],
        [("  Inner Bits (b2..b5): '1000'       -> Column index c =  8 (decimal)", TEXT_INPUT)],
        [("  Selected Element : S2[row=1][col=8] = 12 (decimal, 0b1100, 0xC)", TEXT_RESULT)],
    ]
    render_terminal("des_task.py — Derive Mode (E-Box and XOR)", lines_derive, f"{img_dir}/des_derive_mode.png")

    # -----------------------------------------------------------------------
    # 4. Random Generation Mode
    # -----------------------------------------------------------------------
    lines_random = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("3", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("[Generated Random Input]", TEXT_LABEL)],
        [("  Generated 48-bit string : 101101001110110010010111011000111101100010101101 (0xB4EC9763D8AD)", TEXT_INPUT)],
        [("  Selected S-box index j  : 5", TEXT_INPUT)],
        [("", TEXT_MAIN)],
        [("[Step 3] Structure and Bit Extraction for B5:", TEXT_LABEL)],
        [("  Block B5         : 011000 (b1=0, b2=1, b3=1, b4=0, b5=0, b6=0)", TEXT_MAIN)],
        [("  Outer Bits (b1, b6): '0' + '0' = '00' -> Row index r    = 0 (decimal)", TEXT_INPUT)],
        [("  Inner Bits (b2..b5): '1100'       -> Column index c = 12 (decimal)", TEXT_INPUT)],
        [("  Selected Element : S5[row=0][col=12] = 13 (decimal)", TEXT_RESULT)],
        [("  S5(B5) [Decimal]     : 13", TEXT_RESULT)],
        [("  S5(B5) [4-bit Binary]: 1101", TEXT_RESULT)],
        [("  S5(B5) [Hexadecimal] : 0xD", TEXT_RESULT)],
    ]
    render_terminal("des_task.py — Random Generation Mode", lines_random, f"{img_dir}/des_random_gen.png")

    # -----------------------------------------------------------------------
    # 5. Validation Error: Invalid 48-bit Vector
    # -----------------------------------------------------------------------
    lines_val_vector = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("1", TEXT_INPUT)],
        [("Enter 48-bit vector (binary or 12 hex chars): ", TEXT_MAIN), ("12345XYZ", TEXT_INPUT)],
        [("Error: Invalid 48-bit vector '12345XYZ'!", TEXT_ERROR)],
        [("Expected: exactly 48 binary digits ('0'/'1') or 12 hexadecimal characters (0-9, A-F).", (249, 226, 175))],
    ]
    render_terminal("des_task.py — Validation: Invalid Vector", lines_val_vector, f"{img_dir}/des_invalid_vector.png")

    # -----------------------------------------------------------------------
    # 6. Validation Error: S-Box Index Out of Bounds
    # -----------------------------------------------------------------------
    lines_val_j = [
        [("ilie@archlinux:~/CS/lab4$ ", TEXT_PROMPT), ("python3 des_task.py", TEXT_CMD)],
        [("Choose operation mode:", TEXT_MAIN)],
        [("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)", TEXT_MAIN)],
        [("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1", TEXT_MAIN)],
        [("3. Random Generation: Generate random 48-bit vector & random j", TEXT_MAIN)],
        [("4. Standard FIPS-46 Test Vector Demonstration (Round 1)", TEXT_MAIN)],
        [("Select mode (1/2/3/4): ", TEXT_MAIN), ("1", TEXT_INPUT)],
        [("Enter 48-bit vector (binary or 12 hex chars): ", TEXT_MAIN), ("6117BA866527", TEXT_INPUT)],
        [("Enter S-box index j (1-8): ", TEXT_MAIN), ("9", TEXT_INPUT)],
        [("Error: S-box index 9 is out of bounds! Must be an integer between 1 and 8.", TEXT_ERROR)],
    ]
    render_terminal("des_task.py — Validation: Index Out of Bounds", lines_val_j, f"{img_dir}/des_invalid_j.png")


if __name__ == "__main__":
    main()
