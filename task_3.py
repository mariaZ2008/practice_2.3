from tkinter import *
from tkinter import messagebox
import requests
import json
import os


class CurrencyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Курсы валют")
        self.root.geometry("700x500")

        self.url = "https://www.cbr-xml-daily.ru/daily_json.js"
        self.currencies = {}
        self.groups = {}
        self.data_file = "resource/save.json"

        if not os.path.exists("resource"):
            os.makedirs("resource")

        self.load_groups()
        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="МОНИТОРИНГ КУРСА ВАЛЮТ",
              font=("Arial", 18, "bold")).pack(pady=10)

        menu_frame = Frame(self.root)
        menu_frame.pack(pady=5)

        buttons = [
            ("Загрузить курсы", self.load_currencies),
            ("Все валюты", self.show_all),
            ("Найти валюту", self.find_currency),
            ("Создать группу", self.create_group),
            ("Все группы", self.show_groups),
            ("Добавить в группу", self.add_to_group),
            ("Удалить из группы", self.remove_from_group),
            ("Показать группу", self.show_group),
            ("Сохранить группы", self.save_groups),
            ("Загрузить группы", self.load_groups_from_file),
        ]

        for text, cmd in buttons:
            btn = Button(menu_frame, text=text, command=cmd, bg="#E6E6FA")
            btn.pack(side=LEFT, padx=2)

        input_frame = Frame(self.root)
        input_frame.pack(fill=X, padx=10, pady=5)

        Label(input_frame, text="Ввод:").pack(side=LEFT)

        self.input_entry = Entry(input_frame, width=50)
        self.input_entry.pack(side=LEFT, padx=5, fill=X, expand=True)

        self.input_btn = Button(input_frame, text="Выполнить", command=self.execute_input)
        self.input_btn.pack(side=LEFT)

        self.hint_label = Label(input_frame, text="", fg="gray")
        self.hint_label.pack(side=LEFT, padx=5)

        self.result_text = Text(self.root, height=20, font=("Courier", 10))
        self.result_text.pack(expand=True, fill=BOTH, padx=10, pady=5)

        scrollbar = Scrollbar(self.result_text)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.result_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.result_text.yview)

        self.current_action = None

    def log(self, text):
        self.result_text.insert(END, text + "\n")
        self.result_text.see(END)

    def clear(self):
        self.result_text.delete(1.0, END)

    def set_hint(self, text):
        self.hint_label.config(text=text)

    def execute_input(self):
        value = self.input_entry.get().strip()
        if not value:
            messagebox.showwarning("Внимание", "Введите данные")
            return

        if self.current_action:
            self.current_action(value)

        self.input_entry.delete(0, END)
        self.set_hint("")

    def load_currencies(self):
        self.clear()
        self.log("Загружаю курсы валют...")

        try:
            response = requests.get(self.url, timeout=5)

            if response.status_code == 200:
                data = response.json()

                for code, info in data['Valute'].items():
                    self.currencies[code] = {
                        'name': info['Name'],
                        'rate': info['Value'],
                        'nominal': info['Nominal']
                    }

                self.log("Курсы успешно загружены!")
                self.log(f"Загружено валют: {len(self.currencies)}")
            else:
                self.log("Ошибка загрузки")

        except Exception as e:
            self.log(f"Ошибка: {e}")

    def show_all(self):
        if not self.currencies:
            messagebox.showwarning("Внимание", "Сначала загрузите курсы")
            return

        self.clear()

        for code in sorted(self.currencies.keys()):
            info = self.currencies[code]
            rate = info['rate'] / info['nominal']
            self.log(f"{code} - {info['name']}: {rate:.2f} руб.")

    def find_currency(self):
        self.current_action = self._find_currency
        self.set_hint("Введите код (USD, EUR...)")

    def _find_currency(self, code):
        code = code.upper()

        if not self.currencies:
            messagebox.showwarning("Внимание", "Сначала загрузите курсы")
            return

        if code in self.currencies:
            info = self.currencies[code]
            rate = info['rate'] / info['nominal']
            self.clear()
            self.log(f"{code} - {info['name']}")
            self.log(f"Курс: {rate:.2f} руб.")
        else:
            messagebox.showerror("Ошибка", f"Валюта {code} не найдена")

    def create_group(self):
        self.current_action = self._create_group
        self.set_hint("Введите название группы")

    def _create_group(self, name):
        if name in self.groups:
            messagebox.showwarning("Внимание", f"Группа {name} уже существует")
            return

        self.groups[name] = []
        self.log(f"Группа '{name}' создана")

    def show_groups(self):
        if not self.groups:
            self.log("Нет созданных групп")
            return

        self.clear()

        for group, items in self.groups.items():
            self.log(f"{group}:")
            if items:
                for code in items:
                    if code in self.currencies:
                        info = self.currencies[code]
                        rate = info['rate'] / info['nominal']
                        self.log(f"  - {code} - {info['name']}: {rate:.2f} руб.")
                    else:
                        self.log(f"  - {code} - (нет данных)")
            else:
                self.log("  (пусто)")

    def add_to_group(self):
        if not self.groups:
            messagebox.showwarning("Внимание", "Сначала создайте группу")
            return

        self.current_action = self._add_to_group
        self.set_hint("Введите 'группа код' (например: main USD)")

    def _add_to_group(self, text):
        try:
            group, code = text.split()
            code = code.upper()

            if group not in self.groups:
                messagebox.showerror("Ошибка", f"Группа {group} не найдена")
                return

            if code not in self.currencies:
                messagebox.showerror("Ошибка", f"Валюта {code} не найдена")
                return

            if code in self.groups[group]:
                messagebox.showwarning("Внимание", f"{code} уже в группе")
                return

            self.groups[group].append(code)
            self.log(f"{code} добавлен в группу {group}")

        except:
            messagebox.showerror("Ошибка", "Неверный формат. Используйте: группа код")

    def remove_from_group(self):
        if not self.groups:
            messagebox.showwarning("Внимание", "Нет групп")
            return

        self.current_action = self._remove_from_group
        self.set_hint("Введите 'группа код'")

    def _remove_from_group(self, text):
        try:
            group, code = text.split()
            code = code.upper()

            if group not in self.groups:
                messagebox.showerror("Ошибка", f"Группа {group} не найдена")
                return

            if code not in self.groups[group]:
                messagebox.showerror("Ошибка", f"{code} нет в группе")
                return

            self.groups[group].remove(code)
            self.log(f"{code} удален из группы {group}")

        except:
            messagebox.showerror("Ошибка", "Неверный формат")

    def show_group(self):
        self.current_action = self._show_group
        self.set_hint("Введите название группы")

    def _show_group(self, group):
        if group not in self.groups:
            messagebox.showerror("Ошибка", f"Группа {group} не найдена")
            return

        self.clear()
        self.log(f"{group}:")
        items = self.groups[group]

        if not items:
            self.log("  Группа пуста")
            return

        for code in items:
            if code in self.currencies:
                info = self.currencies[code]
                rate = info['rate'] / info['nominal']
                self.log(f"  - {code} - {info['name']}: {rate:.2f} руб.")
            else:
                self.log(f"  - {code} - (нет данных)")

    def save_groups(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.groups, f, ensure_ascii=False, indent=2)
            self.log(f"Группы сохранены")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def load_groups_from_file(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.groups = json.load(f)
                self.log(f"Группы загружены. Всего: {len(self.groups)}")
            else:
                messagebox.showwarning("Внимание", "Файл не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def load_groups(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.groups = json.load(f)
        except:
            self.groups = {}


root = Tk()
app = CurrencyApp(root)
root.mainloop()