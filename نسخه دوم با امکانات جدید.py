
import tkinter as tk
import random

# تنظیمات بازی
SIZE = 8
CELL = 52
BOARD_SIZE = SIZE * CELL
PADDING = 22

# رنگ بندی برنامه
BG_COLOR = "#4F7942"
PANEL_COLOR = "#F4EBD0"
LIGHT_COLOR = "#F4EBD0"
DARK_COLOR = "#A3B18A"

GREEN_COLOR = "#006400"
GREEN_HOVER = "#004B00"
BUTTON_TEXT_COLOR = "#F0DECB"

RESET_COLOR = "#E9C46A"
RESET_HOVER = "#D4A93F"
TEXT_COLOR = "#000000"


# محاسبه تعداد برخورد وزیرها
def calculate_conflicts(state):
    conflicts = 0

    for col1 in range(8):
        for col2 in range(col1 + 1, 8):
            row1 = state[col1]
            row2 = state[col2]

            if row1 == row2 or abs(row1 - row2) == abs(col1 - col2):
                conflicts += 1

    return conflicts


# انتخاب والد
def select_parent(population):
    candidates = random.sample(population, 4)
    best = candidates[0]

    for candidate in candidates:
        if calculate_conflicts(candidate) < calculate_conflicts(best):
            best = candidate

    return best


# الگوریتم ژنتیک
def genetic_algorithm():
    population_size = 100
    mutation_rate = 0.08

    for attempt in range(20):
        population = []

        for i in range(population_size):
            state = []

            for j in range(8):
                state.append(random.randint(0, 7))

            population.append(state)

        best_state = min(population, key=calculate_conflicts)
        best_score = calculate_conflicts(best_state)
        path = [best_state.copy()]

        for generation in range(1000):
            current_best = min(population, key=calculate_conflicts)
            current_score = calculate_conflicts(current_best)

            if current_score < best_score:
                best_score = current_score
                best_state = current_best.copy()
                path.append(best_state.copy())

            if best_score == 0:
                return path

            new_population = [best_state.copy()]

            while len(new_population) < population_size:
                parent1 = select_parent(population)
                parent2 = select_parent(population)

                point = random.randint(1, 7)

                child1 = parent1[:point] + parent2[point:]
                child2 = parent2[:point] + parent1[point:]

                for col in range(8):
                    if random.random() < mutation_rate:
                        child1[col] = random.randint(0, 7)

                    if random.random() < mutation_rate:
                        child2[col] = random.randint(0, 7)

                new_population.append(child1)

                if len(new_population) < population_size:
                    new_population.append(child2)

            population = new_population

    return None


# کلاس اصلی بازی
class EightQueensGame:

    def __init__(self, root):
        self.root = root

        self.root.title("بازی هوشمند ۸ وزیر")
        self.root.geometry("760x760")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.state = None
        self.path = []
        self.animation_index = 0
        self.busy = False
        self.animation_id = None

        # عنوان برنامه
        title = tk.Label(
            root,
            text="بازی هوشمند ۸ وزیر",
            font=("Tahoma", 22, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        title.pack(pady=(8, 2))

        # زیرعنوان
        subtitle = tk.Label(
            root,
            text="الگوریتم ژنتیک  |  Genetic Algorithm",
            font=("Tahoma", 10, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        subtitle.pack(pady=(0, 6))

        self.create_info_panel()

        # صفحه شطرنج
        self.canvas = tk.Canvas(
            root,
            width=BOARD_SIZE + 2 * PADDING,
            height=BOARD_SIZE + 2 * PADDING,
            bg=BG_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(pady=5)

        # دکمه ها
        buttons = tk.Frame(root, bg=BG_COLOR)
        buttons.pack(pady=8)

        # دکمه حل هوشمند
        self.solve_button = tk.Button(
            buttons,
            text="حل هوشمند",
            font=("Tahoma", 12, "bold"),
            bg=GREEN_COLOR,
            fg=BUTTON_TEXT_COLOR,
            activebackground=GREEN_HOVER,
            activeforeground=BUTTON_TEXT_COLOR,
            width=15,
            height=2,
            relief="flat",
            cursor="hand2",
            command=self.solve
        )
        self.solve_button.pack(side="right", padx=12)

        # دکمه پاک کردن
        self.reset_button = tk.Button(
            buttons,
            text="پاک کردن",
            font=("Tahoma", 12, "bold"),
            bg=RESET_COLOR,
            fg=TEXT_COLOR,
            activebackground=RESET_HOVER,
            activeforeground=TEXT_COLOR,
            width=15,
            height=2,
            relief="flat",
            cursor="hand2",
            command=self.reset
        )
        self.reset_button.pack(side="right", padx=12)

        self.add_hover(self.solve_button, GREEN_COLOR, GREEN_HOVER)
        self.add_hover(self.reset_button, RESET_COLOR, RESET_HOVER)

        # نوار وضعیت
        self.status_label = tk.Label(
            root,
            text="برای شروع، روی دکمه حل هوشمند کلیک کنید.",
            font=("Tahoma", 9),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            pady=9
        )
        self.status_label.pack(fill="x", padx=25, pady=(5, 10))

        self.draw_board()

    # ساخت پنل اطلاعات
    def create_info_panel(self):
        panel = tk.Frame(
            self.root,
            bg=PANEL_COLOR,
            highlightthickness=1,
            highlightbackground="#000000"
        )
        panel.pack(fill="x", padx=35, pady=5)

        self.conflict_label = tk.Label(
            panel,
            text="تعداد برخوردها: --",
            font=("Tahoma", 10, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        )
        self.conflict_label.pack(side="right", padx=15, pady=9)

        self.queen_label = tk.Label(
            panel,
            text="تعداد وزیرها: 0 از 8",
            font=("Tahoma", 10, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        )
        self.queen_label.pack(side="left", padx=15, pady=9)

    # تغییر رنگ هنگام رفتن موس روی دکمه
    def add_hover(self, button, normal_color, hover_color):
        button.bind(
            "<Enter>",
            lambda event: button.config(bg=hover_color)
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(bg=normal_color)
        )

    # به روزرسانی اطلاعات
    def update_stats(self):
        if self.state is None:
            self.conflict_label.config(text="تعداد برخوردها: --")
            self.queen_label.config(text="تعداد وزیرها: 0 از 8")

        else:
            conflicts = calculate_conflicts(self.state)
            queens = len(self.state)

            self.conflict_label.config(
                text=f"تعداد برخوردها: {conflicts}"
            )

            self.queen_label.config(
                text=f"تعداد وزیرها: {queens} از 8"
            )

    # رسم صفحه شطرنج
    def draw_board(self):
        self.canvas.delete("all")

        for row in range(8):
            for col in range(8):
                x1 = PADDING + col * CELL
                y1 = PADDING + row * CELL
                x2 = x1 + CELL
                y2 = y1 + CELL

                if (row + col) % 2 == 0:
                    color = LIGHT_COLOR
                else:
                    color = DARK_COLOR

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=color
                )

            self.canvas.create_text(
                PADDING - 12,
                PADDING + row * CELL + CELL // 2,
                text=str(8 - row),
                font=("Tahoma", 9, "bold"),
                fill=TEXT_COLOR
            )

        # حروف ستون ها
        for col in range(8):
            self.canvas.create_text(
                PADDING + col * CELL + CELL // 2,
                PADDING + BOARD_SIZE + 12,
                text=chr(65 + col),
                font=("Tahoma", 9, "bold"),
                fill=TEXT_COLOR
            )

        # کادر دور صفحه
        self.canvas.create_rectangle(
            PADDING,
            PADDING,
            PADDING + BOARD_SIZE,
            PADDING + BOARD_SIZE,
            outline=TEXT_COLOR,
            width=2
        )

        # نمایش وزیرها
        if self.state is not None:
            for col in range(8):
                row = self.state[col]

                x = PADDING + col * CELL + CELL // 2
                y = PADDING + row * CELL + CELL // 2

                self.canvas.create_text(
                    x,
                    y,
                    text="♛",
                    font=("Segoe UI Symbol", 34),
                    fill=TEXT_COLOR
                )

        self.update_stats()

    # شروع حل هوشمند
    def solve(self):
        if self.busy:
            return

        self.busy = True
        self.solve_button.config(state="disabled")

        self.status_label.config(
            text="الگوریتم در حال جستجوی پاسخ است..."
        )

        self.root.update_idletasks()

        self.path = genetic_algorithm()

        if self.path is None:
            self.status_label.config(
                text="پاسخی پیدا نشد. دوباره تلاش کنید."
            )
            self.finish()
            return

        self.animation_index = 0

        self.status_label.config(text="در حال نمایش")

        self.animate()

    # نمایش مرحله به مرحله پاسخ
    def animate(self):
        if self.animation_index < len(self.path):
            self.state = self.path[self.animation_index]

            self.draw_board()

            self.animation_index += 1

            self.animation_id = self.root.after(
                350,
                self.animate
            )

        else:
            self.finish()

    # پایان عملیات
    def finish(self):
        self.busy = False
        self.animation_id = None

        self.solve_button.config(state="normal")

        if self.state is not None and calculate_conflicts(self.state) == 0:
            self.status_label.config(
                text="پاسخ با موفقیت پیدا شد! هر ۸ وزیر بدون برخورد قرار گرفتند."
            )

        elif self.state is None:
            self.status_label.config(
                text="عملیات پایان یافت؛ پاسخی پیدا نشد."
            )

    # پاک کردن صفحه
    def reset(self):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None

        self.busy = False
        self.state = None
        self.path = []
        self.animation_index = 0

        self.solve_button.config(state="normal")

        self.status_label.config(
            text="صفحه پاک شد. برای شروع دوباره آماده هستید."
        )

        self.draw_board()


# اجرای برنامه
root = tk.Tk()
game = EightQueensGame(root)
root.mainloop()
