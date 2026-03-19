from tkinter import *
from tkinter import messagebox
import requests


class GitHubApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub Explorer")
        self.root.geometry("700x500")

        self.base_url = "https://api.github.com"
        self.headers = {
            'User-Agent': 'Python-App',
            'Accept': 'application/vnd.github.v3+json'
        }

        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="GITHUB EXPLORER",
              font=("Arial", 20, "bold")).pack(pady=10)

        menu_frame = Frame(self.root)
        menu_frame.pack(pady=10)

        Button(menu_frame, text="Профиль", command=self.show_profile,
               bg="#5F9EA0", padx=20, pady=5).pack(side=LEFT, padx=5)
        Button(menu_frame, text="Репозитории", command=self.show_repos,
               bg="#5F9EA0", padx=20, pady=5).pack(side=LEFT, padx=5)
        Button(menu_frame, text="Поиск", command=self.search_repos,
               bg="#5F9EA0", padx=20, pady=5).pack(side=LEFT, padx=5)
        Button(menu_frame, text="Выход", command=self.root.quit,
               bg="#FF6346", padx=20, pady=5).pack(side=LEFT, padx=5)

        input_frame = Frame(self.root)
        input_frame.pack(fill=X, padx=10, pady=5)

        Label(input_frame, text="Введите:").pack(side=LEFT)

        self.input_entry = Entry(input_frame, width=50)
        self.input_entry.pack(side=LEFT, padx=5, fill=X, expand=True)

        self.input_btn = Button(input_frame, text="Поиск", command=self.execute_input)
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

    def make_request(self, url):
        try:
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                self.log("Пользователь не найден")
            elif response.status_code == 403:
                self.log("Слишком много запросов")
            else:
                self.log(f"Ошибка {response.status_code}")
            return None

        except Exception as e:
            self.log(f"Ошибка: {e}")
            return None

    def show_profile(self):
        self.current_action = self._show_profile
        self.set_hint("Введите имя пользователя GitHub")

    def _show_profile(self, username):
        self.clear()
        self.log(f"Ищу пользователя {username}...")

        url = f"{self.base_url}/users/{username}"
        data = self.make_request(url)

        if data:
            self.log(f"Имя: {data.get('name', 'Не указано')}")
            self.log(f"Ссылка: {data.get('html_url', 'Не указано')}")
            self.log(f"Репозитории: {data.get('public_repos', 0)}")
            self.log(f"Подписчики: {data.get('followers', 0)}")
            self.log(f"Подписки: {data.get('following', 0)}")

    def show_repos(self):
        self.current_action = self._show_repos
        self.set_hint("Введите имя пользователя GitHub")

    def _show_repos(self, username):
        self.clear()
        self.log(f"Загружаю репозитории {username}...")

        url = f"{self.base_url}/users/{username}/repos?per_page=10&sort=updated"
        repos = self.make_request(url)

        if repos is None:
            return

        if not repos:
            self.log(f"У пользователя {username} нет репозиториев")
            return

        self.log(f"Найдено репозиториев: {len(repos)}")

        for i, repo in enumerate(repos, 1):
            self.log(f"{i}. {repo['name']}")
            self.log(f"   Язык: {repo.get('language', 'Не указан')}")
            self.log(f"   Звезд: {repo.get('stargazers_count', 0)}")
            self.log(f"   Ссылка: {repo['html_url']}\n")

    def search_repos(self):
        self.current_action = self._search_repos
        self.set_hint("Введите название для поиска")

    def _search_repos(self, query):
        self.clear()
        self.log(f"Ищу репозитории: '{query}'")

        url = f"{self.base_url}/search/repositories?q={query}&per_page=10"
        result = self.make_request(url)

        if result is None:
            return

        total = result.get('total_count', 0)
        items = result.get('items', [])

        self.log(f"Всего найдено: {total}")

        if not items:
            self.log("Ничего не найдено")
            return

        for i, repo in enumerate(items, 1):
            self.log(f"{i}. {repo['full_name']}")
            self.log(f"   Звезд: {repo.get('stargazers_count', 0)}")
            self.log(f"   Ссылка: {repo['html_url']}\n")


root = Tk()
app = GitHubApp(root)
root.mainloop()