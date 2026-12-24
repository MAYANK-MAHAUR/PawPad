import ast
import time
import tkinter as tk
from pathlib import Path


SCALE = 6
SCREEN_X = 66
SCREEN_Y = 113
PIXEL = "#e0f7ff"
FRAME_NAMES = ("IDLE_OPEN", "IDLE_BLINK", "DANCE_L", "SLEEP_1", "SLEEP_2")


def evaluate_frame(node, frames):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.List):
        return [evaluate_frame(item, frames) for item in node.elts]
    if isinstance(node, ast.Name) and node.id in frames:
        return frames[node.id]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return evaluate_frame(node.left, frames) + evaluate_frame(node.right, frames)
    if isinstance(node, ast.Subscript):
        value = evaluate_frame(node.value, frames)
        if isinstance(node.slice, ast.Slice):
            lower = evaluate_frame(node.slice.lower, frames) if node.slice.lower else None
            upper = evaluate_frame(node.slice.upper, frames) if node.slice.upper else None
            step = evaluate_frame(node.slice.step, frames) if node.slice.step else None
            return value[slice(lower, upper, step)]
        return value[evaluate_frame(node.slice, frames)]
    raise ValueError(f"Unsupported sprite expression: {ast.dump(node)}")


def load_firmware_frames():
    firmware = Path(__file__).resolve().parent / "firmware" / "code.py"
    tree = ast.parse(firmware.read_text(encoding="utf-8"))
    frames = {}

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in FRAME_NAMES:
                    frames[target.id] = evaluate_frame(node.value, frames)

    missing = set(FRAME_NAMES) - frames.keys()
    if missing:
        raise ValueError(f"Missing OLED frames in {firmware}: {', '.join(sorted(missing))}")

    frames["DANCE_R"] = [row[::-1] for row in frames["DANCE_L"]]
    return frames


class OledPreview:
    def __init__(self, root):
        self.root = root
        self.root.title("PawPad OLED Preview")
        self.root.resizable(False, False)
        self.root.configure(bg="#111820")

        self.canvas = tk.Canvas(
            root,
            width=900,
            height=600,
            bg="#111820",
            highlightthickness=0,
        )
        self.canvas.pack()
        self.frames = load_firmware_frames()
        self.layer = 0
        self.last_press = time.monotonic()
        self.last_anim = 0.0
        self.dance_toggle = False
        self.sleep_toggle = False
        self.asleep = False
        self.current_frame = None
        self.pressed = set()
        self.chord_latched = False

        self.canvas.create_text(
            40,
            38,
            text="PAWPAD  |  OLED PREVIEW",
            fill="#e5edf2",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        )
        self.canvas.create_text(
            40,
            66,
            text="128 x 64 display  |  real animation frames from firmware/code.py",
            fill="#9aabb7",
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.mode_badge = self.canvas.create_text(
            860,
            43,
            text="MEDIA MODE",
            fill="#79e3d2",
            font=("Segoe UI", 10, "bold"),
            anchor="e",
        )

        self.canvas.create_rectangle(
            40,
            90,
            860,
            520,
            fill="#26313b",
            outline="#3d4c59",
            width=2,
        )
        self.canvas.create_rectangle(
            SCREEN_X,
            SCREEN_Y,
            SCREEN_X + 128 * SCALE,
            SCREEN_Y + 64 * SCALE,
            fill="#020608",
            outline="#10191f",
            width=2,
        )
        self.canvas.create_text(
            40,
            562,
            text="Press 1-4 to animate  |  Press 1 + 4 together to switch modes",
            fill="#c4d2da",
            font=("Segoe UI", 11),
            anchor="w",
        )
        self.canvas.create_text(
            40,
            584,
            text="After 6 seconds idle the cat sleeps; after 120 seconds the display turns off.",
            fill="#8496a3",
            font=("Segoe UI", 9),
            anchor="w",
        )

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("<FocusOut>", self.on_focus_out)
        self.draw(self.frames["IDLE_OPEN"], force=True)
        self.root.after(50, self.tick)

    def draw(self, frame=None, force=False):
        if not force and frame is self.current_frame:
            return

        self.current_frame = frame
        self.canvas.delete("oled-content")

        if frame is not None:
            for y, row in enumerate(frame[:40]):
                for x, pixel in enumerate(row[:48]):
                    if pixel == "#":
                        x0 = SCREEN_X + (2 + x) * SCALE
                        y0 = SCREEN_Y + (12 + y) * SCALE
                        self.canvas.create_rectangle(
                            x0,
                            y0,
                            x0 + SCALE,
                            y0 + SCALE,
                            fill=PIXEL,
                            outline=PIXEL,
                            tags="oled-content",
                        )

            mode = "MEDIA" if self.layer == 0 else "MACRO"
            row1 = "1:Prv 2:Ply" if self.layer == 0 else "1:Cpy 2:Pst"
            row2 = "3:Nxt 4:Mut" if self.layer == 0 else "3:Und 4:Snp"
            for y, text in ((8, "PAWPAD v1.0"), (24, f"MODE: {mode}"), (40, row1), (54, row2)):
                self.canvas.create_text(
                    SCREEN_X + 56 * SCALE,
                    SCREEN_Y + y * SCALE,
                    text=text,
                    fill=PIXEL,
                    font=("Consolas", 21, "bold"),
                    anchor="w",
                    tags="oled-content",
                )

        self.canvas.itemconfigure(
            self.mode_badge,
            text="DISPLAY OFF" if frame is None else ("MEDIA MODE" if self.layer == 0 else "MACRO MODE"),
            fill="#8a98a2" if frame is None else ("#79e3d2" if self.layer == 0 else "#f2c879"),
        )

    def wake(self):
        self.asleep = False
        self.last_press = time.monotonic()

    def on_key_press(self, event):
        key = event.keysym
        if key not in {"1", "2", "3", "4"} or key in self.pressed:
            return

        self.pressed.add(key)
        if {"1", "4"}.issubset(self.pressed):
            if not self.chord_latched:
                self.chord_latched = True
                self.layer = 1 - self.layer
                self.wake()
                self.dance_toggle = not self.dance_toggle
                self.draw(self.frames["DANCE_L"] if self.dance_toggle else self.frames["DANCE_R"], force=True)
        elif not self.chord_latched:
            self.wake()
            self.dance_toggle = not self.dance_toggle
            self.draw(self.frames["DANCE_L"] if self.dance_toggle else self.frames["DANCE_R"], force=True)

    def on_key_release(self, event):
        self.pressed.discard(event.keysym)
        if not {"1", "4"}.issubset(self.pressed):
            self.chord_latched = False

    def on_focus_out(self, _event):
        self.pressed.clear()
        self.chord_latched = False

    def tick(self):
        now = time.monotonic()
        idle = now - self.last_press

        if idle > 120:
            if not self.asleep:
                self.asleep = True
                self.draw(None, force=True)
        elif idle > 6:
            if (now - self.last_anim) > 0.7:
                self.last_anim = now
                self.sleep_toggle = not self.sleep_toggle
                self.draw(self.frames["SLEEP_1"] if self.sleep_toggle else self.frames["SLEEP_2"])
        elif idle > 1:
            blinking = (idle % 2.8) > 2.65
            self.draw(self.frames["IDLE_BLINK"] if blinking else self.frames["IDLE_OPEN"])

        self.root.after(50, self.tick)


def main():
    root = tk.Tk()
    OledPreview(root)
    root.mainloop()


if __name__ == "__main__":
    main()
