
import tkinter as tk
import random

# ---------------- تنظیمات اصلی ----------------

SIZE = 8
CELL = 52
BOARD_SIZE = SIZE * CELL
PADDING = 22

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

POPULATION_SIZE = 100
MUTATION_RATE = 0.08
MAX_GENERATIONS = 1000
MAX_ATTEMPTS = 20


# ---------------- الگوریتم ژنتیک ----------------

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


# انتخاب والدین با روش تورنمنتی
def select_parent(population, scores):

    candidates = random.sample(range(len(population)), 4)

    best_index = candidates[0]

    for index in candidates:

        if scores[index] < scores[best_index]:
            best_index = index

    return population[best_index]


# الگوریتم ژنتیک
def genetic_algorithm(update_callback):

    best_state = None
    best_score = 100

    path = []

    for attempt in range(MAX_ATTEMPTS):

        # تولید جمعیت اولیه
        population = []

        for i in range(POPULATION_SIZE):

            state = []

            for j in range(8):
                state.append(random.randint(0, 7))

            population.append(state)

        # اجرای نسل ها
        for generation in range(MAX_GENERATIONS):

            # محاسبه برخورد هر عضو فقط یک بار
            scores = []

            for individual in population:
                scores.append(calculate_conflicts(individual))

            # پیدا کردن بهترین عضو جمعیت
            best_index = scores.index(min(scores))

            current_best = population[best_index]
            current_score = scores[best_index]

            # ذخیره بهترین پاسخ کلی
            if current_score < best_score:

                best_score = current_score
                best_state = current_best.copy()

                path.append(best_state.copy())

            # محاسبه میانگین برخوردها
            average_score = sum(scores) / POPULATION_SIZE

            generation_number = attempt * MAX_GENERATIONS + generation + 1

            # بررسی پیدا شدن پاسخ
            if best_score == 0:

                update_callback(
                    generation_number,
                    best_score,
                    average_score,
                    "پاسخ پیدا شد",
                    best_state
                )

                return path

            # مرحله اول: انتخاب والدین
            update_callback(
                generation_number,
                best_score,
                average_score,
                "انتخاب والدین",
                best_state
            )

            # حفظ بهترین عضو
            new_population = [best_state.copy()]

            # تولید فرزندان
            while len(new_population) < POPULATION_SIZE:

                parent1 = select_parent(population, scores)
                parent2 = select_parent(population, scores)

                # مرحله دوم: ترکیب والدین
                point = random.randint(1, 7)

                child1 = parent1[:point] + parent2[point:]
                child2 = parent2[:point] + parent1[point:]

                # مرحله سوم: جهش
                update_callback(
                    generation_number,
                    best_score,
                    average_score,
                    "ترکیب والدین (Crossover)",
                    best_state
                )

                for col in range(8):

                    if random.random() < MUTATION_RATE:
                        child1[col] = random.randint(0, 7)

                    if random.random() < MUTATION_RATE:
                        child2[col] = random.randint(0, 7)

                new_population.append(child1)

                if len(new_population) < POPULATION_SIZE:
                    new_population.append(child2)

            update_callback(
                generation_number,
                best_score,
                average_score,
                "جهش (Mutation)",
                best_state
            )

            # تولید نسل جدید
            population = new_population

            update_callback(
                generation_number,
                best_score,
                average_score,
                "تولید نسل جدید",
                best_state
            )

    return None


# ---------------- رابط گرافیکی ----------------

class EightQueensGame:

    def __init__(self, root):

        self.root = root

        self.root.title("بازی هوشمند ۸ وزیر")
        self.root.geometry("1050x790")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.state = None
        self.path = []

        self.animation_index = 0
        self.animation_id = None

        self.busy = False
        self.solved = False

        # عنوان برنامه
        title = tk.Label(
            root,
            text="بازی هوشمند ۸ وزیر",
            font=("Tahoma", 23, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        title.pack(pady=(12, 2))

        subtitle = tk.Label(
            root,
            text="GENETIC ALGORITHM  |  الگوریتم ژنتیک",
            font=("Tahoma", 11, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        subtitle.pack(pady=(0, 12))

        # بخش اصلی
        main_frame = tk.Frame(root, bg=BG_COLOR)
        main_frame.pack(padx=20, pady=5)

        # صفحه شطرنج
        board_frame = tk.Frame(
            main_frame,
            bg=PANEL_COLOR,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )
        board_frame.pack(side="left", padx=10, pady=5)

        board_title = tk.Label(
            board_frame,
            text="صفحه شطرنج",
            font=("Tahoma", 13, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        )
        board_title.pack(pady=(10, 2))

        self.canvas = tk.Canvas(
            board_frame,
            width=BOARD_SIZE + 2 * PADDING,
            height=BOARD_SIZE + 2 * PADDING,
            bg=PANEL_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(padx=8, pady=8)

        # پنل علمی
        self.create_scientific_panel(main_frame)

        # دکمه ها
        buttons = tk.Frame(root, bg=BG_COLOR)
        buttons.pack(pady=12)

        self.solve_button = tk.Button(
            buttons,
            text="حل هوشمند",
            font=("Tahoma", 12, "bold"),
            bg=GREEN_COLOR,
            fg=BUTTON_TEXT_COLOR,
            activebackground=GREEN_HOVER,
            activeforeground=BUTTON_TEXT_COLOR,
            width=16,
            height=2,
            relief="flat",
            cursor="hand2",
            command=self.solve
        )
        self.solve_button.pack(side="right", padx=12)

        self.reset_button = tk.Button(
            buttons,
            text="پاک کردن",
            font=("Tahoma", 12, "bold"),
            bg=RESET_COLOR,
            fg=TEXT_COLOR,
            activebackground=RESET_HOVER,
            activeforeground=TEXT_COLOR,
            width=16,
            height=2,
            relief="flat",
            cursor="hand2",
            command=self.reset
        )
        self.reset_button.pack(side="right", padx=12)

        self.add_hover(
            self.solve_button,
            GREEN_COLOR,
            GREEN_HOVER
        )

        self.add_hover(
            self.reset_button,
            RESET_COLOR,
            RESET_HOVER
        )

        # نوار وضعیت
        self.status_label = tk.Label(
            root,
            text="برای شروع، روی دکمه حل هوشمند کلیک کنید.",
            font=("Tahoma", 10, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            pady=12
        )
        self.status_label.pack(
            fill="x",
            padx=35,
            pady=(5, 12)
        )

        self.draw_board()

    # ---------------- پنل علمی ----------------

    def create_scientific_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=PANEL_COLOR,
            width=440,
            height=490,
            highlightthickness=2,
            highlightbackground=TEXT_COLOR
        )

        panel.pack(side="right", padx=10, pady=5)
        panel.pack_propagate(False)

        # مشخصات الگوریتم
        self.create_section_title(panel, "مشخصات الگوریتم")

        self.create_info_label(panel, "اندازه جمعیت: 100")
        self.create_info_label(panel, "نرخ جهش: 0.08")
        self.create_info_label(panel, "تعداد وزیرها: 8")

        # آمار اجرا
        self.create_section_title(panel, "آمار اجرای الگوریتم")

        self.generation_value = self.create_info_label(
            panel,
            "شماره نسل: 0"
        )

        self.best_value = self.create_info_label(
            panel,
            "بهترین تعداد برخورد: --"
        )

        self.average_value = self.create_info_label(
            panel,
            "میانگین برخوردها: --"
        )

        self.queen_value = self.create_info_label(
            panel,
            "تعداد وزیرهای قرارگرفته: 0 از 8"
        )

        # مراحل ژنتیک
        self.create_section_title(panel, "مراحل الگوریتم ژنتیک")

        self.selection_label = self.create_stage_label(
            panel,
            "1. انتخاب والدین (Selection)"
        )

        self.crossover_label = self.create_stage_label(
            panel,
            "2. ترکیب والدین (Crossover)"
        )

        self.mutation_label = self.create_stage_label(
            panel,
            "3. جهش (Mutation)"
        )

        self.new_generation_label = self.create_stage_label(
            panel,
            "4. تولید نسل جدید"
        )

        self.stage_description = tk.Label(
            panel,
            text="الگوریتم هنوز شروع نشده است.",
            font=("Tahoma", 9),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            wraplength=390,
            justify="center"
        )
        self.stage_description.pack(pady=12)

    # عنوان بخش ها
    def create_section_title(self, parent, text):

        label = tk.Label(
            parent,
            text=text,
            font=("Tahoma", 11, "bold"),
            bg=DARK_COLOR,
            fg=TEXT_COLOR,
            anchor="center",
            pady=5
        )

        label.pack(fill="x", padx=12, pady=(7, 4))

    # برچسب اطلاعات
    def create_info_label(self, parent, text):

        label = tk.Label(
            parent,
            text=text,
            font=("Tahoma", 10, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            anchor="w"
        )

        label.pack(fill="x", padx=22, pady=3)

        return label

    # برچسب مراحل
    def create_stage_label(self, parent, text):

        label = tk.Label(
            parent,
            text="○  " + text,
            font=("Tahoma", 9, "bold"),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            anchor="w"
        )

        label.pack(fill="x", padx=22, pady=3)

        return label

    # ---------------- نمایش مراحل ژنتیک ----------------

    def update_stage(self, stage):

        self.selection_label.config(
            text="○  1. انتخاب والدین (Selection)"
        )

        self.crossover_label.config(
            text="○  2. ترکیب والدین (Crossover)"
        )

        self.mutation_label.config(
            text="○  3. جهش (Mutation)"
        )

        self.new_generation_label.config(
            text="○  4. تولید نسل جدید"
        )

        if stage == "انتخاب والدین":

            self.selection_label.config(
                text="●  1. انتخاب والدین (Selection)"
            )

            self.stage_description.config(
                text="انتخاب چند عضو از جمعیت و انتخاب بهترین آن ها به عنوان والد."
            )

        elif stage == "ترکیب والدین (Crossover)":

            self.selection_label.config(
                text="✓  1. انتخاب والدین (Selection)"
            )

            self.crossover_label.config(
                text="●  2. ترکیب والدین (Crossover)"
            )

            self.stage_description.config(
                text="ترکیب اطلاعات دو والد برای ساخت فرزندان جدید."
            )

        elif stage == "جهش (Mutation)":

            self.selection_label.config(
                text="✓  1. انتخاب والدین (Selection)"
            )

            self.crossover_label.config(
                text="✓  2. ترکیب والدین (Crossover)"
            )

            self.mutation_label.config(
                text="●  3. جهش (Mutation)"
            )

            self.stage_description.config(
                text="تغییر تصادفی بعضی ژن ها برای ایجاد تنوع در جمعیت."
            )

        elif stage == "تولید نسل جدید":

            self.selection_label.config(
                text="✓  1. انتخاب والدین (Selection)"
            )

            self.crossover_label.config(
                text="✓  2. ترکیب والدین (Crossover)"
            )

            self.mutation_label.config(
                text="✓  3. جهش (Mutation)"
            )

            self.new_generation_label.config(
                text="●  4. تولید نسل جدید"
            )

            self.stage_description.config(
                text="فرزندان جدید تشکیل شده اند و نسل بعدی آماده اجرا است."
            )

        elif stage == "پاسخ پیدا شد":

            self.selection_label.config(
                text="✓  1. انتخاب والدین (Selection)"
            )

            self.crossover_label.config(
                text="✓  2. ترکیب والدین (Crossover)"
            )

            self.mutation_label.config(
                text="✓  3. جهش (Mutation)"
            )

            self.new_generation_label.config(
                text="✓  4. تولید نسل جدید"
            )

            self.stage_description.config(
                text="پاسخ معتبر پیدا شد. تعداد برخورد وزیرها صفر است."
            )

    # ---------------- به روزرسانی آمار ----------------

    def update_scientific_stats(
        self,
        generation,
        best_score,
        average_score,
        stage,
        best_state
    ):

        self.generation_value.config(
            text=f"شماره نسل: {generation}"
        )

        self.best_value.config(
            text=f"بهترین تعداد برخورد: {best_score}"
        )

        self.average_value.config(
            text=f"میانگین برخوردها: {average_score:.2f}"
        )

        self.update_stage(stage)

        # نمایش بهترین چیدمان فعلی
        self.state = best_state.copy()

        # فقط هنگام تشکیل نسل جدید صفحه را دوباره رسم می کنیم
        if stage == "تولید نسل جدید" or stage == "پاسخ پیدا شد":
            self.draw_board()

        self.status_label.config(
            text=f"الگوریتم در حال اجرا است | نسل {generation}"
        )

        # به روزرسانی ظاهر بدون اجرای دوباره رویدادها
        self.root.update_idletasks()

    # ---------------- رنگ دکمه ها ----------------

    def add_hover(self, button, normal_color, hover_color):

        button.bind(
            "<Enter>",
            lambda event: button.config(bg=hover_color)
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(bg=normal_color)
        )

    # ---------------- رسم صفحه شطرنج ----------------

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

            # شماره ردیف ها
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

        # کادر صفحه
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

        # تعداد وزیرها
        if self.state is None:
            queens = 0
        else:
            queens = len(self.state)

        self.queen_value.config(
            text=f"تعداد وزیرهای قرارگرفته: {queens} از 8"
        )

    # ---------------- شروع حل مسئله ----------------

    def solve(self):

        if self.busy:
            return

        # جلوگیری از اجرای دوباره بعد از پیدا شدن جواب
        if self.solved:

            self.status_label.config(
                text="پاسخ قبلاً پیدا شده است. برای اجرای دوباره، ابتدا پاک کردن را بزنید."
            )

            return

        self.busy = True

        self.solve_button.config(state="disabled")
        self.reset_button.config(state="disabled")

        self.state = None
        self.path = []

        self.generation_value.config(
            text="شماره نسل: 0"
        )

        self.best_value.config(
            text="بهترین تعداد برخورد: --"
        )

        self.average_value.config(
            text="میانگین برخوردها: --"
        )

        self.queen_value.config(
            text="تعداد وزیرهای قرارگرفته: 0 از 8"
        )

        self.reset_stages()

        self.status_label.config(
            text="الگوریتم ژنتیک در حال جستجوی پاسخ است..."
        )

        self.draw_board()
        self.root.update_idletasks()

        # اجرای الگوریتم
        self.path = genetic_algorithm(
            self.update_scientific_stats
        )

        if self.path is None:

            self.status_label.config(
                text="پاسخی پیدا نشد. برای تلاش دوباره پاک کردن را بزنید."
            )

            self.finish()
            return

        self.animation_index = 0

        self.status_label.config(
            text="در حال نمایش"
        )

        self.animate()

    # ---------------- نمایش مراحل حل ----------------

    def animate(self):

        if self.animation_index < len(self.path):

            self.state = self.path[self.animation_index]

            self.draw_board()

            self.animation_index += 1

            self.status_label.config(
                text="در حال نمایش"
            )

            self.animation_id = self.root.after(
                350,
                self.animate
            )

        else:
            self.finish()

    # ---------------- بازنشانی مراحل ----------------

    def reset_stages(self):

        self.selection_label.config(
            text="○  1. انتخاب والدین (Selection)"
        )

        self.crossover_label.config(
            text="○  2. ترکیب والدین (Crossover)"
        )

        self.mutation_label.config(
            text="○  3. جهش (Mutation)"
        )

        self.new_generation_label.config(
            text="○  4. تولید نسل جدید"
        )

        self.stage_description.config(
            text="الگوریتم هنوز شروع نشده است."
        )

    # ---------------- پایان عملیات ----------------

    def finish(self):

        self.busy = False
        self.animation_id = None

        self.reset_button.config(state="normal")

        if self.state is not None and calculate_conflicts(self.state) == 0:

            self.solved = True

            self.best_value.config(
                text="بهترین تعداد برخورد: 0"
            )

            self.status_label.config(
                text="پاسخ با موفقیت پیدا شد! هر ۸ وزیر بدون برخورد قرار گرفتند."
            )

            self.stage_description.config(
                text="الگوریتم با موفقیت به پاسخ معتبر رسیده است."
            )

            # پس از موفقیت، دکمه حل غیرفعال می شود
            self.solve_button.config(state="disabled")

        else:

            self.solved = False

            self.solve_button.config(state="normal")

            self.status_label.config(
                text="عملیات پایان یافت؛ پاسخی پیدا نشد. برای تلاش مجدد پاک کردن را بزنید."
            )

    # ---------------- پاک کردن صفحه ----------------

    def reset(self):

        if self.animation_id is not None:

            self.root.after_cancel(self.animation_id)
            self.animation_id = None

        self.busy = False
        self.solved = False

        self.state = None
        self.path = []

        self.animation_index = 0

        self.solve_button.config(state="normal")
        self.reset_button.config(state="normal")

        self.generation_value.config(
            text="شماره نسل: 0"
        )

        self.best_value.config(
            text="بهترین تعداد برخورد: --"
        )

        self.average_value.config(
            text="میانگین برخوردها: --"
        )

        self.queen_value.config(
            text="تعداد وزیرهای قرارگرفته: 0 از 8"
        )

        self.reset_stages()

        self.status_label.config(
            text="صفحه پاک شد. برای شروع دوباره آماده هستید."
        )

        self.draw_board()


# ---------------- اجرای برنامه ----------------

root = tk.Tk()

game = EightQueensGame(root)

root.mainloop()
