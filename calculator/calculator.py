import ast
import operator
import tkinter as tk
from pathlib import Path

WINDOW_WIDTH = 350
WINDOW_HEIGHT = 660

BTN_SIZE = 75
BTN_GAP = 10
PAD_X = (WINDOW_WIDTH - (BTN_SIZE * 4 + BTN_GAP * 3)) 
ZERO_WIDTH = BTN_SIZE * 2 + BTN_GAP                        
START_Y = 230

ASSETS_DIR = Path("assets")
BG_FILE = ASSETS_DIR / "bg.png"
BTN_FILE = ASSETS_DIR / "btn.png"
BTN_ZERO_FILE = ASSETS_DIR / "btn_zero.png"
BTN_ACCENT_FILE = ASSETS_DIR / "btn_accent.png"

EXPR_COLOR = "#E5E7EB"
RESULT_COLOR = "#FFFFFF"
BTN_TEXT_COLOR =  "#000000"
FALLBACK_BG = "#231F20"

BUTTONS = [
    ("C", 0, 0, 1, "accent"), ("(", 0, 1, 1, "normal"), (")", 0, 2, 1, "normal"), ("÷", 0, 3, 1, "normal"),
    ("1", 1, 0, 1, "normal"), ("2", 1, 1, 1, "normal"), ("3", 1, 2, 1, "normal"), ("×", 1, 3, 1, "normal"),
    ("4", 2, 0, 1, "normal"), ("5", 2, 1, 1, "normal"), ("6", 2, 2, 1, "normal"), ("-", 2, 3, 1, "normal"),
    ("7", 3, 0, 1, "normal"), ("8", 3, 1, 1, "normal"), ("9", 3, 2, 1, "normal"), ("+", 3, 3, 1, "normal"),
    ("0", 4, 0, 2, "zero"), (".", 4, 2, 1, "normal"), ("=", 4, 3, 1, "accent")
]

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}

def safe_eval(expression: str) -> float | int:
    normalized = expression.replace("×", "*").replace("÷", "/")
    tree = ast.parse(normalized, mode="eval")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Ділення на нуль")
            return SAFE_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](_eval(node.operand))
        raise ValueError("Некоректний вираз")

    return _eval(tree)


def make_fallback_image(width: int, height: int, color: str) -> tk.PhotoImage:
    img = tk.PhotoImage(width=width, height=height)
    img.put(color, to=(0, 0, width, height))
    return img


class GravityCalculator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Gravity Falls Calculator")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        self.expression = ""
        self.result_text = ""

        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            highlightthickness=0,
            bg=FALLBACK_BG,
        )
        self.canvas.pack(fill="both", expand=True)

        self.images = {}
        self._load_images()
        self._build_ui()
        self._bind_keyboard()

    def _load_images(self):
        self.images["bg"] = (
            tk.PhotoImage(file=str(BG_FILE))
            if BG_FILE.exists()
            else make_fallback_image(WINDOW_WIDTH, WINDOW_HEIGHT, "#3A2E2A")
        )
        self.images["normal"] = (
            tk.PhotoImage(file=str(BTN_FILE))
            if BTN_FILE.exists()
            else make_fallback_image(BTN_SIZE, BTN_SIZE, "#D8D3C8")
        )
        self.images["zero"] = (
            tk.PhotoImage(file=str(BTN_ZERO_FILE))
            if BTN_ZERO_FILE.exists()
            else make_fallback_image(ZERO_WIDTH, BTN_SIZE, "#D8D3C8")
        )
        self.images["accent"] = (
            tk.PhotoImage(file=str(BTN_ACCENT_FILE))
            if BTN_ACCENT_FILE.exists()
            else make_fallback_image(BTN_SIZE, BTN_SIZE, "#D9A441")
        )

    def _build_ui(self):
        self.canvas.create_image(0, 0, image=self.images["bg"], anchor="nw")

        self.expr_id = self.canvas.create_text(
            WINDOW_WIDTH - PAD_X - 8,
            105,
            text="",
            anchor="e",
            fill=EXPR_COLOR,
            font=("Segoe UI", 32),
        )
        self.result_id = self.canvas.create_text(
            WINDOW_WIDTH - PAD_X - 8,
            170,
            text="",
            anchor="e",
            fill=RESULT_COLOR,
            font=("Segoe UI", 36, "bold"),
        )

        grid_width = BTN_SIZE * 4 + BTN_GAP * 3         
        offset_x = (WINDOW_WIDTH - grid_width) // 2    

        for idx, (label, row, col, span, kind) in enumerate(BUTTONS):
            x1 = offset_x + col * (BTN_SIZE + BTN_GAP)
            y1 = START_Y + row * (BTN_SIZE + BTN_GAP)
            width = span * BTN_SIZE + (span - 1) * BTN_GAP
            cx = x1 + width / 2
            cy = y1 + BTN_SIZE / 2

            img = self.images[kind]
            tag = f"btn_{idx}"
            self.canvas.create_image(x1, y1, image=img, anchor="nw", tags=tag)
            self.canvas.create_text(
                cx,
                cy,
                text=label,
                fill=BTN_TEXT_COLOR,
                font=("Segoe UI", 26),
                tags=tag,
            )
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, lbl=label: self.on_click(lbl))

    def _refresh(self):
        self.canvas.itemconfigure(self.expr_id, text=self.expression)
        self.canvas.itemconfigure(self.result_id, text=self.result_text)

    def on_click(self, label: str):
        if label == "C":
            self.expression = ""
            self.result_text = ""
        elif label == "=":
            if not self.expression:
                return
            try:
                value = safe_eval(self.expression)
                if isinstance(value, float) and value.is_integer():
                    value = int(value)
                else:
                    value = round(value, 8)
                self.result_text = f"={value}"
            except ZeroDivisionError:
                self.result_text = "=Ділення на 0"
            except Exception:
                self.result_text = "=Помилка"
        else:
            if self.result_text and label not in ("+", "-", "×", "÷"):
                self.expression = ""
                self.result_text = ""
            self.expression += label

        self._refresh()

    def _bind_keyboard(self):
        key_map = {
            "Return": "=",
            "KP_Enter": "=",
            "Escape": "C",
            "asterisk": "×",
            "slash": "÷",
        }

        def _on_key(event):
            symbol = key_map.get(event.keysym, event.char)
            if symbol in "0123456789+-×÷().=C":
                self.on_click(symbol)
            elif event.keysym == "BackSpace":
                self.expression = self.expression[:-1]
                self._refresh()

        self.root.bind("<Key>", _on_key)


if __name__ == "__main__":
    root = tk.Tk()
    app = GravityCalculator(root)
    root.mainloop()