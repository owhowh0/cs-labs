#!/usr/bin/env python3
"""
Laboratory Work No. 4 — Block Ciphers: Data Encryption Standard (DES)
Manim Animation: Step-by-Step Encryption of "hello" with Key "MYSECRET"

How to render with uv (no extra project files needed):
    uv run --no-project --with manim manim -pqh des_animation.py DESHelloAnimation
Quick preview render (480p):
    uv run --no-project --with manim manim -pql des_animation.py DESHelloAnimation

Every hex value, bit, key schedule, S-box lookup, and ciphertext displayed in
this animation is computed live using genuine FIPS 46-3 DES math (reusing the
tables and helpers already built in des_task.py).
"""

import sys
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    Indicate,
    Line,
    MarkupText,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    Text,
    Transform,
    VGroup,
    Write,
    config,
)

# Make sure Python can always find sibling des_task.py even if Manim runs from
# a different working directory.
LAB4_DIR = Path(__file__).resolve().parent
if str(LAB4_DIR) not in sys.path:
    sys.path.insert(0, str(LAB4_DIR))

# Reuse EXPANSION_E, S_BOXES, PERMUTATION_P, and bit helpers from des_task.py
# instead of duplicating FIPS tables.
import des_task  # noqa: E402


# ---------------------------------------------------------------------------
# Catppuccin Mocha Color Palette (matches lab4 screenshots and report)
# ---------------------------------------------------------------------------
BG_BASE = "#1E1E2E"
BG_MANTLE = "#181825"
BG_SURFACE = "#313244"
BORDER_MUTED = "#45475A"
TEXT_MAIN = "#CDD6F4"
TEXT_SUB = "#A6ADC8"
C_LEFT = "#89B4FA"     # Blue   -> Plaintext & Left half L
C_RIGHT = "#FAB387"    # Peach  -> Right half R & Padding
C_KEY = "#F9E2AF"      # Yellow -> Secret key K & Comments badge
C_SBOX = "#CBA6F7"     # Mauve  -> f-box, S-boxes, permutations
C_CYAN = "#89DCEB"     # Sky    -> Inner S-box bits (column)
C_PINK = "#F38BA8"     # Red    -> Outer S-box bits (row) & XOR
C_GREEN = "#A6E3A1"    # Green  -> Ciphertext & final answers

FONT_UI = "DejaVu Sans"
FONT_MONO = "DejaVu Sans Mono"


# ---------------------------------------------------------------------------
# Remaining Standard DES Tables (FIPS PUB 46-3)
# (Expansion E, S-Boxes 1..8, and P-Box are imported from des_task.py)
# ---------------------------------------------------------------------------

# Initial Permutation (IP): shuffles the 64 input bits before splitting into L0 | R0.
# Purely a 1970s hardware wiring layout — adds zero cryptographic security.
IP_TABLE = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17,  9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7,
]

# Final Permutation (IP^-1): exact inverse of IP applied after round 16.
IP_INV_TABLE = [
    40,  8, 48, 16, 56, 24, 64, 32,
    39,  7, 47, 15, 55, 23, 63, 31,
    38,  6, 46, 14, 54, 22, 62, 30,
    37,  5, 45, 13, 53, 21, 61, 29,
    36,  4, 44, 12, 52, 20, 60, 28,
    35,  3, 43, 11, 51, 19, 59, 27,
    34,  2, 42, 10, 50, 18, 58, 26,
    33,  1, 41,  9, 49, 17, 57, 25,
]

# Permuted Choice 1 (PC-1): drops every 8th bit (bits 8, 16, ..., 64) used for
# parity error checking, shrinking the 64-bit key down to 56 real secret bits.
PC1_TABLE = [
    57, 49, 41, 33, 25, 17,  9,
     1, 58, 50, 42, 34, 26, 18,
    10,  2, 59, 51, 43, 35, 27,
    19, 11,  3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
     7, 62, 54, 46, 38, 30, 22,
    14,  6, 61, 53, 45, 37, 29,
    21, 13,  5, 28, 20, 12,  4,
]

# Permuted Choice 2 (PC-2): picks 48 bits out of the rotated 56-bit key (C + D)
# to form each round's subkey Ki.
PC2_TABLE = [
    14, 17, 11, 24,  1,  5,
     3, 28, 15,  6, 21, 10,
    23, 19, 12,  4, 26,  8,
    16,  7, 27, 20, 13,  2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32,
]

# Number of left bit-rotations applied to C and D before generating K1..K16.
# Notice total shifts = 28 -> after 16 rounds C16 == C0 and D16 == D0!
KEY_SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]


# ---------------------------------------------------------------------------
# Complete DES Engine (produces an inspectable trace for the animation)
# ---------------------------------------------------------------------------

def pkcs7_pad_8(data: bytes) -> bytes:
    """
    Pad input bytes to an exact multiple of 8 bytes (64 bits) using PKCS#7.
    For "hello" (5 bytes), 3 bytes are missing -> append b"\\x03\\x03\\x03".
    """
    pad_len = 8 - (len(data) % 8)
    return data + bytes([pad_len] * pad_len)


def generate_round_keys(key_bits_64: str) -> dict:
    """Run DES Key Schedule and return C0, D0, and all 16 round keys K1..K16."""
    # Step 1: Drop parity bits with PC-1 (64 bits -> 56 bits)
    k56 = des_task.permute(key_bits_64, PC1_TABLE)
    c, d = k56[:28], k56[28:]
    c0, d0 = c, d

    subkeys = []
    for shift in KEY_SHIFTS:
        # Left circular shift both 28-bit halves independently
        c = c[shift:] + c[:shift]
        d = d[shift:] + d[:shift]
        # Compress 56 -> 48 bits using PC-2
        subkeys.append(des_task.permute(c + d, PC2_TABLE))

    return {"k56": k56, "c0": c0, "d0": d0, "subkeys": subkeys}


def des_encrypt_trace(plaintext_hex: str, key_hex: str) -> dict:
    """
    Encrypt one 64-bit block and record every intermediate value so the
    animation shows 100% real DES numbers at every step.
    """
    pt_bits = des_task.hex_to_bits(plaintext_hex, 64)
    key_bits = des_task.hex_to_bits(key_hex, 64)
    ks = generate_round_keys(key_bits)

    # Initial Permutation IP -> split into 32-bit L0 and R0
    ip_bits = des_task.permute(pt_bits, IP_TABLE)
    left, right = ip_bits[:32], ip_bits[32:]

    rounds = []
    for idx, ki in enumerate(ks["subkeys"], start=1):
        # 1. Expand R_{i-1} from 32 bits -> 48 bits so sizes match Ki
        er = des_task.permute(right, des_task.EXPANSION_E)
        # 2. Mix expanded right half with round key Ki using XOR
        xor_48 = des_task.xor_bits(ki, er)
        # 3. Chop into 8 chunks of 6 bits and look up each in S1..S8
        sbox_details = []
        s_out_chunks = []
        for j in range(1, 9):
            b_6 = xor_48[(j - 1) * 6 : j * 6]
            row, col, val_dec, val_bits, val_hex = des_task.evaluate_sbox(j, b_6)
            sbox_details.append((b_6, row, col, val_dec, val_bits, val_hex))
            s_out_chunks.append(val_bits)
        s_out_32 = "".join(s_out_chunks)
        # 4. Shuffle the 32 S-box output bits via P-box -> output of f(R, K)
        f_out = des_task.permute(s_out_32, des_task.PERMUTATION_P)

        # Feistel step: L_i = R_{i-1}, R_i = L_{i-1} XOR f(R_{i-1}, K_i)
        next_left = right
        next_right = des_task.xor_bits(left, f_out)

        rounds.append({
            "round": idx,
            "l_in": left,
            "r_in": right,
            "k": ki,
            "er": er,
            "xor_48": xor_48,
            "sboxes": sbox_details,
            "s_out_32": s_out_32,
            "f_out": f_out,
            "l_out": next_left,
            "r_out": next_right,
        })
        left, right = next_left, next_right

    # After Round 16: swap Left and Right (R16 || L16) before applying IP^-1
    pre_output = right + left
    cipher_bits = des_task.permute(pre_output, IP_INV_TABLE)

    return {
        "pt_hex": des_task.bits_to_hex(pt_bits),
        "pt_bits": pt_bits,
        "key_hex": des_task.bits_to_hex(key_bits),
        "key_bits": key_bits,
        "key_schedule": ks,
        "ip_bits": ip_bits,
        "ip_hex": des_task.bits_to_hex(ip_bits),
        "l0": ip_bits[:32],
        "r0": ip_bits[32:],
        "rounds": rounds,
        "pre_output": pre_output,
        "pre_output_hex": des_task.bits_to_hex(pre_output),
        "cipher_bits": cipher_bits,
        "cipher_hex": des_task.bits_to_hex(cipher_bits),
    }


def des_decrypt_hex(cipher_hex: str, key_hex: str) -> str:
    """Verify reversibility: run exact same Feistel loop with reversed keys K16..K1."""
    ct_bits = des_task.hex_to_bits(cipher_hex, 64)
    ks = generate_round_keys(des_task.hex_to_bits(key_hex, 64))
    ip_bits = des_task.permute(ct_bits, IP_TABLE)
    left, right = ip_bits[:32], ip_bits[32:]
    for ki in reversed(ks["subkeys"]):
        er = des_task.permute(right, des_task.EXPANSION_E)
        xor_48 = des_task.xor_bits(ki, er)
        s_out = "".join(
            des_task.evaluate_sbox(j, xor_48[(j - 1) * 6 : j * 6])[3]
            for j in range(1, 9)
        )
        f_out = des_task.permute(s_out, des_task.PERMUTATION_P)
        left, right = right, des_task.xor_bits(left, f_out)
    return des_task.bits_to_hex(des_task.permute(right + left, IP_INV_TABLE))


def verify_des_engine():
    """Sanity check against FIPS-46 test vector and our hello+MYSECRET round-trip."""
    assert des_encrypt_trace("0123456789ABCDEF", "133457799BBCDFF1")["cipher_hex"] == "85E813540F0AB405"
    pt_hex = pkcs7_pad_8(b"hello").hex().upper()
    key_hex = b"MYSECRET".hex().upper()
    ct_hex = des_encrypt_trace(pt_hex, key_hex)["cipher_hex"]
    assert des_decrypt_hex(ct_hex, key_hex) == pt_hex


# ---------------------------------------------------------------------------
# UI Helper Builders for Manim (cards, badges, XOR gates, stage fitting)
# ---------------------------------------------------------------------------

def make_card(
    title: str,
    body: str = "",
    color: str = C_LEFT,
    width: float = 3.2,
    height: float = 1.1,
    body_mono: bool = True,
    title_size: int = 20,
    body_size: int = 22,
    fill_opacity: float = 0.20,
) -> VGroup:
    """Create a rounded box with a colored title and optional monospace body."""
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.14,
        color=color,
        stroke_width=2.5,
        fill_color=color,
        fill_opacity=fill_opacity,
    )
    t_mob = Text(title, font=FONT_UI, font_size=title_size, color=color, weight="BOLD")
    if body:
        b_font = FONT_MONO if body_mono else FONT_UI
        b_mob = Text(body, font=b_font, font_size=body_size, color=TEXT_MAIN)
        content = VGroup(t_mob, b_mob).arrange(DOWN, buff=0.10)
    else:
        content = t_mob

    # Prevent text from ever spilling outside the card border
    if content.width > width - 0.25:
        content.scale_to_fit_width(width - 0.25)
    if content.height > height - 0.16:
        content.scale_to_fit_height(height - 0.16)
    content.move_to(box.get_center())
    return VGroup(box, content)


def make_xor_gate(radius: float = 0.26, color: str = C_PINK) -> VGroup:
    """Draw a crisp XOR gate symbol (circle with plus inside) without needing LaTeX."""
    ring = RoundedRectangle(
        width=radius * 2,
        height=radius * 2,
        corner_radius=radius,
        color=color,
        stroke_width=3,
        fill_color=BG_MANTLE,
        fill_opacity=1.0,
    )
    h_line = Line(LEFT * (radius * 0.65), RIGHT * (radius * 0.65), color=color, stroke_width=3)
    v_line = Line(DOWN * (radius * 0.65), UP * (radius * 0.65), color=color, stroke_width=3)
    return VGroup(ring, h_line, v_line)


def fit_to_stage(mob, center=(0, 0.22), max_w=12.6, max_h=4.95):
    """Keep any diagram cleanly inside the safe area between header and comment bar."""
    if mob.width > max_w:
        mob.scale_to_fit_width(max_w)
    if mob.height > max_h:
        mob.scale_to_fit_height(max_h)
    mob.move_to([center[0], center[1], 0])
    return mob


# ---------------------------------------------------------------------------
# Main Educational Manim Scene
# ---------------------------------------------------------------------------

class DESHelloAnimation(Scene):
    """
    Full beginner-friendly visual walkthrough of DES encrypting "hello"
    with key "MYSECRET", complete with live on-screen commentary.
    """

    def construct(self):
        # Always verify our DES implementation before animating a single frame.
        verify_des_engine()

        config.background_color = BG_BASE
        self.camera.background_color = BG_BASE

        # Compute the real FIPS 46-3 trace for "hello" + "MYSECRET"
        self.plaintext_str = "hello"
        self.key_str = "MYSECRET"
        self.padded_bytes = pkcs7_pad_8(self.plaintext_str.encode("ascii"))
        self.trace = des_encrypt_trace(
            self.padded_bytes.hex().upper(),
            self.key_str.encode("ascii").hex().upper(),
        )

        # Persistent chrome: Top Header + Bottom Commentary Box
        self._init_chrome()

        # Run all 8 acts cleanly in sequence
        self.act_0_intro()
        self.act_1_text_to_bits()
        self.act_2_initial_permutation()
        self.act_3_key_schedule()
        self.act_4_feistel_round_1()
        self.act_5_inside_f_and_sbox()
        self.act_6_rounds_2_to_16()
        self.act_7_final_perm_and_outro()

    # -----------------------------------------------------------------------
    # Chrome Helpers (Persistent Header & Bottom Comment Box)
    # -----------------------------------------------------------------------

    def _init_chrome(self):
        """Create fixed top step bar and fixed bottom comment banner."""
        self.step_pill = RoundedRectangle(
            width=4.9, height=0.46, corner_radius=0.12,
            color=C_SBOX, stroke_width=1.8, fill_color=BG_MANTLE, fill_opacity=1.0,
        ).to_edge(UP, buff=0.22).to_edge(LEFT, buff=0.45)
        self.step_label = Text(
            "DES WALKTHROUGH", font=FONT_UI, font_size=17, color=C_SBOX, weight="BOLD"
        ).move_to(self.step_pill.get_center())

        self.context_label = MarkupText(
            f'<span foreground="{C_LEFT}">"hello"</span>  +  '
            f'<span foreground="{C_KEY}">"MYSECRET"</span>  →  DES',
            font=FONT_MONO,
            font_size=17,
            color=TEXT_SUB,
        ).to_edge(UP, buff=0.30).to_edge(RIGHT, buff=0.45)

        header_line = Line(
            [-6.7, 3.16, 0], [6.7, 3.16, 0], color=BORDER_MUTED, stroke_width=1.5
        )

        # Bottom commentary panel so plain-English notes never collide with visuals
        self.comment_box = RoundedRectangle(
            width=13.2, height=1.18, corner_radius=0.15,
            color=BORDER_MUTED, stroke_width=2.0, fill_color=BG_MANTLE, fill_opacity=0.95,
        ).move_to([0, -3.22, 0])

        self.comment_badge_bg = RoundedRectangle(
            width=1.55, height=0.32, corner_radius=0.08,
            color=C_KEY, stroke_width=1.5, fill_color=BG_BASE, fill_opacity=1.0,
        ).move_to([-5.65, -2.63, 0])
        self.comment_badge_txt = Text(
            "COMMENT", font=FONT_UI, font_size=13, color=C_KEY, weight="BOLD"
        ).move_to(self.comment_badge_bg.get_center())

        self.comment_text = Text("", font=FONT_UI, font_size=20, color=TEXT_MAIN)

        self.add(
            self.step_pill,
            self.step_label,
            self.context_label,
            header_line,
            self.comment_box,
            self.comment_badge_bg,
            self.comment_badge_txt,
        )

    def set_step(self, step_title: str):
        """Update the top-left stage badge smoothly."""
        new_lbl = Text(
            step_title, font=FONT_UI, font_size=16, color=C_SBOX, weight="BOLD"
        )
        if new_lbl.width > 4.6:
            new_lbl.scale_to_fit_width(4.6)
        new_lbl.move_to(self.step_pill.get_center())
        self.play(ReplacementTransform(self.step_label, new_lbl), run_time=0.35)
        self.step_label = new_lbl

    def set_comment(self, message: str, wait_after: float = 0.0):
        """Update the bottom COMMENT banner with a short, plain-English note."""
        new_txt = MarkupText(
            message, font=FONT_UI, font_size=19, color=TEXT_MAIN, justify=True
        )
        if new_txt.width > 12.6:
            new_txt.scale_to_fit_width(12.6)
        if new_txt.height > 0.88:
            new_txt.scale_to_fit_height(0.88)
        new_txt.move_to(self.comment_box.get_center() + DOWN * 0.04)

        if self.comment_text in self.mobjects:
            self.play(FadeOut(self.comment_text, shift=DOWN * 0.1), run_time=0.22)
        self.play(FadeIn(new_txt, shift=UP * 0.1), run_time=0.32)
        self.comment_text = new_txt
        if wait_after > 0:
            self.wait(wait_after)

    def clear_stage(self, *groups):
        """Fade out all passed stage mobjects between acts."""
        mobs = [g for g in groups if g is not None]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=0.45)

    # -----------------------------------------------------------------------
    # Act 0: Title & Big Picture
    # -----------------------------------------------------------------------

    def act_0_intro(self):
        """Show the big goal: turning "hello" + "MYSECRET" into scrambled bits."""
        self.set_step("INTRO: THE GOAL")

        title = Text(
            'How DES Encrypts "hello"',
            font=FONT_UI,
            font_size=44,
            color=TEXT_MAIN,
            weight="BOLD",
        ).move_to([0, 1.65, 0])

        subtitle = Text(
            "Real FIPS 46-3 DES math — 16 rounds of scrambling explained simply",
            font=FONT_UI,
            font_size=21,
            color=TEXT_SUB,
        ).next_to(title, DOWN, buff=0.25)

        card_pt = make_card("PLAINTEXT", '"hello"', C_LEFT, width=3.4, height=1.35, body_mono=True, body_size=28)
        card_key = make_card("SECRET KEY", '"MYSECRET"', C_KEY, width=3.6, height=1.35, body_mono=True, body_size=28)
        card_ct = make_card("CIPHERTEXT", "?? ?? ?? ?? ?? ?? ?? ??", C_GREEN, width=4.4, height=1.35, body_mono=True, body_size=22)

        row = VGroup(card_pt, Text("+", font=FONT_UI, font_size=32, color=TEXT_SUB), card_key,
                     Text("→", font=FONT_UI, font_size=36, color=C_SBOX), card_ct).arrange(RIGHT, buff=0.25)
        fit_to_stage(row, center=(0, -0.35), max_w=12.5, max_h=1.8)

        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.15), run_time=1.0)
        self.set_comment(
            'DES is like a lock with <span foreground="#F9E2AF">16 dials</span>: '
            'feed 64 bits of data + a secret key -> 64 scrambled bits.'
        )
        self.play(FadeIn(row, lag_ratio=0.15), run_time=1.2)
        self.wait(2.2)
        self.clear_stage(title, subtitle, row)

    # -----------------------------------------------------------------------
    # Act 1: Text -> ASCII Bytes -> Padding -> 64 Bits + PC-1 Key Shrinking
    # -----------------------------------------------------------------------

    def act_1_text_to_bits(self):
        """Show ASCII encoding, PKCS#7 padding from 5->8 bytes, and key PC-1."""
        self.set_step("STEP 1 / 7: TEXT -> 64 BITS")

        pt_title = Text(
            '1. Turn "hello" into bytes (computers only encrypt numbers)',
            font=FONT_UI, font_size=21, color=C_LEFT, weight="BOLD"
        ).move_to([0, 2.5, 0])

        chars = [("h", "68"), ("e", "65"), ("l", "6C"), ("l", "6C"), ("o", "6F")]
        byte_boxes = VGroup(*[
            make_card(f"'{ch}'", f"0x{hx}", C_LEFT, width=1.25, height=1.05, title_size=20, body_size=20)
            for ch, hx in chars
        ]).arrange(RIGHT, buff=0.15).move_to([-1.6, 1.4, 0])

        count_warn = Text(
            "Only 5 bytes (40 bits)!", font=FONT_UI, font_size=19, color=C_PINK, weight="BOLD"
        ).next_to(byte_boxes, RIGHT, buff=0.35)

        self.play(FadeIn(pt_title), FadeIn(byte_boxes, lag_ratio=0.1), run_time=0.9)
        self.play(Write(count_warn), run_time=0.6)
        self.set_comment(
            'DES demands <span foreground="#89B4FA">exact 8-byte (64-bit) blocks</span>. '
            '"hello" only has 5 bytes -> pad 3 missing bytes with <b>0x03</b> (PKCS#7).'
        )
        self.wait(1.2)

        # Compute target alignment using copies so on-screen byte_boxes doesn't jump early
        pad_boxes = VGroup(*[
            make_card("pad", "0x03", C_RIGHT, width=1.25, height=1.05, title_size=17, body_size=20)
            for _ in range(3)
        ]).arrange(RIGHT, buff=0.15)
        target_8 = VGroup(byte_boxes.copy(), pad_boxes.copy()).arrange(RIGHT, buff=0.15).move_to([0, 1.4, 0])

        # Smoothly slide existing 5 boxes left, fade out warning, then slide in 3 pads
        self.play(
            FadeOut(count_warn),
            byte_boxes.animate.move_to(target_8[0].get_center()),
            run_time=0.55,
        )
        pad_boxes.next_to(byte_boxes, RIGHT, buff=0.15)
        self.play(FadeIn(pad_boxes, shift=LEFT * 0.4, lag_ratio=0.15), run_time=0.8)

        pt_summary = make_card(
            "64-BIT PLAINTEXT BLOCK (HEX)",
            f"0x{self.trace['pt_hex']}   ({self.trace['pt_bits'][:16]}...)",
            C_LEFT, width=9.6, height=0.88, title_size=16, body_size=19
        ).move_to([0, 0.25, 0])
        self.play(FadeIn(pt_summary, shift=DOWN * 0.15), run_time=0.7)

        # Now show Key "MYSECRET" -> PC-1 drops parity bits (64 -> 56 bits)
        k_title = Text(
            '2. Secret key "MYSECRET" = 8 bytes (64 bits) -> PC-1 keeps 56 real bits',
            font=FONT_UI, font_size=20, color=C_KEY, weight="BOLD"
        ).move_to([0, -0.58, 0])

        k_64 = make_card(
            'KEY "MYSECRET" (64 bits)',
            f"0x{self.trace['key_hex']}",
            C_KEY, width=4.6, height=0.95, title_size=15, body_size=19
        )
        pc1_arrow = Arrow(LEFT, RIGHT, color=C_SBOX, stroke_width=4).scale(0.8)
        pc1_lbl = Text("PC-1\ndrop 8 parity", font=FONT_UI, font_size=14, color=C_SBOX).next_to(pc1_arrow, UP, buff=0.06)
        k_56 = make_card(
            "REAL KEY (56 bits)",
            f"{self.trace['key_schedule']['k56'][:14]}...",
            C_KEY, width=4.6, height=0.95, title_size=15, body_size=18
        )
        key_row = VGroup(k_64, VGroup(pc1_arrow, pc1_lbl), k_56).arrange(RIGHT, buff=0.25).move_to([0, -1.52, 0])

        self.set_comment(
            'Why is a DES key called <b>56-bit</b>? <span foreground="#CBA6F7">PC-1</span> drops 1 bit per byte '
            '(old 1970s parity error-check bits).'
        )
        self.play(FadeIn(k_title), FadeIn(key_row, lag_ratio=0.15), run_time=1.0)
        self.wait(2.2)

        self.clear_stage(pt_title, byte_boxes, pad_boxes, pt_summary, k_title, key_row)

    # -----------------------------------------------------------------------
    # Act 2: Initial Permutation (IP) & Split into L0 | R0
    # -----------------------------------------------------------------------

    def act_2_initial_permutation(self):
        """Show IP card-shuffle on the 64 bits and splitting into L0 and R0."""
        self.set_step("STEP 2 / 7: INITIAL PERMUTATION")

        pt_card = make_card(
            "64-BIT PLAINTEXT",
            f"0x{self.trace['pt_hex']}",
            C_LEFT, width=4.0, height=1.15, title_size=16, body_size=21
        ).move_to([-4.3, 1.5, 0])

        ip_box = make_card(
            "IP (SHUFFLE)",
            "Fixed 64-bit table",
            C_SBOX, width=2.7, height=1.15, body_mono=False, title_size=17, body_size=15
        ).move_to([0, 1.5, 0])

        ip_out = make_card(
            "AFTER IP (64 BITS)",
            f"0x{self.trace['ip_hex']}",
            C_LEFT, width=4.0, height=1.15, title_size=16, body_size=21
        ).move_to([4.3, 1.5, 0])

        a1 = Arrow(pt_card.get_right(), ip_box.get_left(), buff=0.12, color=TEXT_SUB)
        a2 = Arrow(ip_box.get_right(), ip_out.get_left(), buff=0.12, color=TEXT_SUB)

        self.play(FadeIn(pt_card), Create(a1), FadeIn(ip_box), run_time=0.8)
        self.set_comment(
            '<span foreground="#CBA6F7">Initial Permutation (IP)</span> just shuffles bit positions using a public table. '
            'Zero security — only 1970s chip wiring!'
        )
        self.play(Create(a2), FadeIn(ip_out, shift=RIGHT * 0.2), run_time=0.8)
        self.play(Indicate(ip_box, color=C_SBOX), run_time=0.5)
        self.wait(1.0)

        # Split IP output into L0 (32 bits) and R0 (32 bits)
        l0_hex = des_task.bits_to_hex(self.trace["l0"])
        r0_hex = des_task.bits_to_hex(self.trace["r0"])

        l0_card = make_card(
            "L0 — LEFT HALF (32 bits)",
            f"0x{l0_hex}\n{self.trace['l0'][:16]} {self.trace['l0'][16:]}",
            C_LEFT, width=5.6, height=1.45, title_size=17, body_size=16
        ).move_to([-3.2, -0.8, 0])

        r0_card = make_card(
            "R0 — RIGHT HALF (32 bits)",
            f"0x{r0_hex}\n{self.trace['r0'][:16]} {self.trace['r0'][16:]}",
            C_RIGHT, width=5.6, height=1.45, title_size=17, body_size=16
        ).move_to([3.2, -0.8, 0])

        split_l = Arrow(ip_out.get_bottom() + LEFT * 0.6, l0_card.get_top(), buff=0.12, color=C_LEFT)
        split_r = Arrow(ip_out.get_bottom() + RIGHT * 0.6, r0_card.get_top(), buff=0.12, color=C_RIGHT)

        self.set_comment(
            'Next, chop the 64 shuffled bits straight down the middle: '
            '<span foreground="#89B4FA">L₀ (32 bits)</span> and <span foreground="#FAB387">R₀ (32 bits)</span>.'
        )
        self.play(
            Create(split_l), Create(split_r),
            FadeIn(l0_card, shift=DOWN * 0.15),
            FadeIn(r0_card, shift=DOWN * 0.15),
            run_time=1.0,
        )
        self.wait(2.0)

        self.clear_stage(pt_card, ip_box, ip_out, a1, a2, split_l, split_r, l0_card, r0_card)

    # -----------------------------------------------------------------------
    # Act 3: Key Schedule (56-bit Key -> 16 Round Keys K1..K16)
    # -----------------------------------------------------------------------

    def act_3_key_schedule(self):
        """Show how 1 key spawns 16 different 48-bit round keys via shifts + PC-2."""
        self.set_step("STEP 3 / 7: 16 ROUND KEYS")

        ks = self.trace["key_schedule"]
        c0_box = make_card("C0 (28 bits)", f"{ks['c0'][:12]}...", C_KEY, width=3.05, height=0.98, title_size=15, body_size=16)
        d0_box = make_card("D0 (28 bits)", f"{ks['d0'][:12]}...", C_KEY, width=3.05, height=0.98, title_size=15, body_size=16)
        cd_grp = VGroup(c0_box, d0_box).arrange(RIGHT, buff=0.25).move_to([-2.9, 1.95, 0])

        rot_box = make_card(
            "ROTATE LEFT",
            "Shift 1 or 2 bits\neach round",
            C_SBOX, width=3.4, height=1.05, body_mono=False, title_size=16, body_size=15
        ).move_to([-2.9, 0.25, 0])

        pc2_box = make_card(
            "PC-2 (56 -> 48)",
            "Pick 48 bits for Ki",
            C_SBOX, width=3.4, height=0.98, body_mono=False, title_size=16, body_size=15
        ).move_to([-2.9, -1.30, 0])

        a_cd_rot = Arrow(cd_grp.get_bottom(), rot_box.get_top(), buff=0.1, color=C_KEY)
        a_rot_pc2 = Arrow(rot_box.get_bottom(), pc2_box.get_top(), buff=0.1, color=C_SBOX)

        self.set_comment(
            'DES uses 16 rounds, so it creates <span foreground="#F9E2AF">16 subkeys (K₁..K₁₆)</span> '
            'by spinning halves C &amp; D and picking 48 bits each time.'
        )
        self.play(FadeIn(cd_grp), Create(a_cd_rot), FadeIn(rot_box), Create(a_rot_pc2), FadeIn(pc2_box), run_time=1.0)

        # Stack showing sample real subkeys K1, K2, K3 ... K16 (cleanly separated on right)
        indices = [1, 2, 3, 4, 15, 16]
        key_chips = VGroup()
        for idx in indices:
            if idx == 15:
                key_chips.add(Text("⋮", font=FONT_UI, font_size=24, color=TEXT_SUB))
                continue
            k_hex = des_task.bits_to_hex(ks["subkeys"][idx - 1])
            chip = make_card(
                f"Round Key K{idx} (48b)", f"0x{k_hex}", C_KEY,
                width=3.85, height=0.72, title_size=14, body_size=17
            )
            key_chips.add(chip)
        key_chips.arrange(DOWN, buff=0.12).move_to([3.55, 0.25, 0])

        arrow_to_list = Arrow(pc2_box.get_right(), key_chips[0].get_left(), buff=0.18, color=C_KEY)
        self.play(Create(arrow_to_list), FadeIn(key_chips, lag_ratio=0.15), run_time=1.3)
        self.play(Indicate(key_chips[0], color=C_KEY), run_time=0.6)
        self.wait(1.8)

        self.clear_stage(cd_grp, a_cd_rot, rot_box, a_rot_pc2, pc2_box, arrow_to_list, key_chips)

    # -----------------------------------------------------------------------
    # Act 4: Round 1 Feistel Network Overview
    # -----------------------------------------------------------------------

    def act_4_feistel_round_1(self):
        """Show the classic Feistel crossover: L1 = R0 and R1 = L0 XOR f(R0, K1)."""
        self.set_step("STEP 4 / 7: FEISTEL ROUND 1")

        r1 = self.trace["rounds"][0]
        l0_h = des_task.bits_to_hex(r1["l_in"])
        r0_h = des_task.bits_to_hex(r1["r_in"])
        k1_h = des_task.bits_to_hex(r1["k"])
        f_h = des_task.bits_to_hex(r1["f_out"])
        l1_h = des_task.bits_to_hex(r1["l_out"])
        r1_h = des_task.bits_to_hex(r1["r_out"])

        # Top row: L0, K1, and R0 well-separated across x = -4.1, 0.0, +4.1
        l0_box = make_card("L0 (32 bits)", f"0x{l0_h}", C_LEFT, width=3.1, height=0.88, body_size=20).move_to([-4.1, 2.25, 0])
        k1_chip = make_card("K1 (48 bits)", f"0x{k1_h}", C_KEY, width=3.0, height=0.88, title_size=15, body_size=17).move_to([0.0, 2.25, 0])
        r0_box = make_card("R0 (32 bits)", f"0x{r0_h}", C_RIGHT, width=3.1, height=0.88, body_size=20).move_to([4.1, 2.25, 0])

        # Bottom row: L1 and R1
        l1_box = make_card("L1 = R0", f"0x{l1_h}", C_RIGHT, width=3.1, height=0.88, body_size=20).move_to([-4.1, -1.70, 0])
        r1_box = make_card("R1 = L0 ⊕ f", f"0x{r1_h}", C_LEFT, width=3.1, height=0.88, body_size=20).move_to([4.1, -1.70, 0])

        # Middle elements: f(R0, K1) centered under K1; XOR centered above R1
        f_box = make_card(
            "SCRAMBLE f(R0, K1)",
            f"out: 0x{f_h}",
            C_SBOX, width=3.2, height=0.92, title_size=16, body_size=18
        ).move_to([0.0, 0.90, 0])

        xor_gate = make_xor_gate(radius=0.26, color=C_PINK).move_to([4.1, -0.48, 0])

        self.play(FadeIn(l0_box), FadeIn(r0_box), run_time=0.7)

        # Rule 1: R0 drops slightly to branch point (4.1, 0.30) then crosses cleanly below f to L1
        r0_stem = Line([4.1, 1.81, 0], [4.1, 0.30, 0], color=C_RIGHT, stroke_width=3.5)
        cross_r_to_l = Arrow([4.1, 0.30, 0], l1_box.get_top() + RIGHT * 0.4, buff=0.08, color=C_RIGHT, stroke_width=3.5)
        self.set_comment(
            '<b>Feistel Rule #1:</b> New Left is just Old Right (<span foreground="#FAB387">L₁ = R₀</span>). '
            'No math on R₀ yet — it just slides over!'
        )
        self.play(Create(r0_stem), Create(cross_r_to_l), FadeIn(l1_box, shift=DOWN * 0.15), run_time=1.0)
        self.wait(1.0)

        # Rule 2: K1 + R0 feed f -> clean 90-deg elbow into XOR <- elbow from L0 -> R1
        arr_k_to_f = Arrow(k1_chip.get_bottom(), f_box.get_top(), buff=0.06, color=C_KEY, stroke_width=3)
        arr_r_to_f = Arrow([4.1, 0.90, 0], f_box.get_right(), buff=0.06, color=C_RIGHT, stroke_width=3)

        # Elbow paths prevent any wire from passing through another box
        l_drop = Line(l0_box.get_bottom(), [-4.1, -0.48, 0], color=C_LEFT, stroke_width=3)
        arr_l_to_xor = Arrow([-4.1, -0.48, 0], xor_gate.get_left(), buff=0.06, color=C_LEFT, stroke_width=3)
        f_drop = Line(f_box.get_bottom(), [0.0, -0.02, 0], color=C_SBOX, stroke_width=3)
        f_across = Line([0.0, -0.02, 0], [4.1, -0.02, 0], color=C_SBOX, stroke_width=3)
        arr_f_to_xor = Arrow([4.1, -0.02, 0], xor_gate.get_top(), buff=0.05, color=C_SBOX, stroke_width=3)
        arr_xor_to_r1 = Arrow(xor_gate.get_bottom(), r1_box.get_top(), buff=0.06, color=C_PINK, stroke_width=3)

        self.set_comment(
            '<b>Feistel Rule #2:</b> Scramble R₀ inside <span foreground="#CBA6F7">f(R₀, K₁)</span>, '
            'then XOR with L₀ → R₁! (XOR lets decrypt undo it identically.)'
        )
        self.play(
            FadeIn(k1_chip), Create(arr_k_to_f), Create(arr_r_to_f), FadeIn(f_box),
            run_time=1.0
        )
        self.play(
            FadeIn(xor_gate),
            Create(l_drop), Create(arr_l_to_xor),
            Create(f_drop), Create(f_across), Create(arr_f_to_xor),
            Create(arr_xor_to_r1), FadeIn(r1_box, shift=DOWN * 0.15),
            run_time=1.2,
        )

        # Show exact hex equation cleanly beside R1
        eq = Text(
            f"0x{l0_h} ⊕ 0x{f_h} = 0x{r1_h}",
            font=FONT_MONO, font_size=15, color=C_PINK
        ).next_to(r1_box, DOWN, buff=0.14)
        self.play(Write(eq), run_time=0.6)
        self.wait(1.8)

        self.clear_stage(
            l0_box, r0_box, l1_box, r1_box, f_box, k1_chip, xor_gate,
            r0_stem, cross_r_to_l, arr_r_to_f, arr_k_to_f,
            l_drop, arr_l_to_xor, f_drop, f_across, arr_f_to_xor, arr_xor_to_r1, eq
        )

    # -----------------------------------------------------------------------
    # Act 5: Zoom Inside f(R0, K1) & Lab 4 Task 2.9 S-Box Lookup S1(B1)
    # -----------------------------------------------------------------------

    def act_5_inside_f_and_sbox(self):
        """Open box f: Expansion E -> XOR K1 -> 8x6 S-box zoom (S1) -> P-box."""
        self.set_step("STEP 5 / 7: INSIDE f & S-BOXES")

        r1 = self.trace["rounds"][0]
        r0_h = des_task.bits_to_hex(r1["r_in"])
        er0_h = des_task.bits_to_hex(r1["er"])
        k1_h = des_task.bits_to_hex(r1["k"])
        x48_h = des_task.bits_to_hex(r1["xor_48"])

        # Part A: Expansion E + XOR K1 + Split into 8 blocks B1..B8
        c_r0 = make_card("R0 (32b)", f"0x{r0_h}", C_RIGHT, width=2.5, height=0.9, title_size=15, body_size=18)
        c_exp = make_card("EXPANSION E", "32 -> 48 bits", C_SBOX, width=2.4, height=0.9, body_mono=False, title_size=15, body_size=15)
        c_er = make_card("E(R0) (48b)", f"0x{er0_h}", C_RIGHT, width=3.0, height=0.9, title_size=15, body_size=17)
        c_k1 = make_card("⊕ K1 (48b)", f"0x{k1_h}", C_KEY, width=3.0, height=0.9, title_size=15, body_size=17)

        top_row = VGroup(
            c_r0, Arrow(LEFT, RIGHT, color=TEXT_SUB).scale(0.45),
            c_exp, Arrow(LEFT, RIGHT, color=TEXT_SUB).scale(0.45),
            c_er, c_k1
        ).arrange(RIGHT, buff=0.18)
        fit_to_stage(top_row, center=(0, 1.85), max_w=12.4, max_h=1.1)

        self.set_comment(
            '<b>Inside f (1/3):</b> <span foreground="#CBA6F7">Expansion E</span> duplicates 16 bits of R₀ (32 -> 48 bits) '
            'so we can XOR it with K₁!'
        )
        self.play(FadeIn(top_row, lag_ratio=0.1), run_time=1.0)

        # Result of K1 XOR E(R0) -> chopped into 8 chunks of 6 bits (B1..B8)
        c_xor = make_card(
            "K1 ⊕ E(R0)  =  48 bits  (Chop into 8 chunks of 6 bits: B1..B8)",
            f"0x{x48_h}",
            C_PINK, width=8.2, height=0.88, title_size=15, body_size=19
        ).move_to([0, 0.55, 0])

        chunks = VGroup()
        for j in range(1, 9):
            b6 = r1["sboxes"][j - 1][0]
            col = C_GREEN if j == 1 else C_SBOX
            chip = make_card(f"B{j}", b6, col, width=1.42, height=0.85, title_size=15, body_size=16)
            chunks.add(chip)
        chunks.arrange(RIGHT, buff=0.12).move_to([0, -0.75, 0])
        fit_to_stage(chunks, center=(0, -0.8), max_w=12.5, max_h=1.05)

        self.play(FadeIn(c_xor, shift=DOWN * 0.15), run_time=0.7)
        self.set_comment(
            '<b>Inside f (2/3):</b> Mix with K₁, then split 48 bits into <span foreground="#CBA6F7">8 chunks B₁..B₈</span> '
            '— each feeds its own S-Box table!'
        )
        self.play(FadeIn(chunks, lag_ratio=0.08), run_time=1.0)
        self.play(Indicate(chunks[0], color=C_GREEN), run_time=0.7)
        self.wait(0.8)

        # Clear Part A so Part B (S-Box S1 zoom — Lab 4 Task 2.9!) gets plenty of space
        self.clear_stage(top_row, c_xor, chunks)

        # Part B: Zoom on S1(B1) — outer bits (b1, b6) = row, inner bits (b2..b5) = col
        b1_str, row_idx, col_idx, val_dec, val_bits, _ = r1["sboxes"][0]

        b1_title = Text(
            f"Task 2.9 Spotlight — S1(B1) where B1 = {b1_str}",
            font=FONT_UI, font_size=21, color=C_GREEN, weight="BOLD"
        ).move_to([0, 2.58, 0])

        # Render the 6 individual colored bits + row/col badges side by side with zero overlap
        bit_boxes = VGroup()
        for idx, ch in enumerate(b1_str):
            is_outer = idx in (0, 5)
            c_bit = C_PINK if is_outer else C_CYAN
            role = f"b{idx+1}(row)" if is_outer else f"b{idx+1}"
            bit_boxes.add(make_card(role, ch, c_bit, width=0.80, height=0.78, title_size=11, body_size=21))
        bit_boxes.arrange(RIGHT, buff=0.09)

        row_badge = make_card(
            "OUTER BITS (b1 b6)",
            f"{b1_str[0]}{b1_str[5]}₂  ->  Row = {row_idx}",
            C_PINK, width=3.2, height=0.78, title_size=13, body_size=16
        )
        col_badge = make_card(
            "INNER BITS (b2..b5)",
            f"{b1_str[1:5]}₂  ->  Col = {col_idx}",
            C_CYAN, width=3.2, height=0.78, title_size=13, body_size=16
        )
        rc_grp = VGroup(row_badge, col_badge).arrange(RIGHT, buff=0.18)
        top_sbox_row = VGroup(bit_boxes, rc_grp).arrange(RIGHT, buff=0.35)
        fit_to_stage(top_sbox_row, center=(0, 1.68), max_w=12.4, max_h=0.92)

        self.set_comment(
            f'<b>S-Box Trick:</b> First+last bits (<b>{b1_str[0]}{b1_str[5]}</b>) pick <span foreground="#F38BA8">Row {row_idx}</span>; '
            f'middle 4 bits (<b>{b1_str[1:5]}</b>) pick <span foreground="#89DCEB">Col {col_idx}</span>!'
        )
        self.play(FadeIn(b1_title), FadeIn(bit_boxes, lag_ratio=0.06), run_time=0.8)
        self.play(FadeIn(rc_grp, shift=LEFT * 0.2), run_time=0.8)

        # Build crisp 4x16 matrix for S1
        s1 = des_task.S_BOXES[0]
        grid_group = VGroup()
        cell_w, cell_h = 0.62, 0.36
        # Column headers 0..15
        for c in range(16):
            hdr = Text(
                f"{c}", font=FONT_MONO, font_size=14,
                color=C_CYAN if c == col_idx else TEXT_SUB,
                weight="BOLD" if c == col_idx else "NORMAL",
            ).move_to([(c - 7.5) * cell_w + 0.55, 0.72, 0])
            grid_group.add(hdr)

        cell_mobs = {}
        for r in range(4):
            r_lbl = Text(
                f"r={r}", font=FONT_MONO, font_size=14,
                color=C_PINK if r == row_idx else TEXT_SUB,
                weight="BOLD" if r == row_idx else "NORMAL",
            ).move_to([-8.4 * cell_w + 0.3, 0.36 - r * cell_h, 0])
            grid_group.add(r_lbl)
            for c in range(16):
                is_target = (r == row_idx and c == col_idx)
                is_row = (r == row_idx)
                is_col = (c == col_idx)
                stroke_c = C_GREEN if is_target else (C_PINK if is_row else (C_CYAN if is_col else BORDER_MUTED))
                fill_c = C_GREEN if is_target else (C_PINK if is_row else (C_CYAN if is_col else BG_MANTLE))
                fill_op = 0.35 if is_target else (0.12 if (is_row or is_col) else 0.7)
                rect = RoundedRectangle(
                    width=cell_w - 0.05, height=cell_h - 0.04, corner_radius=0.04,
                    color=stroke_c, stroke_width=2.2 if is_target else 1.0,
                    fill_color=fill_c, fill_opacity=fill_op,
                ).move_to([(c - 7.5) * cell_w + 0.55, 0.36 - r * cell_h, 0])
                num = Text(
                    f"{s1[r][c]}", font=FONT_MONO, font_size=15,
                    color=C_GREEN if is_target else TEXT_MAIN,
                    weight="BOLD" if is_target else "NORMAL",
                ).move_to(rect.get_center())
                cell_mobs[(r, c)] = VGroup(rect, num)
                grid_group.add(cell_mobs[(r, c)])

        grid_group.move_to([0, -0.1, 0])
        self.play(FadeIn(grid_group), run_time=0.9)
        self.play(Indicate(cell_mobs[(row_idx, col_idx)], color=C_GREEN, scale_factor=1.35), run_time=0.8)

        # Result chip for S1 -> full 8 S-boxes + P-box output
        s1_out_chip = make_card(
            f"S1[{row_idx}][{col_idx}] = {val_dec}",
            f"4 bits: {val_bits}",
            C_GREEN, width=3.2, height=0.78, title_size=15, body_size=17
        )
        all_s_chip = make_card(
            "ALL S1..S8 (8×4 = 32b)",
            f"0x{des_task.bits_to_hex(r1['s_out_32'])}",
            C_SBOX, width=3.8, height=0.78, title_size=14, body_size=17
        )
        p_chip = make_card(
            "AFTER P-BOX -> f(R0, K1)",
            f"0x{des_task.bits_to_hex(r1['f_out'])}",
            C_GREEN, width=4.1, height=0.78, title_size=14, body_size=17
        )
        out_row = VGroup(
            s1_out_chip,
            Text("…", font=FONT_UI, font_size=24, color=TEXT_SUB),
            all_s_chip,
            Arrow(LEFT, RIGHT, color=TEXT_SUB).scale(0.45),
            p_chip,
        ).arrange(RIGHT, buff=0.16)
        fit_to_stage(out_row, center=(0, -1.72), max_w=12.4, max_h=0.92)

        self.set_comment(
            '<b>Inside f (3/3):</b> S-Boxes are the <span foreground="#A6E3A1">ONLY non-linear step</span> in DES! '
            'All 8 S-boxes give 32 bits -> P-box shuffles them.'
        )
        self.play(FadeIn(out_row, lag_ratio=0.12), run_time=1.0)
        self.wait(2.0)

        self.clear_stage(b1_title, bit_boxes, rc_grp, grid_group, out_row)

    # -----------------------------------------------------------------------
    # Act 6: Rounds 2 -> 16 (Live Hex Avalanche & Final Swap)
    # -----------------------------------------------------------------------

    def act_6_rounds_2_to_16(self):
        """Tick through real Rounds 1..16 showing hex avalanche and final L16/R16 swap."""
        self.set_step("STEP 6 / 7: ROUNDS 2 -> 16")

        rounds = self.trace["rounds"]
        r0_card = make_card("ROUND COUNTER", "Round 1 / 16", C_SBOX, width=3.5, height=0.95, body_mono=False, title_size=15, body_size=22).move_to([0, 2.0, 0])
        k_card = make_card("ROUND KEY Ki", f"0x{des_task.bits_to_hex(rounds[0]['k'])}", C_KEY, width=4.0, height=0.95, title_size=15, body_size=20).move_to([0, 0.7, 0])
        l_card = make_card("LEFT HALF L1", f"0x{des_task.bits_to_hex(rounds[0]['l_out'])}", C_LEFT, width=4.6, height=1.15, title_size=16, body_size=24).move_to([-2.8, -0.75, 0])
        r_card = make_card("RIGHT HALF R1", f"0x{des_task.bits_to_hex(rounds[0]['r_out'])}", C_RIGHT, width=4.6, height=1.15, title_size=16, body_size=24).move_to([2.8, -0.75, 0])

        self.play(FadeIn(r0_card), FadeIn(k_card), FadeIn(l_card), FadeIn(r_card), run_time=0.7)
        self.set_comment(
            'Repeat that exact Feistel round <span foreground="#CBA6F7">16 times</span>! '
            'Notice how every bit scrambles completely (<b>Avalanche Effect</b>).'
        )

        # Step through Rounds 2..16 cleanly (slower early rounds, brisk middle rounds)
        for idx in range(1, 16):
            rd = rounds[idx]
            rn = rd["round"]
            rt = 0.42 if rn <= 4 or rn >= 15 else 0.22

            new_rc = make_card("ROUND COUNTER", f"Round {rn} / 16", C_SBOX, width=3.5, height=0.95, body_mono=False, title_size=15, body_size=22).move_to(r0_card)
            new_kc = make_card(f"ROUND KEY K{rn}", f"0x{des_task.bits_to_hex(rd['k'])}", C_KEY, width=4.0, height=0.95, title_size=15, body_size=20).move_to(k_card)
            new_lc = make_card(f"LEFT HALF L{rn}", f"0x{des_task.bits_to_hex(rd['l_out'])}", C_LEFT, width=4.6, height=1.15, title_size=16, body_size=24).move_to(l_card)
            new_rc_half = make_card(f"RIGHT HALF R{rn}", f"0x{des_task.bits_to_hex(rd['r_out'])}", C_RIGHT, width=4.6, height=1.15, title_size=16, body_size=24).move_to(r_card)

            self.play(
                Transform(r0_card, new_rc),
                Transform(k_card, new_kc),
                Transform(l_card, new_lc),
                Transform(r_card, new_rc_half),
                run_time=rt,
            )

        self.wait(0.6)

        # Final Round-16 Swap: R16 goes left, L16 goes right -> R16 || L16
        swap_banner = Text(
            "End of Round 16: Swap Halves (R16 || L16)",
            font=FONT_UI, font_size=21, color=C_PINK, weight="BOLD"
        ).move_to([0, -1.9, 0])

        self.set_comment(
            'After Round 16, DES <span foreground="#F38BA8">swaps Left and Right (R₁₆ || L₁₆)</span> '
            'so the exact same hardware can decrypt backwards!'
        )
        self.play(Write(swap_banner), run_time=0.5)
        self.play(
            l_card.animate.move_to([2.8, -0.75, 0]),
            r_card.animate.move_to([-2.8, -0.75, 0]),
            run_time=1.0,
        )
        self.wait(1.2)

        self.clear_stage(r0_card, k_card, l_card, r_card, swap_banner)

    # -----------------------------------------------------------------------
    # Act 7: Final Permutation IP^-1 -> Ciphertext + How Decryption Works
    # -----------------------------------------------------------------------

    def act_7_final_perm_and_outro(self):
        """Apply IP^-1 to get 0x3F61FA2C285CB782 and summarize reversibility."""
        self.set_step("STEP 7 / 7: CIPHERTEXT!")

        pre_card = make_card(
            "SWAPPED BLOCK (R16 || L16)",
            f"0x{self.trace['pre_output_hex']}",
            C_RIGHT, width=4.0, height=1.15, title_size=15, body_size=20
        ).move_to([-4.3, 1.55, 0])

        ipinv_box = make_card(
            "IP⁻¹",
            "Undo initial shuffle",
            C_SBOX, width=2.6, height=1.15, body_mono=False, title_size=20, body_size=15
        ).move_to([0, 1.55, 0])

        ct_card = make_card(
            "CIPHERTEXT (64 BITS)",
            f"0x{self.trace['cipher_hex']}",
            C_GREEN, width=4.0, height=1.15, title_size=16, body_size=21, fill_opacity=0.28
        ).move_to([4.3, 1.55, 0])

        a1 = Arrow(pre_card.get_right(), ipinv_box.get_left(), buff=0.1, color=TEXT_SUB)
        a2 = Arrow(ipinv_box.get_right(), ct_card.get_left(), buff=0.1, color=C_GREEN)

        self.play(FadeIn(pre_card), Create(a1), FadeIn(ipinv_box), Create(a2), FadeIn(ct_card), run_time=1.2)
        self.play(Indicate(ct_card, color=C_GREEN), run_time=0.8)

        # Clear summary comparison + How to Decrypt note
        summary = make_card(
            'FINAL TRANSFORMATION SUMMARY',
            f'"hello" (0x{self.trace["pt_hex"]})  +  "MYSECRET" (0x{self.trace["key_hex"]})  ==>  0x{self.trace["cipher_hex"]}',
            C_GREEN, width=12.2, height=1.05, title_size=16, body_size=17
        ).move_to([0, -0.05, 0])

        decrypt_note = make_card(
            "HOW TO DECRYPT WITHOUT NEW HARDWARE",
            "Feed Ciphertext 0x3F61FA2C285CB782 + SAME Key 'MYSECRET' with keys in REVERSE (K16 -> K1)  ==>  'hello'",
            C_KEY, width=12.2, height=1.05, body_mono=False, title_size=15, body_size=17
        ).move_to([0, -1.4, 0])

        self.set_comment(
            '<b>Done!</b> <span foreground="#89B4FA">"hello"</span> became <span foreground="#A6E3A1">'
            f'0x{self.trace["cipher_hex"]}</span>. Feed it back with keys <b>K₁₆ → K₁</b> to recover "hello"!'
        )
        self.play(FadeIn(summary, shift=UP * 0.15), run_time=0.9)
        self.play(FadeIn(decrypt_note, shift=UP * 0.15), run_time=0.9)
        self.wait(3.0)


if __name__ == "__main__":
    # Allow running directly (`python des_animation.py`) as well as via `manim` CLI.
    from manim import tempconfig

    with tempconfig({"quality": "high_quality", "preview": False}):
        scene = DESHelloAnimation()
        scene.render()
