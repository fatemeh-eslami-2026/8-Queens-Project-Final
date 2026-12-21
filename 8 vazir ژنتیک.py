
import tkinter as tk
import random

# تنظیمات بازی
SIZE = 8
CELL = 64
BOARD_SIZE = SIZE * CELL
BG_COLOR = "#722F37"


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


# انتخاب والدین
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

    # شروع مجدد در صورت پیدا نکردن جواب
    for attempt in range(20):

        # ساخت جمعیت اولیه
        population = []

        for i in range(population_size):

            state = []

            for j in range(8):
                state.append(random.randint(0, 7))

            population.append(state)

        # پیدا کردن بهترین عضو جمعیت
        best_state = min(population, key=calculate_conflicts)
        best_score = calculate_conflicts(best_state)

        path = [best_state.copy()]

        # ساخت نسل های جدید
        for generation in range(1000):

            # پیدا کردن بهترین عضو نسل فعلی
            current_best = min(population, key=calculate_conflicts)
            current_score = calculate_conflicts(current_best)

            # ذخیره بهترین وضعیت
            if current_score < best_score:

                best_score = current_score
                best_state = current_best.copy()

                path.append(best_state.copy())

            # بررسی جواب
            if best_score == 0:
                return path

            # نگهداری بهترین عضو در نسل بعد
            new_population = [best_state.copy()]

            while len(new_population) < population_size:

                # انتخاب دو والد
                parent1 = select_parent(population)
                parent2 = select_parent(population)

                # ترکیب والدین
                point = random.randint(1, 7)

                child1 = parent1[:point] + parent2[point:]
                child2 = parent2[:point] + parent1[point:]

                # جهش در فرزندان
                for col in range(8):

                    if random.random() < mutation_rate:
                        child1[col] = random.randint(0, 7)

                    if random.random() < mutation_rate:
                        child2[col] = random.randint(0, 7)

                # اضافه کردن فرزندان به جمعیت
                new_population.append(child1)

                if len(new_population) < population_size:
                    new_population.append(child2)

            # جایگزینی نسل قدیم
            population = new_population

    return None


# کلاس اصلی بازی
class EightQueensGame:

    def __init__(self, root):

        self.root = root
        self.root.title("بازی هوشمند ۸ وزیر")
        self.root.geometry("760x800")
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
            fg="white"
        )
        title.pack(pady=(15, 5))

        # توضیحات الگوریتم
        subtitle = tk.Label(
            root,
            text="الگوریتم ژنتیک",
            font=("Tahoma", 13, "bold"),
            bg=BG_COLOR,
            fg="white"
        )
        subtitle.pack(pady=5)

        # صفحه شطرنج
        self.canvas = tk.Canvas(
            root,
            width=BOARD_SIZE,
            height=BOARD_SIZE,
            bg=BG_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(pady=15)

        # بخش دکمه ها
        buttons = tk.Frame(root, bg=BG_COLOR)
        buttons.pack(pady=12)

        # دکمه حل هوشمند
        self.solve_button = tk.Button(
            buttons,
            text="حل هوشمند",
            font=("Tahoma", 13, "bold"),
            bg="#16A34A",
            fg="white",
            width=15,
            height=2,
            relief="flat",
            command=self.solve
        )
        self.solve_button.pack(side="right", padx=12)

        # دکمه پاک کردن
        self.reset_button = tk.Button(
            buttons,
            text="پاک کردن",
            font=("Tahoma", 13, "bold"),
            bg="#2563EB",
            fg="white",
            width=15,
            height=2,
            relief="flat",
            command=self.reset
        )
        self.reset_button.pack(side="right", padx=12)

        self.draw_board()

    # رسم صفحه شطرنج
    def draw_board(self):

        self.canvas.delete("all")

        for row in range(8):
            for col in range(8):

                x1 = col * CELL
                y1 = row * CELL
                x2 = x1 + CELL
                y2 = y1 + CELL

                if (row + col) % 2 == 0:
                    color = "#F0D9B5"
                else:
                    color = "#B58863"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=color
                )

        # رسم وزیرها
        if self.state is not None:

            for col in range(8):

                row = self.state[col]

                x = col * CELL + CELL // 2
                y = row * CELL + CELL // 2

                self.canvas.create_text(
                    x, y,
                    text="♛",
                    font=("Segoe UI Symbol", 40),
                    fill="#202020"
                )

    # شروع حل مسئله
    def solve(self):

        if self.busy:
            return

        self.busy = True
        self.solve_button.config(state="disabled")

        self.path = genetic_algorithm()

        if self.path is None:
            self.finish()
            return

        self.animation_index = 0
        self.animate()

    # نمایش حرکت وزیرها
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

        self.draw_board()


# اجرای برنامه
root = tk.Tk()
game = EightQueensGame(root)
root.mainloop()
