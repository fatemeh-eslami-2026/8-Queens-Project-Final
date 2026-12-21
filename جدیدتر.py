import tkinter as tk
import random
from collections import Counter

#  تنظیمات 

SIZE = 8
CELL = 36
BOARD_SIZE = SIZE * CELL
PADDING = 20

BG_COLOR = "#4F7942"
PANEL_COLOR = "#F4EBD0"
LIGHT_COLOR = "#F4EBD0"
DARK_COLOR = "#A3B18A"
GREEN_COLOR = "#006400"
BUTTON_TEXT_COLOR = "#F0DECB"
TEXT_COLOR = "#000000"

POPULATION_SIZE = 100
MUTATION_RATE = 0.08
MAX_GENERATIONS = 1000
MAX_ATTEMPTS = 20


# - الگوریتم ژنتیک -

def calculate_conflicts(state):
    conflicts = 0

    for col1 in range(8):
        for col2 in range(col1 + 1, 8):
            row1 = state[col1]
            row2 = state[col2]

            if row1 == row2 or abs(row1 - row2) == abs(col1 - col2):
                conflicts += 1

    return conflicts


def select_parent(population, scores):
    candidates = random.sample(range(len(population)), 4)
    best_index = min(candidates, key=lambda i: scores[i])
    return population[best_index]


def calculate_diversity(population):
    unique_count = len({tuple(ind) for ind in population})
    return unique_count / len(population) * 100


def genetic_algorithm():

    best_state = None
    best_score = 100
    total_generation = 0

    for attempt in range(MAX_ATTEMPTS):

        population = [
            [random.randint(0, 7) for _ in range(8)]
            for _ in range(POPULATION_SIZE)
        ]

        for generation in range(MAX_GENERATIONS):

            total_generation += 1

            scores = [
                calculate_conflicts(ind)
                for ind in population
            ]

            best_index = scores.index(min(scores))
            current_best = population[best_index].copy()
            current_score = scores[best_index]

            average_score = sum(scores) / len(scores)
            distribution = Counter(scores)
            diversity = calculate_diversity(population)

            if current_score < best_score:
                best_score = current_score
                best_state = current_best.copy()

            if best_score == 0:
                yield (
                    total_generation, best_score,
                    average_score, best_state,
                    distribution, diversity, 0
                )
                return best_state

            new_population = []
            mutation_count = 0

            while len(new_population) < POPULATION_SIZE - 1:

                parent1 = select_parent(population, scores)
                parent2 = select_parent(population, scores)

                point = random.randint(1, 7)

                child1 = parent1[:point] + parent2[point:]
                child2 = parent2[:point] + parent1[point:]

                for col in range(8):
                    if random.random() < MUTATION_RATE:
                        child1[col] = random.randint(0, 7)
                        mutation_count += 1

                    if random.random() < MUTATION_RATE:
                        child2[col] = random.randint(0, 7)
                        mutation_count += 1

                new_population.append(child1)

                if len(new_population) < POPULATION_SIZE - 1:
                    new_population.append(child2)

            # نخبه‌گرایی
            new_population.append(current_best.copy())

            yield (
                total_generation, best_score,
                average_score, best_state,
                distribution, diversity, mutation_count
            )

            population = new_population

    return None


#  رابط گرافیکی 

class EightQueensGame:

    def __init__(self, root):

        self.root = root
        self.root.title("بازی هوشمند ۸ وزیر")
        self.root.geometry("850x780")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.state = None
        self.busy = False
        self.solved = False
        self.algorithm = None

        self.best_history = []
        self.average_history = []
        self.diversity_history = []
        self.mutation_history = []

        # عنوان
        tk.Label(
            root,
            text="بازی هوشمند ۸ وزیر",
            font=("Tahoma", 19, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(3, 0))

        tk.Label(
            root,
            text="GENETIC ALGORITHM  |  الگوریتم ژنتیک",
            font=("Tahoma", 8, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(0, 3))

        # بخش بالایی
        main = tk.Frame(root, bg=BG_COLOR)
        main.pack(pady=2)

        self.create_board(main)
        self.create_info_panel(main)

        # نمودار اصلی
        self.create_main_chart(root)

        # سه نمودار کوچک
        self.create_small_charts(root)

        # دکمه‌ها
        self.create_buttons(root)

        # پیام وضعیت
        self.status_label = tk.Label(
            root,
            text="برای شروع، روی دکمه حل هوشمند کلیک کنید.",
            font=("Tahoma", 8, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            pady=3
        )
        self.status_label.pack(fill="x", padx=15, pady=3)

        self.draw_board()
        self.draw_all_charts()

    # صفحه شطرنج 

    def create_board(self, parent):

        frame = tk.Frame(
            parent,
            bg=PANEL_COLOR,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )
        frame.pack(side="left", padx=4, pady=3)

        tk.Label(
            frame,
            text="صفحه شطرنج",
            font=("Tahoma", 10, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(4, 1))

        self.canvas = tk.Canvas(
            frame,
            width=BOARD_SIZE + 2 * PADDING,
            height=BOARD_SIZE + 2 * PADDING,
            bg=PANEL_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(padx=4, pady=4)

    #  پنل اطلاعات 

    def create_info_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=PANEL_COLOR,
            width=390,
            height=BOARD_SIZE + 2 * PADDING + 30,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )
        panel.pack(side="right", padx=4, pady=3)
        panel.pack_propagate(False)

        self.section(panel, "مشخصات الگوریتم")

        self.info(panel, "اندازه جمعیت: 100")
        self.info(panel, "نرخ جهش: 0.08")
        self.info(panel, "تعداد وزیرها: 8")
        self.info(panel, "روش انتخاب: تورنمنتی (Tournament)")

        self.section(panel, "آمار اجرای الگوریتم")

        self.generation_value = self.info(panel, "شماره نسل: 0")
        self.best_value = self.info(panel, "بهترین تعداد برخورد: --")
        self.average_value = self.info(panel, "میانگین برخوردها: --")
        self.queen_value = self.info(panel, "تعداد وزیرها: 0 از 8")
        self.diversity_value = self.info(panel, "تنوع جمعیت: --")
        self.mutation_value = self.info(panel, "تعداد جهش‌ها: --")

        self.section(panel, "مراحل الگوریتم ژنتیک")

        self.stage_value = self.info(panel, "وضعیت: آماده شروع")

        self.explanation = tk.Label(
            panel,
            text="الگوریتم در هر نسل افراد را ارزیابی می‌کند و با انتخاب، ترکیب و جهش، جمعیت جدید می‌سازد.",
            font=("Tahoma", 8),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            wraplength=350,
            justify="right"
        )
        self.explanation.pack(fill="x", padx=12, pady=5)

    def section(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=("Tahoma", 9, "bold"),
            bg=DARK_COLOR,
            fg=TEXT_COLOR,
            pady=3
        ).pack(fill="x", padx=8, pady=(5, 2))

    def info(self, parent, text):

        label = tk.Label(
            parent,
            text=text,
            font=("Tahoma", 8, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            anchor="w"
        )
        label.pack(fill="x", padx=13, pady=2)
        return label

    # نمودار همگرایی 

    def create_main_chart(self, parent):

        frame = tk.Frame(
            parent,
            bg=PANEL_COLOR,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )
        frame.pack(fill="x", padx=12, pady=3)

        tk.Label(
            frame,
            text="نمودار همگرایی الگوریتم ژنتیک",
            font=("Tahoma", 9, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(2, 0))

        tk.Label(
            frame,
            text="آبی: بهترین برخورد  |  قرمز: میانگین برخوردها",
            font=("Tahoma", 7),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack()

        self.chart_canvas = tk.Canvas(
            frame,
            width=810,
            height=85,
            bg="#FFFDF5",
            highlightthickness=1,
            highlightbackground=TEXT_COLOR
        )
        self.chart_canvas.pack(padx=4, pady=3)

    #  سه نمودار کوچک 

    def create_small_charts(self, parent):

        frame = tk.Frame(
            parent,
            bg=PANEL_COLOR,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )
        frame.pack(fill="x", padx=12, pady=2)

        tk.Label(
            frame,
            text="نمودارهای آماری الگوریتم",
            font=("Tahoma", 9, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(2, 0))

        row = tk.Frame(frame, bg=PANEL_COLOR)
        row.pack(pady=3)

        self.distribution_canvas = self.small_chart(
            row, "توزیع برخوردها"
        )

        self.diversity_canvas = self.small_chart(
            row, "تنوع جمعیت"
        )

        self.mutation_canvas = self.small_chart(
            row, "تعداد جهش‌ها"
        )

    def small_chart(self, parent, title):

        frame = tk.Frame(parent, bg=PANEL_COLOR)
        frame.pack(side="left", padx=3)

        tk.Label(
            frame,
            text=title,
            font=("Tahoma", 7, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack()

        canvas = tk.Canvas(
            frame,
            width=260,
            height=65,
            bg="#FFFDF5",
            highlightthickness=1,
            highlightbackground="#777777"
        )
        canvas.pack()

        return canvas

    #  رسم نمودارها 

    def draw_all_charts(self):
        self.draw_main_chart()
        self.draw_distribution_chart({})
        self.draw_diversity_chart()
        self.draw_mutation_chart()

    def draw_main_chart(self):

        c = self.chart_canvas
        c.delete("all")

        width, height = 810, 85
        left, right, top, bottom = 35, 8, 5, 15

        graph_width = width - left - right
        graph_height = height - top - bottom

        for value in (0, 7, 14, 21, 28):

            y = top + graph_height - value / 28 * graph_height

            c.create_line(left, y, width - right, y, fill="#D8D8D8")
            c.create_text(left - 13, y, text=str(value),
                          font=("Tahoma", 6), fill="black")

        c.create_line(left, top, left, height - bottom, fill="black")
        c.create_line(left, height - bottom, width - right,
                      height - bottom, fill="black")

        if not self.best_history:
            c.create_text(
                width // 2, height // 2,
                text="پس از شروع الگوریتم، روند برخوردها نمایش داده می‌شود.",
                font=("Tahoma", 7), fill="black"
            )
            return

        total = len(self.best_history)
        step = max(1, total // 150)
        indices = list(range(0, total, step))

        if indices[-1] != total - 1:
            indices.append(total - 1)

        best_points = []
        average_points = []

        for i in indices:

            x = left + i / max(total - 1, 1) * graph_width

            y1 = top + graph_height - self.best_history[i] / 28 * graph_height
            y2 = top + graph_height - self.average_history[i] / 28 * graph_height

            best_points.extend([x, y1])
            average_points.extend([x, y2])

        if len(best_points) >= 4:
            c.create_line(*best_points, fill="#1769AA", width=2)

        if len(average_points) >= 4:
            c.create_line(*average_points, fill="#C0392B", width=2)

    # نمودار توزیع برخوردها 

    def draw_distribution_chart(self, distribution):

        c = self.distribution_canvas
        c.delete("all")

        if not distribution:
            c.create_text(130, 32, text="پس از شروع",
                          font=("Tahoma", 7), fill="black")
            return

        maximum = max(distribution.values(), default=1)

        bar_width = 6
        gap = 2
        base_y = 50

        for score in range(29):

            count = distribution.get(score, 0)
            bar_height = count / maximum * 32

            x1 = 5 + score * (bar_width + gap)

            c.create_rectangle(
                x1, base_y - bar_height,
                x1 + bar_width, base_y,
                fill="#638B76", outline=""
            )

        c.create_line(5, base_y, 255, base_y, fill="black")

        c.create_text(5, 59, text="0", font=("Tahoma", 6),
                      anchor="w", fill="black")
        c.create_text(255, 59, text="28", font=("Tahoma", 6),
                      anchor="e", fill="black")

    #  نمودار تنوع جمعیت 

    def draw_diversity_chart(self):

        c = self.diversity_canvas
        c.delete("all")

        if not self.diversity_history:
            c.create_text(130, 32, text="پس از شروع",
                          font=("Tahoma", 7), fill="black")
            return

        total = len(self.diversity_history)
        points = []

        for i, value in enumerate(self.diversity_history):

            x = 5 + i / max(total - 1, 1) * 250
            y = 52 - value / 100 * 42

            points.extend([x, y])

        c.create_line(5, 52, 255, 52, fill="black")

        if len(points) >= 4:
            c.create_line(*points, fill="#8E44AD", width=2)
        else:
            c.create_oval(
                points[0] - 2, points[1] - 2,
                points[0] + 2, points[1] + 2,
                fill="#8E44AD"
            )

        c.create_text(5, 59, text="0%",
                      font=("Tahoma", 6), anchor="w", fill="black")
        c.create_text(5, 5, text="100%",
                      font=("Tahoma", 6), anchor="w", fill="black")

    # نمودار جهش‌ها 

    def draw_mutation_chart(self):

        c = self.mutation_canvas
        c.delete("all")

        if not self.mutation_history:
            c.create_text(130, 32, text="پس از شروع",
                          font=("Tahoma", 7), fill="black")
            return

        total = len(self.mutation_history)
        maximum = max(max(self.mutation_history), 1)

        points = []

        for i, value in enumerate(self.mutation_history):

            x = 5 + i / max(total - 1, 1) * 250
            y = 52 - value / maximum * 42

            points.extend([x, y])

        c.create_line(5, 52, 255, 52, fill="black")

        if len(points) >= 4:
            c.create_line(*points, fill="#E67E22", width=2)
        else:
            c.create_oval(
                points[0] - 2, points[1] - 2,
                points[0] + 2, points[1] + 2,
                fill="#E67E22"
            )

        c.create_text(5, 59, text="0",
                      font=("Tahoma", 6), anchor="w", fill="black")
        c.create_text(5, 5, text=str(maximum),
                      font=("Tahoma", 6), anchor="w", fill="black")

    #  دکمه‌ها

    def create_buttons(self, parent):

        frame = tk.Frame(parent, bg=BG_COLOR)
        frame.pack(pady=3)

        self.solve_button = tk.Button(
            frame,
            text="حل هوشمند",
            font=("Tahoma", 9, "bold"),
            bg=GREEN_COLOR,
            fg=BUTTON_TEXT_COLOR,
            activebackground="#004B00",
            activeforeground=BUTTON_TEXT_COLOR,
            width=13,
            relief="flat",
            command=self.solve
        )
        self.solve_button.pack(side="right", padx=7)

        self.reset_button = tk.Button(
            frame,
            text="پاک کردن",
            font=("Tahoma", 9, "bold"),
            bg="#E9C46A",
            fg=TEXT_COLOR,
            width=13,
            relief="flat",
            command=self.reset
        )
        self.reset_button.pack(side="right", padx=7)

    #  رسم صفحه شطرنج 

    def draw_board(self):

        c = self.canvas
        c.delete("all")

        for row in range(8):

            for col in range(8):

                x1 = PADDING + col * CELL
                y1 = PADDING + row * CELL
                x2 = x1 + CELL
                y2 = y1 + CELL

                color = LIGHT_COLOR if (row + col) % 2 == 0 else DARK_COLOR

                c.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline=color
                )

            c.create_text(
                PADDING - 11,
                PADDING + row * CELL + CELL // 2,
                text=str(8 - row),
                font=("Tahoma", 8, "bold"),
                fill=TEXT_COLOR
            )

        for col in range(8):

            c.create_text(
                PADDING + col * CELL + CELL // 2,
                PADDING + BOARD_SIZE + 11,
                text=chr(65 + col),
                font=("Tahoma", 8, "bold"),
                fill=TEXT_COLOR
            )

        c.create_rectangle(
            PADDING, PADDING,
            PADDING + BOARD_SIZE,
            PADDING + BOARD_SIZE,
            outline=TEXT_COLOR, width=2
        )

        if self.state is not None:

            for col, row in enumerate(self.state):

                x = PADDING + col * CELL + CELL // 2
                y = PADDING + row * CELL + CELL // 2

                c.create_text(
                    x, y,
                    text="♛",
                    font=("Segoe UI Symbol", 27),
                    fill=TEXT_COLOR
                )

        count = 0 if self.state is None else len(self.state)

        self.queen_value.config(
            text=f"تعداد وزیرها: {count} از 8"
        )

    #  شروع حل 

    def solve(self):

        if self.busy or self.solved:
            return

        self.busy = True
        self.solve_button.config(state="disabled")
        self.reset_button.config(state="disabled")

        self.state = None

        self.best_history = []
        self.average_history = []
        self.diversity_history = []
        self.mutation_history = []

        self.generation_value.config(text="شماره نسل: 0")
        self.best_value.config(text="بهترین تعداد برخورد: --")
        self.average_value.config(text="میانگین برخوردها: --")
        self.diversity_value.config(text="تنوع جمعیت: --")
        self.mutation_value.config(text="تعداد جهش‌ها: --")
        self.stage_value.config(text="وضعیت: شروع الگوریتم")

        self.explanation.config(
            text="جمعیت اولیه ساخته می‌شود و جستجو برای یافتن آرایش بدون برخورد آغاز می‌شود."
        )

        self.status_label.config(text="الگوریتم ژنتیک در حال اجرا است...")

        self.draw_board()
        self.draw_all_charts()

        self.algorithm = genetic_algorithm()
        self.root.after(1, self.run_next_generation)

    #  اجرای نسل بعدی 

    def run_next_generation(self):

        if not self.busy or self.algorithm is None:
            return

        try:

            (
                generation,
                best_score,
                average_score,
                best_state,
                distribution,
                diversity,
                mutation_count
            ) = next(self.algorithm)

            self.generation_value.config(
                text=f"شماره نسل: {generation}"
            )

            self.best_value.config(
                text=f"بهترین تعداد برخورد: {best_score}"
            )

            self.average_value.config(
                text=f"میانگین برخوردها: {average_score:.2f}"
            )

            self.diversity_value.config(
                text=f"تنوع جمعیت: {diversity:.1f}%"
            )

            self.mutation_value.config(
                text=f"تعداد جهش‌ها: {mutation_count}"
            )

            self.stage_value.config(
                text="وضعیت: ارزیابی و تولید نسل"
            )

            self.state = best_state.copy()
            self.draw_board()

            # ثبت داده‌ها در هر نسل
            self.best_history.append(best_score)
            self.average_history.append(average_score)
            self.diversity_history.append(diversity)
            self.mutation_history.append(mutation_count)

            # رسم نمودارها هر 5 نسل
            if generation == 1 or generation % 5 == 0 or best_score == 0:

                self.draw_main_chart()
                self.draw_distribution_chart(distribution)
                self.draw_diversity_chart()
                self.draw_mutation_chart()

            self.status_label.config(
                text=f"در حال اجرا | نسل {generation} | بهترین برخورد: {best_score}"
            )

            if best_score == 0:
                self.finish(True)
                return

            self.root.after(1, self.run_next_generation)

        except StopIteration as result:

            self.finish(result.value is not None)

    # پایان 

    def finish(self, success):

        self.busy = False
        self.algorithm = None

        self.reset_button.config(state="normal")

        if success:

            self.solved = True
            self.best_value.config(text="بهترین تعداد برخورد: 0")
            self.stage_value.config(text="وضعیت: پاسخ پیدا شد")

            self.explanation.config(
                text="آرایش بدون برخورد پیدا شد؛ هیچ‌کدام از وزیرها یکدیگر را تهدید نمی‌کنند."
            )

            self.status_label.config(
                text="پاسخ با موفقیت پیدا شد!"
            )

            self.solve_button.config(state="disabled")

        else:

            self.solved = False
            self.stage_value.config(text="وضعیت: پایان جستجو")

            self.status_label.config(
                text="در تعداد تلاش‌های تعیین‌شده پاسخی پیدا نشد. برای تلاش دوباره پاک کردن را بزنید."
            )

            self.solve_button.config(state="normal")

    #  پاک کردن 

    def reset(self):

        self.busy = False
        self.algorithm = None
        self.solved = False
        self.state = None

        self.best_history = []
        self.average_history = []
        self.diversity_history = []
        self.mutation_history = []

        self.generation_value.config(text="شماره نسل: 0")
        self.best_value.config(text="بهترین تعداد برخورد: --")
        self.average_value.config(text="میانگین برخوردها: --")
        self.diversity_value.config(text="تنوع جمعیت: --")
        self.mutation_value.config(text="تعداد جهش‌ها: --")
        self.queen_value.config(text="تعداد وزیرها: 0 از 8")
        self.stage_value.config(text="وضعیت: آماده شروع")

        self.explanation.config(
            text="الگوریتم در هر نسل افراد را ارزیابی می‌کند و با انتخاب، ترکیب و جهش، جمعیت جدید می‌سازد."
        )

        self.solve_button.config(state="normal")
        self.reset_button.config(state="normal")

        self.status_label.config(
            text="صفحه پاک شد. برای شروع دوباره آماده هستید."
        )

        self.draw_board()
        self.draw_all_charts()


#اجرای برنامه 

root = tk.Tk()
game = EightQueensGame(root)
root.mainloop()
