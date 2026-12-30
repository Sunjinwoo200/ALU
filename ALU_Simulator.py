"""
ALU SIMULATOR v1.0
Complete single-file Python ALU application.

Python 3.9+
Uses Tkinter (built into standard Python installations).
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv
import json


APP_TITLE = "ALU Simulator v1.0"

OPCODES = {
    "ADD": "0000", "SUB": "0001", "MUL": "0010",
    "DIV": "0011", "MOD": "0100", "INC": "0101",
    "DEC": "0110", "NEG": "0111", "CMP": "1000",
    "AND": "1001", "OR": "1010", "NOT": "1011",
    "XOR": "1100", "NAND": "1101", "NOR": "1110",
    "XNOR": "1111", "LSL": "10000", "LSR": "10001",
    "ASR": "10010", "ROL": "10011", "ROR": "10100",
    "BSET": "10101", "BCLR": "10110", "BTST": "10111"
}

ARITHMETIC = [
    "ADD", "SUB", "MUL", "DIV", "MOD",
    "INC", "DEC", "NEG", "CMP"
]

LOGICAL = [
    "AND", "OR", "NOT", "XOR",
    "NAND", "NOR", "XNOR"
]

BITWISE = [
    "LSL", "LSR", "ASR", "ROL", "ROR",
    "BSET", "BCLR", "BTST"
]

ALL_OPS = ARITHMETIC + LOGICAL + BITWISE

BG = "#0b1020"
PANEL = "#141b31"
PANEL2 = "#1b2542"
PURPLE = "#7655e8"
PURPLE_HI = "#9478ff"
TEXT = "#edf0ff"
MUTED = "#aab3d0"
GREEN = "#35d996"
CYAN = "#42d9f5"
RED = "#ff6b78"
BORDER = "#303d63"


# ==============================
# ALU CORE FUNCTIONS
# ==============================

def mask_for(width):
    return (1 << width) - 1


def to_signed(value, width):
    value &= mask_for(width)
    sign_bit = 1 << (width - 1)

    if value & sign_bit:
        return value - (1 << width)

    return value


def format_binary(value, width):
    return format(value & mask_for(width), f"0{width}b")


def parity_flag(value):
    return (value & 255).bit_count() % 2 == 0


def alu_execute(op, a, b, width,
                signed_mode=False, bit_index=0):

    mask = mask_for(width)
    sign_bit = 1 << (width - 1)

    a &= mask
    b &= mask

    a_signed = to_signed(a, width)
    b_signed = to_signed(b, width)

    av = a_signed if signed_mode else a
    bv = b_signed if signed_mode else b

    result = 0
    carry = 0
    overflow = 0
    detail = ""

    if op == "ADD":

        raw = a + b
        result = raw & mask
        carry = int(raw > mask)

        if signed_mode:
            exact = a_signed + b_signed
            overflow = int(
                exact < -(1 << (width - 1))
                or exact > (1 << (width - 1)) - 1
            )

        detail = f"{av} + {bv}"

    elif op == "SUB":

        raw = a - b
        result = raw & mask
        carry = int(a >= b)

        if signed_mode:
            exact = a_signed - b_signed
            overflow = int(
                exact < -(1 << (width - 1))
                or exact > (1 << (width - 1)) - 1
            )

        detail = f"{av} - {bv}"

    elif op == "MUL":

        raw = av * bv
        result = raw & mask

        carry = int(raw < 0 or raw > mask)

        if signed_mode:
            overflow = int(
                raw < -(1 << (width - 1))
                or raw > (1 << (width - 1)) - 1
            )
        else:
            overflow = carry

        detail = f"{av} * {bv}"

    elif op == "DIV":

        if b == 0:
            raise ZeroDivisionError(
                "Division by zero is not allowed."
            )

        quotient = abs(av) // abs(bv)

        if (av < 0) != (bv < 0):
            quotient = -quotient

        result = quotient & mask

        if signed_mode:
            overflow = int(
                av == -(1 << (width - 1))
                and bv == -1
            )

        detail = f"{av} / {bv}"

    elif op == "MOD":

        if b == 0:
            raise ZeroDivisionError(
                "Modulo by zero is not allowed."
            )

        quotient = abs(av) // abs(bv)

        if (av < 0) != (bv < 0):
            quotient = -quotient

        result = (av - quotient * bv) & mask

        detail = f"{av} MOD {bv}"

    elif op == "INC":

        raw = a + 1
        result = raw & mask
        carry = int(raw > mask)

        if signed_mode:
            overflow = int(
                a_signed == (1 << (width - 1)) - 1
            )

        detail = f"{av} + 1"

    elif op == "DEC":

        result = (a - 1) & mask
        carry = int(a != 0)

        if signed_mode:
            overflow = int(
                a_signed == -(1 << (width - 1))
            )

        detail = f"{av} - 1"

    elif op == "NEG":

        result = (-a) & mask

        if signed_mode:
            overflow = int(
                a_signed == -(1 << (width - 1))
            )

        detail = f"-({av})"

    elif op == "CMP":

        result = (a - b) & mask
        carry = int(a >= b)

        if signed_mode:
            exact = a_signed - b_signed
            overflow = int(
                exact < -(1 << (width - 1))
                or exact > (1 << (width - 1)) - 1
            )

        detail = f"Compare {av} and {bv}"

    elif op == "AND":

        result = a & b
        detail = "A AND B"

    elif op == "OR":

        result = a | b
        detail = "A OR B"

    elif op == "NOT":

        result = (~a) & mask
        detail = "NOT A"

    elif op == "XOR":

        result = a ^ b
        detail = "A XOR B"

    elif op == "NAND":

        result = (~(a & b)) & mask
        detail = "A NAND B"

    elif op == "NOR":

        result = (~(a | b)) & mask
        detail = "A NOR B"

    elif op == "XNOR":

        result = (~(a ^ b)) & mask
        detail = "A XNOR B"

    elif op == "LSL":

        carry = (a >> (width - 1)) & 1
        result = (a << 1) & mask
        detail = "Logical Shift Left"

    elif op == "LSR":

        carry = a & 1
        result = a >> 1
        detail = "Logical Shift Right"

    elif op == "ASR":

        carry = a & 1
        result = (to_signed(a, width) >> 1) & mask
        detail = "Arithmetic Shift Right"

    elif op == "ROL":

        carry = (a >> (width - 1)) & 1
        result = ((a << 1) | carry) & mask
        detail = "Rotate Left"

    elif op == "ROR":

        carry = a & 1
        result = (a >> 1) | (carry << (width - 1))
        detail = "Rotate Right"

    elif op in ["BSET", "BCLR", "BTST"]:

        if not 0 <= bit_index < width:
            raise ValueError(
                f"Bit index must be between 0 and {width - 1}"
            )

        bit = 1 << bit_index

        if op == "BSET":
            result = a | bit
            detail = f"Set bit {bit_index}"

        elif op == "BCLR":
            result = a & ~bit & mask
            detail = f"Clear bit {bit_index}"

        else:
            result = (a >> bit_index) & 1
            detail = f"Test bit {bit_index}"

    else:
        raise ValueError("Invalid ALU operation")

    result &= mask

    zero = int(result == 0)
    sign = int(bool(result & sign_bit))
    parity = int(parity_flag(result))

    return {
        "result": result,
        "carry": carry,
        "zero": zero,
        "sign": sign,
        "overflow": overflow,
        "parity": parity,
        "detail": detail,
        "opcode": OPCODES[op],
        "a": a,
        "b": b,
        "width": width,
        "signed_mode": signed_mode
    }


# ==============================
# MAIN APPLICATION
# ==============================

class ALUSimulator:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1320x850")
        self.root.minsize(1080, 720)
        self.root.configure(bg=BG)

        self.width_var = tk.IntVar(value=8)
        self.signed_var = tk.BooleanVar(value=False)

        self.a_var = tk.StringVar(value="25")
        self.b_var = tk.StringVar(value="10")

        self.op_var = tk.StringVar(value="ADD")
        self.bit_var = tk.IntVar(value=0)

        self.status_var = tk.StringVar(value="Ready")

        self.result = None
        self.history = []

        self.register_a = 25
        self.register_b = 10
        self.register_out = 0

        self.setup_style()
        self.build_shell()
        self.show_page("Home")

    # ==========================
    # GUI STYLE
    # ==========================

    def setup_style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "TCombobox",
            fieldbackground=PANEL2,
            background=PANEL2,
            foreground=TEXT
        )

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=27
        )

        style.configure(
            "Treeview.Heading",
            background=PANEL2,
            foreground=TEXT
        )

    def button(self, parent, text, command, primary=False):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=PURPLE if primary else PANEL2,
            fg="white" if primary else TEXT,
            activebackground=PURPLE_HI,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=14,
            pady=9,
            cursor="hand2",
            font=("Segoe UI", 10, "bold")
        )

    def label(self, parent, text, size=10,
              color=TEXT, bold=False, bg=PANEL, **kwargs):

        return tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=color,
            font=(
                "Segoe UI",
                size,
                "bold" if bold else "normal"
            ),
            **kwargs
        )

    def panel(self, parent, title):

        frame = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        head = tk.Frame(
            frame,
            bg=PANEL2,
            height=38
        )

        head.pack(fill="x")
        head.pack_propagate(False)

        self.label(
            head,
            title,
            11,
            TEXT,
            True,
            PANEL2
        ).pack(side="left", padx=12, pady=8)

        return frame

    # ==========================
    # MAIN WINDOW
    # ==========================

    def build_shell(self):

        top = tk.Frame(
            self.root,
            bg="#10172b",
            height=58
        )

        top.pack(fill="x")
        top.pack_propagate(False)

        self.label(
            top,
            "▣  ALU Simulator",
            17,
            TEXT,
            True,
            "#10172b"
        ).pack(side="left", padx=20, pady=12)

        self.label(
            top,
            "v1.0 | CPU DATAPATH SIMULATOR",
            9,
            MUTED,
            bg="#10172b"
        ).pack(side="left", pady=17)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(
            body,
            bg="#10172b",
            width=205
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.label(
            self.sidebar,
            "NAVIGATION",
            9,
            MUTED,
            True,
            "#10172b"
        ).pack(anchor="w", padx=18, pady=22)

        self.nav_buttons = {}

        pages = [
            ("Home", "⌂"),
            ("ALU Calculator", "▦"),
            ("Logic Gates", "◇"),
            ("Bitwise Unit", "⇆"),
            ("Binary Tools", "01"),
            ("Architecture", "▣"),
            ("Execution History", "◷"),
            ("About", "ⓘ")
        ]

        for name, icon in pages:

            btn = tk.Button(
                self.sidebar,
                text=f"{icon}   {name}",
                anchor="w",
                command=lambda n=name: self.show_page(n),
                bg="#10172b",
                fg=TEXT,
                activebackground=PURPLE,
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=18,
                pady=12,
                cursor="hand2",
                font=("Segoe UI", 10)
            )

            btn.pack(fill="x", padx=7, pady=2)

            self.nav_buttons[name] = btn

        self.content = tk.Frame(body, bg=BG)

        self.content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=18,
            pady=16
        )

        bottom = tk.Frame(
            self.root,
            bg="#10172b",
            height=32
        )

        bottom.pack(fill="x")
        bottom.pack_propagate(False)

        self.label(
            bottom,
            "ALU | Registers | Opcode Decoder | Status Flags",
            9,
            MUTED,
            bg="#10172b"
        ).pack(side="left", padx=15)

        self.status_label = self.label(
            bottom,
            "Ready",
            9,
            GREEN,
            bg="#10172b"
        )

        self.status_label.pack(side="right", padx=15)

    def clear_content(self):

        for child in self.content.winfo_children():
            child.destroy()

    def heading(self, title, subtitle):

        self.label(
            self.content,
            title,
            22,
            TEXT,
            True,
            BG
        ).pack(anchor="w")

        self.label(
            self.content,
            subtitle,
            10,
            MUTED,
            bg=BG
        ).pack(anchor="w", pady=(3, 15))

    def set_status(self, text, color=GREEN):

        self.status_var.set(text)

        self.status_label.configure(
            text=text,
            fg=color
        )

    # ==========================
    # NAVIGATION
    # ==========================

    def show_page(self, page):

        self.clear_content()

        for name, btn in self.nav_buttons.items():

            btn.configure(
                bg=PURPLE if name == page else "#10172b"
            )

        if page == "Home":
            self.home_page()

        elif page == "ALU Calculator":
            self.calculator_page()

        elif page == "Logic Gates":
            self.logic_page()

        elif page == "Bitwise Unit":
            self.bitwise_page()

        elif page == "Binary Tools":
            self.binary_page()

        elif page == "Architecture":
            self.architecture_page()

        elif page == "Execution History":
            self.history_page()

        else:
            self.about_page()

    # ==========================
    # HOME PAGE
    # ==========================

    def home_page(self):

        self.heading(
            "Arithmetic Logic Unit",
            "CPU-style ALU and datapath simulator"
        )

        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x", pady=10)

        cards = [
            ("SUPPORTED OPERATIONS", "24"),
            ("BIT WIDTHS", "4 / 8 / 16 / 32 / 64"),
            ("STATUS FLAGS", "5"),
            ("OUTPUT REGISTER", str(self.register_out))
        ]

        for title, value in cards:

            card = tk.Frame(
                stats,
                bg=PANEL,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5
            )

            self.label(
                card,
                title,
                8,
                MUTED,
                True
            ).pack(anchor="w", padx=12, pady=10)

            self.label(
                card,
                value,
                15,
                CYAN,
                True
            ).pack(anchor="w", padx=12, pady=10)

        self.calculator_controls(self.content, compact=True)

        self.architecture_canvas(self.content, 220)

    # ==========================
    # INPUT CONTROLS
    # ==========================

    def entry(self, parent, variable, width=15):

        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            bg="#0d1427",
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            font=("Consolas", 11)
        )

    def calculator_controls(self, parent, compact=False,
                            category=None):

        panel = self.panel(
            parent,
            "CONTROL UNIT / INPUT REGISTERS"
        )

        panel.pack(fill="x", pady=(0, 12))

        inner = tk.Frame(panel, bg=PANEL)
        inner.pack(fill="x", padx=14, pady=12)

        row = tk.Frame(inner, bg=PANEL)
        row.pack(fill="x", pady=5)

        self.label(
            row, "Register A", 10, MUTED, True
        ).pack(side="left")

        self.entry(
            row, self.a_var, 13
        ).pack(side="left", padx=10)

        self.label(
            row, "Register B", 10, MUTED, True
        ).pack(side="left")

        self.entry(
            row, self.b_var, 13
        ).pack(side="left", padx=10)

        row2 = tk.Frame(inner, bg=PANEL)
        row2.pack(fill="x", pady=8)

        self.label(
            row2, "Operation", 10, MUTED, True
        ).pack(side="left")

        choices = category if category else ALL_OPS

        ttk.Combobox(
            row2,
            textvariable=self.op_var,
            values=choices,
            state="readonly",
            width=12
        ).pack(side="left", padx=10)

        self.label(
            row2, "Bit width", 10, MUTED, True
        ).pack(side="left", padx=5)

        ttk.Combobox(
            row2,
            textvariable=self.width_var,
            values=[4, 8, 16, 32, 64],
            state="readonly",
            width=5
        ).pack(side="left")

        self.label(
            row2, "Bit index", 10, MUTED, True
        ).pack(side="left", padx=5)

        tk.Spinbox(
            row2,
            from_=0,
            to=63,
            textvariable=self.bit_var,
            width=4
        ).pack(side="left")

        tk.Checkbutton(
            row2,
            text="Signed mode",
            variable=self.signed_var,
            bg=PANEL,
            fg=TEXT,
            selectcolor=PANEL2,
            activebackground=PANEL
        ).pack(side="left", padx=10)

        row3 = tk.Frame(inner, bg=PANEL)
        row3.pack(fill="x", pady=8)

        self.button(
            row3,
            "EXECUTE",
            self.execute,
            True
        ).pack(side="left")

        self.button(
            row3,
            "RESET",
            self.reset
        ).pack(side="left", padx=8)

        self.button(
            row3,
            "CLEAR",
            self.clear
        ).pack(side="left")

    # ==========================
    # CALCULATOR PAGE
    # ==========================

    def calculator_page(self):

        self.heading(
            "ALU Calculator",
            "Execute arithmetic and logical operations"
        )

        self.calculator_controls(self.content)
        self.results_panel(self.content)
        self.flags_panel(self.content)

    def results_panel(self, parent):

        panel = self.panel(
            parent,
            "RESULT REGISTER / OUTPUT"
        )

        panel.pack(fill="x", pady=10)

        self.result_text = tk.Text(
            panel,
            height=7,
            bg="#0d1427",
            fg=TEXT,
            relief="flat",
            font=("Consolas", 10)
        )

        self.result_text.pack(
            fill="x",
            padx=12,
            pady=12
        )

        self.result_text.insert(
            "1.0",
            "Execute an operation to display the result."
        )

        self.result_text.configure(state="disabled")

    # ==========================
    # FLAGS
    # ==========================

    def flags_panel(self, parent):

        panel = self.panel(
            parent,
            "STATUS / CONDITION FLAGS"
        )

        panel.pack(fill="x")

        grid = tk.Frame(panel, bg=PANEL)
        grid.pack(fill="x", padx=12, pady=12)

        self.flag_labels = {}

        descriptions = [
            ("Z", "Zero"),
            ("C", "Carry"),
            ("S", "Sign"),
            ("V", "Overflow"),
            ("P", "Parity")
        ]

        for i, (key, name) in enumerate(descriptions):

            cell = tk.Frame(grid, bg=PANEL2)

            cell.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=4
            )

            grid.grid_columnconfigure(i, weight=1)

            self.label(
                cell,
                f"{key} - {name}",
                9,
                MUTED,
                True,
                PANEL2
            ).pack(pady=8)

            value = self.label(
                cell,
                "—",
                18,
                CYAN,
                True,
                PANEL2
            )

            value.pack(pady=8)

            self.flag_labels[key] = value

    # ==========================
    # LOGIC PAGE
    # ==========================

    def logic_page(self):

        self.heading(
            "Logic Unit",
            "Boolean logic operations"
        )

        self.calculator_controls(
            self.content,
            category=LOGICAL
        )

        self.results_panel(self.content)
        self.flags_panel(self.content)

        panel = self.panel(
            self.content,
            "LOGIC TRUTH TABLE"
        )

        panel.pack(fill="x", pady=10)

        tree = ttk.Treeview(
            panel,
            columns=("A", "B", "AND", "OR", "XOR"),
            show="headings",
            height=4
        )

        for col in tree["columns"]:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor="center")

        for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:

            tree.insert(
                "",
                "end",
                values=(a, b, a & b, a | b, a ^ b)
            )

        tree.pack(fill="x", padx=12, pady=12)

    # ==========================
    # BITWISE PAGE
    # ==========================

    def bitwise_page(self):

        self.heading(
            "Bit Manipulation Unit",
            "Shift, rotate and individual bit operations"
        )

        self.calculator_controls(
            self.content,
            category=BITWISE
        )

        self.results_panel(self.content)
        self.flags_panel(self.content)

        panel = self.panel(
            self.content,
            "BIT OPERATION INFORMATION"
        )

        panel.pack(fill="x", pady=10)

        self.label(
            panel,
            "LSL: Logical Shift Left\n"
            "LSR: Logical Shift Right\n"
            "ASR: Arithmetic Shift Right\n"
            "ROL: Rotate Left\n"
            "ROR: Rotate Right\n"
            "BSET: Set a selected bit\n"
            "BCLR: Clear a selected bit\n"
            "BTST: Test a selected bit",
            10,
            MUTED,
            bg=PANEL,
            justify="left"
        ).pack(anchor="w", padx=15, pady=15)

    # ==========================
    # BINARY CONVERTER
    # ==========================

    def binary_page(self):

        self.heading(
            "Binary Tools",
            "Binary, decimal and hexadecimal converter"
        )

        panel = self.panel(
            self.content,
            "NUMBER CONVERTER"
        )

        panel.pack(fill="x")

        form = tk.Frame(panel, bg=PANEL)
        form.pack(fill="x", padx=14, pady=14)

        self.convert_input = tk.StringVar(value="35")
        self.convert_base = tk.StringVar(value="Decimal")

        self.label(
            form,
            "Input",
            10,
            MUTED,
            True
        ).grid(row=0, column=0)

        self.entry(
            form,
            self.convert_input,
            20
        ).grid(row=1, column=0, padx=8)

        self.label(
            form,
            "Base",
            10,
            MUTED,
            True
        ).grid(row=0, column=1)

        ttk.Combobox(
            form,
            textvariable=self.convert_base,
            values=[
                "Decimal",
                "Binary",
                "Hexadecimal"
            ],
            state="readonly",
            width=15
        ).grid(row=1, column=1, padx=8)

        self.button(
            form,
            "CONVERT",
            self.convert_numbers,
            True
        ).grid(row=1, column=2, padx=10)

        self.convert_output = tk.Text(
            panel,
            height=7,
            bg="#0d1427",
            fg=TEXT,
            font=("Consolas", 10),
            relief="flat"
        )

        self.convert_output.pack(
            fill="x",
            padx=14,
            pady=14
        )

        self.convert_output.insert(
            "1.0",
            "Conversion results will appear here."
        )

        self.convert_output.configure(state="disabled")

    def convert_numbers(self):

        try:

            raw = self.convert_input.get().strip()
            base = self.convert_base.get()

            if base == "Decimal":
                value = int(raw, 10)

            elif base == "Binary":
                value = int(raw, 2)

            else:
                value = int(raw, 16)

            width = self.width_var.get()
            unsigned = value & mask_for(width)

            signed = to_signed(unsigned, width)

            output = (
                f"Original Value : {value}\n"
                f"Binary         : {format_binary(unsigned, width)}\n"
                f"Unsigned       : {unsigned}\n"
                f"Signed         : {signed}\n"
                f"Hexadecimal    : 0x{unsigned:0{(width+3)//4}X}\n"
                f"Bit Width      : {width}"
            )

            self.replace_text(
                self.convert_output,
                output
            )

            self.set_status("Conversion successful")

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Enter a valid number."
            )

    # ==========================
    # ARCHITECTURE PAGE
    # ==========================

    def architecture_page(self):

        self.heading(
            "ALU Architecture",
            "Simplified CPU datapath visualization"
        )

        self.architecture_canvas(
            self.content,
            390
        )

        panel = self.panel(
            self.content,
            "DATA FLOW"
        )

        panel.pack(fill="x", pady=10)

        self.label(
            panel,
            "1. Register A and Register B hold input operands.\n"
            "2. Opcode decoder selects the required operation.\n"
            "3. ALU performs arithmetic or logic operations.\n"
            "4. Result register stores the output.\n"
            "5. Status register stores condition flags.",
            10,
            MUTED,
            bg=PANEL,
            justify="left"
        ).pack(anchor="w", padx=15, pady=15)

    def architecture_canvas(self, parent, height=250):

        panel = self.panel(
            parent,
            "ALU DATAPATH ARCHITECTURE"
        )

        panel.pack(fill="x", pady=10)

        canvas = tk.Canvas(
            panel,
            height=height,
            bg="#0d1427",
            highlightthickness=0
        )

        canvas.pack(fill="x", padx=10, pady=10)

        canvas.update_idletasks()

        w = max(canvas.winfo_width(), 850)
        y = height // 2

        self.draw_box(
            canvas,
            25, y-75, 160, y-15,
            "REGISTER A",
            "Operand A"
        )

        self.draw_box(
            canvas,
            25, y+15, 160, y+75,
            "REGISTER B",
            "Operand B"
        )

        canvas.create_polygon(
            w*0.39, y-100,
            w*0.58, y-75,
            w*0.63, y,
            w*0.58, y+75,
            w*0.39, y+100,
            w*0.42, y,
            fill="#263e91",
            outline=CYAN,
            width=2
        )

        canvas.create_text(
            w*0.51,
            y-8,
            text="ALU",
            fill="white",
            font=("Segoe UI", 22, "bold")
        )

        self.draw_box(
            canvas,
            w-175, y-45, w-25, y+35,
            "RESULT",
            "Output Register"
        )

        self.draw_box(
            canvas,
            w*0.40, y+112, w*0.60, y+165,
            "CONTROL UNIT",
            "Opcode Decoder"
        )

        self.draw_box(
            canvas,
            w*0.68, y+112, w*0.88, y+165,
            "STATUS REGISTER",
            "Z C S V P"
        )

        canvas.create_line(
            185, y-45, w*0.39, y,
            fill=CYAN,
            width=3,
            arrow=tk.LAST
        )

        canvas.create_line(
            185, y+45, w*0.39, y,
            fill=CYAN,
            width=3,
            arrow=tk.LAST
        )

        canvas.create_line(
            w*0.63, y, w-175, y-5,
            fill=GREEN,
            width=3,
            arrow=tk.LAST
        )

    def draw_box(self, canvas, x1, y1, x2, y2, title, sub):

        canvas.create_rectangle(
            x1, y1, x2, y2,
            fill="#123e72",
            outline=CYAN,
            width=2
        )

        canvas.create_text(
            (x1+x2)/2,
            (y1+y2)/2-8,
            text=title,
            fill="white",
            font=("Segoe UI", 10, "bold")
        )

        canvas.create_text(
            (x1+x2)/2,
            (y1+y2)/2+12,
            text=sub,
            fill="#dce5ff",
            font=("Segoe UI", 8)
        )

    # ==========================
    # EXECUTION HISTORY
    # ==========================

    def history_page(self):

        self.heading(
            "Execution History",
            "Review and export previous operations"
        )

        panel = self.panel(
            self.content,
            "ALU EXECUTION HISTORY"
        )

        panel.pack(fill="both", expand=True)

        toolbar = tk.Frame(panel, bg=PANEL)
        toolbar.pack(fill="x", padx=12, pady=10)

        self.button(
            toolbar,
            "EXPORT CSV",
            self.export_csv,
            True
        ).pack(side="left")

        self.button(
            toolbar,
            "EXPORT JSON",
            self.export_json
        ).pack(side="left", padx=8)

        self.button(
            toolbar,
            "CLEAR HISTORY",
            self.clear_history
        ).pack(side="left")

        columns = (
            "time", "width", "operation",
            "a", "b", "result", "flags"
        )

        self.history_tree = ttk.Treeview(
            panel,
            columns=columns,
            show="headings"
        )

        headings = {
            "time": "Time",
            "width": "Bits",
            "operation": "Operation",
            "a": "Register A",
            "b": "Register B",
            "result": "Result",
            "flags": "Z C S V P"
        }

        for col in columns:

            self.history_tree.heading(
                col,
                text=headings[col]
            )

            self.history_tree.column(
                col,
                width=110,
                anchor="center"
            )

        self.history_tree.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        for item in self.history:
            self.insert_history(item)

    def insert_history(self, item):

        if hasattr(self, "history_tree"):

            if not self.history_tree.winfo_exists():
                return

            flags = item["flags"]

            flag_text = " ".join(
                str(flags[k])
                for k in ("Z", "C", "S", "V", "P")
            )

            self.history_tree.insert(
                "",
                0,
                values=(
                    item["time"],
                    item["width"],
                    item["op"],
                    item["a"],
                    item["b"],
                    item["result"],
                    flag_text
                )
            )

    def clear_history(self):

        if messagebox.askyesno(
            "Clear History",
            "Delete all execution history?"
        ):

            self.history.clear()

            for row in self.history_tree.get_children():
                self.history_tree.delete(row)

            self.set_status("History cleared")

    def export_csv(self):

        if not self.history:

            messagebox.showinfo(
                "History",
                "No execution history available."
            )

            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return

        with open(
            path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(self.history[0].keys())
            )

            writer.writeheader()
            writer.writerows(self.history)

        messagebox.showinfo(
            "Export",
            "CSV exported successfully."
        )

    def export_json(self):

        if not self.history:

            messagebox.showinfo(
                "History",
                "No execution history available."
            )

            return

        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )

        if not path:
            return

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.history,
                file,
                indent=4
            )

        messagebox.showinfo(
            "Export",
            "JSON exported successfully."
        )

    # ==========================
    # ABOUT PAGE
    # ==========================

    def about_page(self):

        self.heading(
            "About ALU Simulator",
            "Educational CPU-style ALU software"
        )

        panel = self.panel(
            self.content,
            "PROJECT INFORMATION"
        )

        panel.pack(fill="x")

        information = """
ALU SIMULATOR v1.0

This application simulates an Arithmetic Logic Unit.

SUPPORTED OPERATIONS

Arithmetic:
ADD, SUB, MUL, DIV, MOD, INC, DEC, NEG, CMP

Logical:
AND, OR, NOT, XOR, NAND, NOR, XNOR

Bitwise:
LSL, LSR, ASR, ROL, ROR, BSET, BCLR, BTST

REGISTER WIDTHS:
4-bit, 8-bit, 16-bit, 32-bit and 64-bit.

STATUS FLAGS:

Z = Zero Flag
C = Carry Flag
S = Sign Flag
V = Overflow Flag
P = Parity Flag

This is a software simulation of ALU and datapath
behavior. It is not a physical processor or
transistor-level hardware emulator.
"""

        self.label(
            panel,
            information,
            10,
            MUTED,
            bg=PANEL,
            justify="left"
        ).pack(anchor="w", padx=18, pady=18)

    # ==========================
    # EXECUTION ENGINE
    # ==========================

    def parse_inputs(self):

        width = int(self.width_var.get())
        mask = mask_for(width)

        try:

            a = int(self.a_var.get().strip(), 0)
            b = int(self.b_var.get().strip(), 0)

        except ValueError:

            try:

                a = int(self.a_var.get().strip(), 10)
                b = int(self.b_var.get().strip(), 10)

            except ValueError:

                raise ValueError(
                    "Enter valid integer operands."
                )

        if not 0 <= a <= mask:

            raise ValueError(
                f"Register A must be between 0 and {mask}."
            )

        if not 0 <= b <= mask:

            raise ValueError(
                f"Register B must be between 0 and {mask}."
            )

        return a, b, width

    def execute(self):

        try:

            a, b, width = self.parse_inputs()

            op = self.op_var.get()
            bit_index = int(self.bit_var.get())

            result = alu_execute(
                op,
                a,
                b,
                width,
                self.signed_var.get(),
                bit_index
            )

            self.register_a = a
            self.register_b = b
            self.register_out = result["result"]

            self.result = result

            self.show_result(result)
            self.show_flags(result)

            flags = {
                "Z": result["zero"],
                "C": result["carry"],
                "S": result["sign"],
                "V": result["overflow"],
                "P": result["parity"]
            }

            item = {
                "time": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "width": width,
                "mode": (
                    "Signed"
                    if self.signed_var.get()
                    else "Unsigned"
                ),
                "op": op,
                "a": a,
                "b": b,
                "result": result["result"],
                "binary": format_binary(
                    result["result"],
                    width
                ),
                "hex": hex(result["result"]),
                "opcode": result["opcode"],
                "flags": flags,
                "detail": result["detail"]
            }

            self.history.append(item)
            self.insert_history(item)

            self.set_status(
                f"{op} executed successfully"
            )

        except (ValueError, ZeroDivisionError) as error:

            messagebox.showerror(
                "ALU Execution Error",
                str(error)
            )

            self.set_status(
                "Execution error",
                RED
            )

    def show_result(self, result):

        width = result["width"]
        value = result["result"]

        signed_value = to_signed(
            value,
            width
        )

        output = (
            f"Operation       : {self.op_var.get()}\n"
            f"Opcode          : {result['opcode']}\n"
            f"Details         : {result['detail']}\n"
            f"Binary Result   : {format_binary(value, width)}\n"
            f"Unsigned Result : {value}\n"
            f"Signed Result   : {signed_value}\n"
            f"Hex Result      : 0x{value:0{(width+3)//4}X}\n"
            f"Width           : {width} bits"
        )

        self.replace_text(
            self.result_text,
            output
        )

    def show_flags(self, result):

        values = {
            "Z": result["zero"],
            "C": result["carry"],
            "S": result["sign"],
            "V": result["overflow"],
            "P": result["parity"]
        }

        for key, value in values.items():

            self.flag_labels[key].configure(
                text=str(value),
                fg=GREEN if value else MUTED
            )

    # ==========================
    # TEXT UTILITIES
    # ==========================

    def replace_text(self, widget, content):

        widget.configure(state="normal")

        widget.delete(
            "1.0",
            "end"
        )

        widget.insert(
            "1.0",
            content
        )

        widget.configure(state="disabled")

    # ==========================
    # RESET AND CLEAR
    # ==========================

    def reset(self):

        self.a_var.set("0")
        self.b_var.set("0")
        self.op_var.set("ADD")

        self.bit_var.set(0)
        self.width_var.set(8)
        self.signed_var.set(False)

        self.clear()

        self.set_status("Registers reset")

    def clear(self):

        self.result = None
        self.register_out = 0

        if hasattr(self, "result_text"):

            self.replace_text(
                self.result_text,
                "Execute an operation to display the result."
            )

        if hasattr(self, "flag_labels"):

            for label in self.flag_labels.values():

                label.configure(
                    text="—",
                    fg=CYAN
                )

        self.set_status("Output cleared")


# ==============================
# ALU CORE TESTS
# ==============================

def run_self_tests():

    assert alu_execute("ADD", 255, 1, 8)["result"] == 0

    assert alu_execute("ADD", 255, 1, 8)["carry"] == 1

    assert alu_execute("SUB", 5, 3, 8)["result"] == 2

    assert alu_execute("SUB", 3, 5, 8)["carry"] == 0

    assert alu_execute("AND", 12, 10, 8)["result"] == 8

    assert alu_execute("XOR", 12, 10, 8)["result"] == 6

    assert alu_execute("NOT", 0, 0, 8)["result"] == 255

    assert alu_execute("LSL", 128, 0, 8)["carry"] == 1

    assert alu_execute("ROL", 129, 0, 8)["result"] == 3

    assert alu_execute("ROR", 1, 0, 8)["result"] == 128

    assert alu_execute(
        "BSET", 0, 0, 8, bit_index=3
    )["result"] == 8

    assert alu_execute(
        "BCLR", 15, 0, 8, bit_index=2
    )["result"] == 11

    assert alu_execute(
        "BTST", 8, 0, 8, bit_index=3
    )["result"] == 1

    assert alu_execute(
        "ADD", 127, 1, 8, signed_mode=True
    )["overflow"] == 1

    assert alu_execute(
        "DIV", 7, 2, 8
    )["result"] == 3

    assert alu_execute(
        "DIV", 253, 2, 8, signed_mode=True
    )["result"] == 255

    return True


# ==============================
# APPLICATION START
# ==============================

if __name__ == "__main__":

    try:

        run_self_tests()

    except AssertionError:

        raise SystemExit(
            "ALU self-test failed."
        )

    root = tk.Tk()

    app = ALUSimulator(root)

    root.mainloop()