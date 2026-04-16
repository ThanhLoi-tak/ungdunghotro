import customtkinter as ctk
from tkinter import messagebox
import mysql.connector
import json
import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ====================== CẤU HÌNH GIAO DIỆN ======================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# ====================== KẾT NỐI DATABASE ======================
def get_foods_from_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="13032006",
            database="diabetes_diet"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT name, calories, protein, fat, carbs FROM foods")
        data = cursor.fetchall()
        conn.close()
        return data
    except Exception as e:
        messagebox.showerror("Lỗi Database", str(e))
        return []

foods_data = get_foods_from_db()

# ====================== APP CHÍNH ======================
class CalorieCounterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Calorie Counter – Dark Neon Edition")
        self.geometry("1000x640")
        self.resizable(False, False)

        # Dữ liệu
        self.user_data = {}
        self.food_selection = {"Sáng": [], "Trưa": [], "Tối": []}
        self.meal_history = {}

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=180)
        self.sidebar.pack(side="left", fill="y")

        ctk.CTkLabel(self.sidebar, text="CALORIE",
                     font=("Arial", 18, "bold")).pack(pady=(20, 10))

        self.tabs = ["Hồ sơ", "🍽️ Thực đơn", "Sức khỏe", "Chatbot", "📅 Lịch sử"]
        for t in self.tabs:
            ctk.CTkButton(self.sidebar, text=t, fg_color="#00BFA6",
                          hover_color="#008C7A", command=lambda tab=t: self.show_tab(tab)).pack(pady=8, fill="x", padx=15)

        # Khung nội dung
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.active_tab = None
        self.show_tab("Hồ sơ")

    # ====================== TAB SWITCH ======================
    def show_tab(self, tab_name):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        if tab_name == "Hồ sơ":
            self.build_profile_tab()
        elif tab_name == "🍽️ Thực đơn":
            self.build_menu_tab()
        elif tab_name == "Sức khỏe":
            self.build_health_tab()
        elif tab_name == "Chatbot":
            self.build_chat_tab()
        elif tab_name == "📅 Lịch sử":
            self.build_history_tab()

    # ====================== TAB HỒ SƠ ======================
    def build_profile_tab(self):
        frame = self.main_frame
        ctk.CTkLabel(frame, text="🧍 Thông tin người dùng", font=("Arial", 22, "bold")).pack(pady=15)

        inputs = ctk.CTkFrame(frame)
        inputs.pack(pady=10)

        self.name_entry = ctk.CTkEntry(inputs, placeholder_text="Họ tên", width=200)
        self.age_entry = ctk.CTkEntry(inputs, placeholder_text="Tuổi", width=100)
        self.gender_menu = ctk.CTkOptionMenu(inputs, values=["Nam", "Nữ"])
        self.height_entry = ctk.CTkEntry(inputs, placeholder_text="Chiều cao (cm)", width=150)
        self.weight_entry = ctk.CTkEntry(inputs, placeholder_text="Cân nặng (kg)", width=150)
        self.activity_menu = ctk.CTkOptionMenu(inputs, values=[
            "1. Rất ít vận động", 
            "2. Vận động nhẹ", 
            "3. Vừa phải", 
            "4. Vận động nhiều", 
            "5. Rất nhiều vận động"
        ])
        self.goal_menu = ctk.CTkOptionMenu(inputs, values=["Giảm cân", "Giữ cân", "Tăng cân"])

        for w in [self.name_entry, self.age_entry, self.gender_menu, self.height_entry, self.weight_entry,
                  self.activity_menu, self.goal_menu]:
            w.pack(pady=5)

        ctk.CTkButton(frame, text="💾 Lưu hồ sơ", fg_color="#00BFA6", command=self.save_user_profile).pack(pady=10)
        self.profile_label = ctk.CTkLabel(frame, text="", font=("Arial", 15))
        self.profile_label.pack(pady=5)

    def save_user_profile(self):
        try:
            name = self.name_entry.get()
            age = int(self.age_entry.get())
            gender = self.gender_menu.get()
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
            activity_level = self.activity_menu.get()
            goal = self.goal_menu.get()

            # BMI
            bmi = round(weight / ((height / 100) ** 2), 2)

            # BMR (Harris-Benedict)
            if gender == "Nam":
                bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
            else:
                bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)

            # Hệ số hoạt động
            act_dict = {
                "1. Rất ít vận động": 1.2,
                "2. Vận động nhẹ": 1.375,
                "3. Vừa phải": 1.55,
                "4. Vận động nhiều": 1.725,
                "5. Rất nhiều vận động": 1.9
            }
            tdee = bmr * act_dict.get(activity_level, 1.2)

            # Điều chỉnh theo mục tiêu
            if goal == "Giảm cân":
                tdee *= 0.8
            elif goal == "Tăng cân":
                tdee *= 1.2

            self.user_data = {
                "name": name,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight,
                "activity_level": activity_level,
                "goal": goal,
                "bmi": bmi,
                "tdee": round(tdee)
            }

            with open("user_data.json", "w", encoding="utf-8") as f:
                json.dump(self.user_data, f, indent=4, ensure_ascii=False)

            self.profile_label.configure(
                text=f"✅ Lưu thành công cho {name}\nBMI: {bmi} | Calo khuyến nghị: {round(tdee)} kcal/ngày")

        except Exception as e:
            messagebox.showerror("Lỗi nhập liệu", str(e))

    # ====================== TAB THỰC ĐƠN ======================
    def build_menu_tab(self):
        frame = self.main_frame
        ctk.CTkLabel(frame, text="🍽️ Thực đơn hằng ngày", font=("Arial", 22, "bold")).pack(pady=10)

        # Thanh chọn bữa
        top_frame = ctk.CTkFrame(frame)
        top_frame.pack(pady=5)
        self.meal_menu = ctk.CTkOptionMenu(top_frame, values=["Sáng", "Trưa", "Tối"])
        self.meal_menu.pack(side="left", padx=5)

        # Thanh tìm món
        self.search_entry = ctk.CTkEntry(top_frame, placeholder_text="🔍 Tìm món ăn...", width=200)
        self.search_entry.pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="Tìm", fg_color="#00BFA6", command=self.filter_foods).pack(side="left", padx=5)

        # Danh sách món
        self.food_list = ctk.CTkTextbox(frame, width=350, height=300)
        self.food_list.pack(side="left", padx=20, pady=10)
        self.show_all_foods()

        right = ctk.CTkFrame(frame)
        right.pack(side="left", padx=10)

        ctk.CTkButton(right, text="➕ Thêm vào bữa", command=self.add_selected_food, fg_color="#00BFA6").pack(pady=5)
        ctk.CTkButton(right, text="📊 Tính dinh dưỡng", command=self.calculate_meal).pack(pady=5)
        ctk.CTkButton(right, text="📅 Tổng ngày", command=self.calculate_total_day).pack(pady=5)

        self.result_label = ctk.CTkLabel(right, text="", font=("Arial", 14))
        self.result_label.pack(pady=10)

        self.chart_frame = ctk.CTkFrame(right)
        self.chart_frame.pack(pady=10)

        self.progress = ctk.CTkProgressBar(right, width=250)
        self.progress.pack(pady=10)
        self.progress.set(0)

    def show_all_foods(self):
        self.food_list.delete("1.0", "end")
        for f in foods_data:
            self.food_list.insert("end", f"{f[0]} ({f[1]} kcal)\n")

    def filter_foods(self):
        keyword = self.search_entry.get().lower()
        self.food_list.delete("1.0", "end")
        for f in foods_data:
            if keyword in f[0].lower():  # tìm theo từ khóa
                self.food_list.insert("end", f"{f[0]} ({f[1]} kcal)\n")

    def add_selected_food(self):
        try:
            selected = self.food_list.get("sel.first", "sel.last").split(" (")[0]
            meal_type = self.meal_menu.get()
            for f in foods_data:
                if f[0] == selected:
                    self.food_selection[meal_type].append(f)
                    messagebox.showinfo("Đã thêm", f"Thêm {selected} vào bữa {meal_type}")
                    self.save_meal_history(meal_type, selected)
                    return
        except:
            messagebox.showwarning("⚠️", "Hãy chọn một món ăn trong danh sách!")

    def calculate_meal(self):
        meal = self.meal_menu.get()
        foods = self.food_selection[meal]
        if not foods:
            messagebox.showwarning("Chưa chọn món", "Hãy chọn ít nhất 1 món ăn!")
            return
        total_cal = sum(f[1] for f in foods)
        pro, fat, carb = sum(f[2] for f in foods), sum(f[3] for f in foods), sum(f[4] for f in foods)
        self.result_label.configure(text=f"{meal}: {total_cal:.1f} kcal (P:{pro:.1f} F:{fat:.1f} C:{carb:.1f})")

        for w in self.chart_frame.winfo_children():
            w.destroy()
        fig, ax = plt.subplots(figsize=(3.5, 3.5))
        ax.pie([pro, fat, carb], labels=["Protein", "Fat", "Carbs"], autopct="%1.1f%%")
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack()

        if self.user_data:
            limit = self.user_data.get("tdee", 1800)
            self.progress.set(min(total_cal / limit, 1))
            if total_cal > limit:
                messagebox.showwarning("⚠️ Cảnh báo", "Bữa ăn vượt mức calo khuyến nghị!")

    def calculate_total_day(self):
        total = sum(sum(f[1] for f in meal) for meal in self.food_selection.values())
        messagebox.showinfo("Tổng calo hôm nay", f"{total:.1f} kcal")

    def save_meal_history(self, meal_type, food_name):
        date = str(datetime.date.today())
        if date not in self.meal_history:
            self.meal_history[date] = {}
        if meal_type not in self.meal_history[date]:
            self.meal_history[date][meal_type] = []
        self.meal_history[date][meal_type].append(food_name)
        with open("meal_history.json", "w", encoding="utf-8") as f:
            json.dump(self.meal_history, f, indent=4, ensure_ascii=False)

    # ====================== TAB SỨC KHỎE ======================
    def build_health_tab(self):
        frame = self.main_frame
        ctk.CTkLabel(frame, text="Sức khỏe", font=("Arial", 22, "bold")).pack(pady=10)
        self.health_label = ctk.CTkLabel(frame, text="Chưa có dữ liệu người dùng", font=("Arial", 14))
        self.health_label.pack(pady=5)
        ctk.CTkButton(frame, text="📊 Hiển thị biểu đồ", command=self.show_health_chart, fg_color="#00BFA6").pack(pady=10)
        self.chart_frame = ctk.CTkFrame(frame)
        self.chart_frame.pack(pady=10)

    def show_health_chart(self):
        try:
            data = json.load(open("user_data.json", "r", encoding="utf-8"))
            bmi, w, h, tdee = data["bmi"], data["weight"], data["height"], data["tdee"]
            self.health_label.configure(
                text=f"BMI: {bmi} — {'Cân đối' if 18.5 <= bmi <= 23 else 'Không cân đối'}\nTDEE: {tdee} kcal")

            for wdg in self.chart_frame.winfo_children():
                wdg.destroy()
            fig, ax = plt.subplots(figsize=(3, 3))
            ax.bar(["Chiều cao(m)", "Cân nặng(kg)", "BMI", "TDEE"], [h / 100, w, bmi, tdee])
            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack()
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    # ====================== TAB CHATBOT ======================
    def build_chat_tab(self):
        frame = self.main_frame
        ctk.CTkLabel(frame, text="🤖 Trợ lý AI nhỏ (offline)", font=("Arial", 22, "bold")).pack(pady=10)
        self.chat_display = ctk.CTkTextbox(frame, width=800, height=380)
        self.chat_display.pack(pady=10)
        self.chat_entry = ctk.CTkEntry(frame, placeholder_text="Nhập câu hỏi về dinh dưỡng, BMI, calo...", width=700)
        self.chat_entry.pack(side="left", padx=5)
        ctk.CTkButton(frame, text="Gửi", command=self.handle_chat, fg_color="#00BFA6").pack(side="left", padx=5)

    def handle_chat(self):
        q = self.chat_entry.get().lower().strip()
        self.chat_display.insert("end", f"👤 Bạn: {q}\n")
        ans = self.chatbot_response(q)
        self.chat_display.insert("end", f"🤖 Trợ lý: {ans}\n\n")
        self.chat_display.see("end")
        self.chat_entry.delete(0, "end")

    def chatbot_response(self, q):
        data = self.user_data
        bmi = data.get("bmi", 22)
        tdee = data.get("tdee", 1800)
        if "bmi" in q:
            return f"Chỉ số BMI của bạn là {bmi}. {'Cân đối' if 18.5 <= bmi <= 23 else 'Nên điều chỉnh chế độ ăn.'}"
        if "calo" in q:
            return f"TDEE khuyến nghị của bạn là {tdee} kcal/ngày."
        if "ăn" in q or "món" in q:
            return "Nên ăn nhiều rau xanh, cá, trứng, yến mạch, chia nhỏ bữa, tránh đồ chiên rán và đường."
        return "Tôi chưa hiểu. Hãy hỏi: 'BMI của tôi?', 'Calo khuyến nghị?', 'Nên ăn gì?'"

    # ====================== TAB LỊCH SỬ ======================
    def build_history_tab(self):
        frame = self.main_frame
        ctk.CTkLabel(frame, text="📅 Lịch sử ăn uống", font=("Arial", 22, "bold")).pack(pady=10)
        box = ctk.CTkTextbox(frame, width=800, height=400)
        box.pack(pady=10)
        try:
            data = json.load(open("meal_history.json", "r", encoding="utf-8"))
            for date, meals in data.items():
                box.insert("end", f"\n📆 {date}:\n")
                for meal, foods in meals.items():
                    box.insert("end", f"  🍽️ {meal}: {', '.join(foods)}\n")
        except:
            box.insert("end", "Chưa có lịch sử ăn uống.")

# ====================== CHẠY ỨNG DỤNG ======================
if __name__ == "__main__":
    app = CalorieCounterApp()
    app.mainloop()
