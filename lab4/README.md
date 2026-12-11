# CS Laboratory Works — Cryptography & Security

This repository contains the laboratory works for the **Computer Security / Cryptography** course at the **Technical University of Moldova (UTM)**, Faculty of Computers, Informatics and Microelectronics (FCIM).

- **Student:** Ilie Covali
- **Group:** FAF-243
- **Branch:** `main`

---

## Laboratory Work 4: Block Ciphers — Data Encryption Standard (DES)
Implementation, S-box substitution mechanics, and comprehensive analysis of the Data Encryption Standard (DES).

### Task 2.9 ($n \bmod 11 = 9 \bmod 11 = 9$): S-Box Evaluation $S_j(B_j)$ from $K_i \oplus E(R_{i-1})$
1. **Task Scope & Algorithm Mechanics:**
   - Evaluates round $i$ intermediate 48-bit vector $V = K_i \oplus E(R_{i-1})$.
   - Decomposes the 48-bit vector into 8 blocks $B_1, B_2, \dots, B_8$ of 6 bits each.
   - For chosen S-box index $j \in \{1, \dots, 8\}$, extracts block $B_j = b_1 b_2 b_3 b_4 b_5 b_6$.
   - **Row Index ($r \in [0, 3]$):** Formed by outer bits $b_1 b_6$ ($r = 2b_1 + b_6$).
   - **Column Index ($c \in [0, 15]$):** Formed by inner bits $b_2 b_3 b_4 b_5$ ($c = 8b_2 + 4b_3 + 2b_4 + b_5$).
   - **Substitution Result:** Retrieves 4-bit output $S_j(B_j) = S_j[r][c]$ from standard FIPS 46-3 matrix.
   - Displays full round context: evaluations for all 8 S-boxes ($S(B) \in \{0, 1\}^{32}$) and subsequent Permutation $P$ completion ($f(R_{i-1}, K_i) \in \{0, 1\}^{32}$).
2. **Execution Modes:**
   - **Mode 1 (Manual Input):** Direct entry of 48-bit string in binary or 12-digit hexadecimal format, plus selection of $j \in [1, 8]$.
   - **Mode 2 (Derive Input):** Computes $K_i \oplus E(R_{i-1})$ from individual components (48-bit round key $K_i$ and 32-bit half $R_{i-1}$ expanded via table $E$).
   - **Mode 3 (Random Generation):** Generates random 48-bit vector and random $j \in [1, 8]$.
   - **Mode 4 (NIST Test Vector):** Executes official FIPS-46 test vector Round 1 ($S_1(B_1)$ lookup).
3. **Defensive Input Validation:**
   - Strict size checks (enforcing 48 binary digits or 12 hex characters).
   - Bounds validation on S-box index ($1 \le j \le 8$).
   - Rejection of malformed characters with explicit user guidance.

---

## Project Structure

```
.
├── des_task.py                # Task 2.9 implementation & interactive CLI
├── generate_screenshots.py    # Automation script rendering terminal execution figures
├── pyproject.toml             # Python project metadata (managed with uv)
├── uv.lock                    # Dependency lockfile
├── README.md                  # Project documentation
└── report/
    ├── labreport.cls          # Custom university report document class
    ├── report.tex             # Full LaTeX report source
    ├── report.pdf             # Compiled lab report PDF
    ├── titlesec.sty           # LaTeX dependency
    └── images/                # Terminal execution and validation screenshot assets
        ├── des_test_vector.png
        ├── des_manual_hex.png
        ├── des_derive_mode.png
        ├── des_random_gen.png
        ├── des_invalid_vector.png
        └── des_invalid_j.png
```

---

## How to Run

### Requirements
- Python 3.10+ (managed via `uv` or standard Python)
- Dependencies: `pillow` (for screenshot generation)
- Optional for report compilation: TeX Live (`pdflatex`, `texlive-fontsrecommended`)

### Environment Setup

Using `uv`:
```bash
cd lab4
uv sync
```

### Running the Program

Interactive mode:
```bash
uv run python des_task.py
```
Or with standard Python:
```bash
python3 des_task.py
```

### Generating Terminal Screenshot Figures

```bash
uv run python generate_screenshots.py
```

### Compiling the LaTeX Report

```bash
cd report
pdflatex -interaction=nonstopmode report.tex
pdflatex -interaction=nonstopmode report.tex
```
