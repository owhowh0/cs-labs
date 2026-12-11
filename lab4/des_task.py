#!/usr/bin/env python3
"""
Laboratory Work No. 4 — Block Ciphers: Data Encryption Standard (DES)
Task 2.9: S-Box Substitution Analysis in Round i: Sj(Bj) from Ki + E(R_{i-1}) (48 bits)

Author: Ilie Covali (FAF-243)
Course: Cryptography & Security
Faculty of Computers, Informatics and Microelectronics (FCIM), UTM
"""

import random
import re
import sys

# ---------------------------------------------------------------------------
# Standard DES Tables (FIPS PUB 46-3)
# ---------------------------------------------------------------------------

EXPANSION_E = [
    32,  1,  2,  3,  4,  5,
     4,  5,  6,  7,  8,  9,
     8,  9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32,  1
]

S_BOXES = [
    # S1
    [
        [14,  4, 13,  1,  2, 15, 11,  8,  3, 10,  6, 12,  5,  9,  0,  7],
        [ 0, 15,  7,  4, 14,  2, 13,  1, 10,  6, 12, 11,  9,  5,  3,  8],
        [ 4,  1, 14,  8, 13,  6,  2, 11, 15, 12,  9,  7,  3, 10,  5,  0],
        [15, 12,  8,  2,  4,  9,  1,  7,  5, 11,  3, 14, 10,  0,  6, 13]
    ],
    # S2
    [
        [15,  1,  8, 14,  6, 11,  3,  4,  9,  7,  2, 13, 12,  0,  5, 10],
        [ 3, 13,  4,  7, 15,  2,  8, 14, 12,  0,  1, 10,  6,  9, 11,  5],
        [ 0, 14,  7, 11, 10,  4, 13,  1,  5,  8, 12,  6,  9,  3,  2, 15],
        [13,  8, 10,  1,  3, 15,  4,  2, 11,  6,  7, 12,  0,  5, 14,  9]
    ],
    # S3
    [
        [10,  0,  9, 14,  6,  3, 15,  5,  1, 13, 12,  7, 11,  4,  2,  8],
        [13,  7,  0,  9,  3,  4,  6, 10,  2,  8,  5, 14, 12, 11, 15,  1],
        [13,  6,  4,  9,  8, 15,  3,  0, 11,  1,  2, 12,  5, 10, 14,  7],
        [ 1, 10, 13,  0,  6,  9,  8,  7,  4, 15, 14,  3, 11,  5,  2, 12]
    ],
    # S4
    [
        [ 7, 13, 14,  3,  0,  6,  9, 10,  1,  2,  8,  5, 11, 12,  4, 15],
        [13,  8, 11,  5,  6, 15,  0,  3,  4,  7,  2, 12,  1, 10, 14,  9],
        [10,  6,  9,  0, 12, 11,  7, 13, 15,  1,  3, 14,  5,  2,  8,  4],
        [ 3, 15,  0,  6, 10,  1, 13,  8,  9,  4,  5, 11, 12,  7,  2, 14]
    ],
    # S5
    [
        [ 2, 12,  4,  1,  7, 10, 11,  6,  8,  5,  3, 15, 13,  0, 14,  9],
        [14, 11,  2, 12,  4,  7, 13,  1,  5,  0, 15, 10,  3,  9,  8,  6],
        [ 4,  2,  1, 11, 10, 13,  7,  8, 15,  9, 12,  5,  6,  3,  0, 14],
        [11,  8, 12,  7,  1, 14,  2, 13,  6, 15,  0,  9, 10,  4,  5,  3]
    ],
    # S6
    [
        [12,  1, 10, 15,  9,  2,  6,  8,  0, 13,  3,  4, 14,  7,  5, 11],
        [10, 15,  4,  2,  7, 12,  9,  5,  6,  1, 13, 14,  0, 11,  3,  8],
        [ 9, 14, 15,  5,  2,  8, 12,  3,  7,  0,  4, 10,  1, 13, 11,  6],
        [ 4,  3,  2, 12,  9,  5, 15, 10, 11, 14,  1,  7,  6,  0,  8, 13]
    ],
    # S7
    [
        [ 4, 11,  2, 14, 15,  0,  8, 13,  3, 12,  9,  7,  5, 10,  6,  1],
        [13,  0, 11,  7,  4,  9,  1, 10, 14,  3,  5, 12,  2, 15,  8,  6],
        [ 1,  4, 11, 13, 12,  3,  7, 14, 10, 15,  6,  8,  0,  5,  9,  2],
        [ 6, 11, 13,  8,  1,  4, 10,  7,  9,  5,  0, 15, 14,  2,  3, 12]
    ],
    # S8
    [
        [13,  2,  8,  4,  6, 15, 11,  1, 10,  9,  3, 14,  5,  0, 12,  7],
        [ 1, 15, 13,  8, 10,  3,  7,  4, 12,  5,  6, 11,  0, 14,  9,  2],
        [ 7, 11,  4,  1,  9, 12, 14,  2,  0,  6, 10, 13, 15,  3,  5,  8],
        [ 2,  1, 14,  7,  4, 10,  8, 13, 15, 12,  9,  0,  3,  5,  6, 11]
    ]
]

PERMUTATION_P = [
    16,  7, 20, 21,
    29, 12, 28, 17,
     1, 15, 23, 26,
     5, 18, 31, 10,
     2,  8, 24, 14,
    32, 27,  3,  9,
    19, 13, 30,  6,
    22, 11,  4, 25
]

# ---------------------------------------------------------------------------
# Helper Bitwise and Formatting Functions
# ---------------------------------------------------------------------------

def permute(bits: str, table: list) -> str:
    """Permute bits according to 1-based table indices."""
    return "".join(bits[i - 1] for i in table)


def xor_bits(a: str, b: str) -> str:
    """Bitwise XOR between two equal-length binary strings."""
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def hex_to_bits(hex_str: str, expected_len: int) -> str:
    """Convert hexadecimal string to zero-padded binary string."""
    clean_hex = hex_str.strip().replace(" ", "").replace("0x", "").upper()
    val = int(clean_hex, 16)
    return f"{val:0{expected_len}b}"


def bits_to_hex(bits: str) -> str:
    """Convert binary string to uppercase hexadecimal string."""
    nibbles = [bits[i:i + 4] for i in range(0, len(bits), 4)]
    return "".join(f"{int(n, 2):X}" for n in nibbles)


def format_blocks(bits: str, block_size: int = 6) -> str:
    """Format binary string into spaced blocks of block_size."""
    return " ".join(bits[i:i + block_size] for i in range(0, len(bits), block_size))


# ---------------------------------------------------------------------------
# S-Box Substitution Core Logic
# ---------------------------------------------------------------------------

def evaluate_sbox(j: int, block_6bit: str):
    """
    Evaluate single S-box Sj on 6-bit block Bj = b1 b2 b3 b4 b5 b6.
    Returns: (row, col, value_dec, value_bits, value_hex)
    """
    b1 = block_6bit[0]
    b2 = block_6bit[1]
    b3 = block_6bit[2]
    b4 = block_6bit[3]
    b5 = block_6bit[4]
    b6 = block_6bit[5]

    row_bits = b1 + b6
    col_bits = b2 + b3 + b4 + b5

    row = int(row_bits, 2)
    col = int(col_bits, 2)

    val = S_BOXES[j - 1][row][col]
    val_bits = f"{val:04b}"
    val_hex = f"{val:X}"

    return row, col, val, val_bits, val_hex


def print_sbox_table(j: int, active_row: int = None, active_col: int = None):
    """Print the 4x16 S-box matrix with row/column headers and highlight."""
    sbox = S_BOXES[j - 1]
    print(f"\nS-Box S{j} Substitution Matrix (4 rows x 16 columns):")
    header = "Row \\ Col |" + "".join(f" {c:2d} " for c in range(16))
    sep = "----------+" + "-" * (16 * 4)
    print(header)
    print(sep)
    for r in range(4):
        row_str = f"  {r:1d} (0b{r:02b}) |"
        for c in range(16):
            cell = sbox[r][c]
            if active_row == r and active_col == c:
                row_str += f"[{cell:2d}]"
            else:
                row_str += f" {cell:2d} "
        print(row_str)
    print(sep)


def run_task_2_9(xor_vector_48: str, target_j: int):
    """
    Execute Task 2.9:
    Input: 48-bit string representing Ki + E(R_{i-1})
    Determine Sj(Bj) for given j.
    """
    print("\n" + "=" * 68)
    print("  DES Task 2.9 Execution: S-Box Evaluation Sj(Bj)")
    print("=" * 68)

    # 1. Display 48-bit input
    hex_repr = bits_to_hex(xor_vector_48)
    print(f"\n[Step 1] Input 48-bit Vector (Ki + E(Ri-1)):")
    print(f"  Hexadecimal : 0x{hex_repr}")
    print(f"  Binary (raw): {xor_vector_48}")
    print(f"  Grouped (8x6): {format_blocks(xor_vector_48, 6)}")

    # 2. Partition into 8 blocks
    blocks = [xor_vector_48[i:i + 6] for i in range(0, 48, 6)]
    print(f"\n[Step 2] Decomposition into 8 Blocks of 6 Bits (B1..B8):")
    for idx, blk in enumerate(blocks, 1):
        marker = " <== Target Block Bj" if idx == target_j else ""
        print(f"  B{idx} = {blk}{marker}")

    # 3. Focus on block Bj
    target_block = blocks[target_j - 1]
    b1, b2, b3, b4, b5, b6 = tuple(target_block)
    row_bits = b1 + b6
    col_bits = b2 + b3 + b4 + b5
    row, col, val_dec, val_bits, val_hex = evaluate_sbox(target_j, target_block)

    print(f"\n[Step 3] Structure and Bit Extraction for B{target_j}:")
    print(f"  Block B{target_j}         : {target_block} (b1={b1}, b2={b2}, b3={b3}, b4={b4}, b5={b5}, b6={b6})")
    print(f"  Outer Bits (b1, b6): '{b1}' + '{b6}' = '{row_bits}' -> Row index r    = {row} (decimal)")
    print(f"  Inner Bits (b2..b5): '{col_bits}'       -> Column index c = {col:2d} (decimal)")

    # 4. Display S-box table with highlighted target cell
    print_sbox_table(target_j, active_row=row, active_col=col)
    print(f"  Selected Element : S{target_j}[row={row}][col={col}] = {val_dec} (decimal)")

    # 5. Output Result
    print(f"\n[Step 4] Final Substitution Result for S{target_j}(B{target_j}):")
    print(f"  S{target_j}(B{target_j}) [Decimal]     : {val_dec}")
    print(f"  S{target_j}(B{target_j}) [4-bit Binary]: {val_bits}")
    print(f"  S{target_j}(B{target_j}) [Hexadecimal] : 0x{val_hex}")

    # 6. Complete Feistel Round Context (All 8 S-Boxes + P-Box)
    all_sbox_bits = []
    print(f"\n[Step 5] Full Round Context (All S-Boxes S1(B1)..S8(B8)):")
    for idx, blk in enumerate(blocks, 1):
        r_idx, c_idx, v_dec, v_bits, v_hex = evaluate_sbox(idx, blk)
        all_sbox_bits.append(v_bits)
        flag = " *" if idx == target_j else ""
        print(f"  S{idx}(B{idx}): Block={blk} -> r={r_idx}, c={c_idx:2d} -> S{idx}[{r_idx}][{c_idx:2d}] = {v_dec:2d} (0b{v_bits}, 0x{v_hex}){flag}")

    s_out_32 = "".join(all_sbox_bits)
    p_out_32 = permute(s_out_32, PERMUTATION_P)

    print(f"\n  Combined 32-bit S-Box Output : {s_out_32}")
    print(f"  Hexadecimal S-Box Output     : 0x{bits_to_hex(s_out_32)}")
    print(f"  After Permutation P (f out)  : {p_out_32}")
    print(f"  Hexadecimal f(R_{{i-1}}, Ki)  : 0x{bits_to_hex(p_out_32)}")


# ---------------------------------------------------------------------------
# Validation Routines
# ---------------------------------------------------------------------------

def validate_48bit_string(raw_input: str) -> str:
    """Validate and clean 48-bit input (binary or hex)."""
    cleaned = raw_input.strip().replace(" ", "").upper()
    if not cleaned:
        print("Error: Input string cannot be empty.")
        return None

    # Check if 12-char hex
    if len(cleaned) == 12 and all(c in "0123456789ABCDEF" for c in cleaned):
        return hex_to_bits(cleaned, 48)

    # Check if 48-char binary
    if len(cleaned) == 48 and all(c in "01" for c in cleaned):
        return cleaned

    print(f"Error: Invalid 48-bit vector '{raw_input}'!")
    print("Expected: exactly 48 binary digits ('0'/'1') or 12 hexadecimal characters (0-9, A-F).")
    return None


def validate_index_j(raw_input: str) -> int:
    """Validate S-box index j in range 1..8."""
    try:
        val = int(raw_input.strip())
        if 1 <= val <= 8:
            return val
        print(f"Error: S-box index {val} is out of bounds! Must be an integer between 1 and 8.")
        return None
    except ValueError:
        print(f"Error: Invalid S-box index '{raw_input}'! Must be an integer between 1 and 8.")
        return None


def validate_32bit_string(raw_input: str) -> str:
    """Validate and clean 32-bit input (binary or hex)."""
    cleaned = raw_input.strip().replace(" ", "").upper()
    if len(cleaned) == 8 and all(c in "0123456789ABCDEF" for c in cleaned):
        return hex_to_bits(cleaned, 32)
    if len(cleaned) == 32 and all(c in "01" for c in cleaned):
        return cleaned
    print("Error: Expected 32 binary bits or 8 hex characters for R_{i-1}.")
    return None


# ---------------------------------------------------------------------------
# Interactive Menu and Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 68)
    print("  Laboratory Work No. 4: DES Algorithm — S-Box Evaluation (Task 2.9)")
    print("=" * 68)
    print("Choose operation mode:")
    print("1. Manual Input: Direct 48-bit string (binary or 12 hex chars)")
    print("2. Derive Input: Compute Ki + E(Ri-1) from 48-bit Ki and 32-bit Ri-1")
    print("3. Random Generation: Generate random 48-bit vector & random j")
    print("4. Standard FIPS-46 Test Vector Demonstration (Round 1)")

    choice = input("Select mode (1/2/3/4): ").strip()

    if choice == "1":
        raw = input("Enter 48-bit vector (binary or 12 hex chars): ").strip()
        bits_48 = validate_48bit_string(raw)
        if bits_48 is None:
            return
        raw_j = input("Enter S-box index j (1-8): ").strip()
        target_j = validate_index_j(raw_j)
        if target_j is None:
            return
        run_task_2_9(bits_48, target_j)

    elif choice == "2":
        raw_k = input("Enter round key Ki (48-bit binary or 12 hex chars): ").strip()
        ki_bits = validate_48bit_string(raw_k)
        if ki_bits is None:
            return
        raw_r = input("Enter right half Ri-1 (32-bit binary or 8 hex chars): ").strip()
        ri_bits = validate_32bit_string(raw_r)
        if ri_bits is None:
            return
        raw_j = input("Enter S-box index j (1-8): ").strip()
        target_j = validate_index_j(raw_j)
        if target_j is None:
            return

        er_bits = permute(ri_bits, EXPANSION_E)
        xor_vector = xor_bits(ki_bits, er_bits)
        print(f"\n[Derivation]")
        print(f"  Ri-1 (32 bits)       : {ri_bits} (0x{bits_to_hex(ri_bits)})")
        print(f"  E(Ri-1) (48 bits)    : {er_bits} (0x{bits_to_hex(er_bits)})")
        print(f"  Ki (48 bits)         : {ki_bits} (0x{bits_to_hex(ki_bits)})")
        print(f"  Ki + E(Ri-1) (XOR)   : {xor_vector} (0x{bits_to_hex(xor_vector)})")
        run_task_2_9(xor_vector, target_j)

    elif choice == "3":
        bits_48 = "".join(random.choice("01") for _ in range(48))
        target_j = random.randint(1, 8)
        print(f"\n[Generated Random Input]")
        print(f"  Generated 48-bit string : {bits_48} (0x{bits_to_hex(bits_48)})")
        print(f"  Selected S-box index j  : {target_j}")
        run_task_2_9(bits_48, target_j)

    elif choice == "4":
        # Standard test vector round 1:
        # Key = 133457799BBCDFF1, Plaintext = 0123456789ABCDEF
        # K1 = 1B02EFFC7072, R0 = F0AAF0AA, E(R0) = 7A15557A1555
        # K1 + E(R0) = 6117BA866527
        bits_48 = "011000010001011110111010100001100110010100100111"
        target_j = 1
        print("\n[Standard FIPS-46 Test Vector — Round 1]")
        print("  Key       : 0x133457799BBCDFF1")
        print("  Plaintext : 0x0123456789ABCDEF")
        print("  R0        : 0xF0AAF0AA")
        print("  E(R0)     : 0x7A15557A1555")
        print("  K1        : 0x1B02EFFC7072")
        print(f"  K1+E(R0)  : 0x6117BA866527")
        print(f"  Selected S-box index j: {target_j}")
        run_task_2_9(bits_48, target_j)

    else:
        print("Error: Invalid selection! Please choose 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
