import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Личная кинотека")
        self.root.geometry("800x500")
        self.root.resizable(True, True)

        # Файл для хранения данных
        self.data_file = "movies.json"
        self.movies = []          # список фильмов: [{"title": str, "genre": str, "year": int, "rating": float}]

        # Загрузка данных
        self.load_movies()

        # Создание интерфейса
        self.create_widgets()
        self.update_table()

        # Сохранение при закрытии
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ---------- Работа с JSON ----------
    def load_movies(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.movies = []

    def save_movies(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=2)
        except IOError as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    # ---------- GUI ----------
    def create_widgets(self):
        # Панель ввода данных
        input_frame = tk.LabelFrame(self.root, text="Добавить фильм", padx=10, pady=10)
        input_frame.pack(pady=10, fill=tk.X, padx=10)

        # Поля ввода
        tk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_title = tk.Entry(input_frame, width=30)
        self.entry_title.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.entry_genre = tk.Entry(input_frame, width=20)
        self.entry_genre.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Год выпуска:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_year = tk.Entry(input_frame, width=10)
        self.entry_year.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)

        tk.Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.entry_rating = tk.Entry(input_frame, width=10)
        self.entry_rating.grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)

        btn_add = tk.Button(input_frame, text="Добавить фильм", command=self.add_movie,
                            bg="#4CAF50", fg="white")
        btn_add.grid(row=1, column=4, padx=10, pady=5)

        # Панель фильтрации
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(pady=5, fill=tk.X, padx=10)

        tk.Label(filter_frame, text="Фильтр по жанру:").pack(side=tk.LEFT, padx=5)
        self.filter_genre = tk.Entry(filter_frame, width=15)
        self.filter_genre.pack(side=tk.LEFT, padx=5)
        self.filter_genre.bind("<KeyRelease>", lambda e: self.apply_filter())

        tk.Label(filter_frame, text="Фильтр по году:").pack(side=tk.LEFT, padx=5)
        self.filter_year = tk.Entry(filter_frame, width=8)
        self.filter_year.pack(side=tk.LEFT, padx=5)
        self.filter_year.bind("<KeyRelease>", lambda e: self.apply_filter())

        btn_reset = tk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter,
                              bg="#f0ad4e")
        btn_reset.pack(side=tk.LEFT, padx=10)

        # Таблица для отображения фильмов
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scroll_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)

        self.tree = ttk.Treeview(table_frame, columns=("title", "genre", "year", "rating"),
                                 show="headings",
                                 yscrollcommand=scroll_y.set,
                                 xscrollcommand=scroll_x.set)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")

        self.tree.column("title", width=250)
        self.tree.column("genre", width=150)
        self.tree.column("year", width=80)
        self.tree.column("rating", width=80)

        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Кнопка удаления выделенного фильма
        btn_delete = tk.Button(self.root, text="Удалить выбранный фильм", command=self.delete_movie,
                               bg="#d9534f", fg="white")
        btn_delete.pack(pady=5)

    # ---------- Логика работы с фильмами ----------
    def add_movie(self):
        title = self.entry_title.get().strip()
        genre = self.entry_genre.get().strip()
        year_str = self.entry_year.get().strip()
        rating_str = self.entry_rating.get().strip()

        # Валидация
        if not title or not genre:
            messagebox.showwarning("Ошибка", "Название и жанр обязательны.")
            return

        try:
            year = int(year_str)
            if year < 1888 or year > 2100:  # разумный диапазон
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка", "Год должен быть целым числом (например, 2020).")
            return

        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка", "Рейтинг должен быть числом от 0 до 10.")
            return

        # Добавление
        self.movies.append({
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        })
        self.save_movies()
        self.clear_input_fields()
        self.apply_filter()  # обновить таблицу с учётом текущего фильтра

    def delete_movie(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите фильм для удаления.")
            return
        # Получаем название фильма из выделенной строки
        item = self.tree.item(selected[0])
        title = item['values'][0]
        # Удаляем из списка по совпадению названия и года (чтобы быть точнее)
        for i, movie in enumerate(self.movies):
            if movie['title'] == title:
                del self.movies[i]
                break
        self.save_movies()
        self.apply_filter()

    def clear_input_fields(self):
        self.entry_title.delete(0, tk.END)
        self.entry_genre.delete(0, tk.END)
        self.entry_year.delete(0, tk.END)
        self.entry_rating.delete(0, tk.END)

    def apply_filter(self):
        """Обновляет таблицу с учётом фильтров по жанру и году."""
        genre_filter = self.filter_genre.get().strip().lower()
        year_filter = self.filter_year.get().strip()

        filtered = self.movies[:]
        if genre_filter:
            filtered = [m for m in filtered if genre_filter in m['genre'].lower()]
        if year_filter:
            try:
                year_int = int(year_filter)
                filtered = [m for m in filtered if m['year'] == year_int]
            except ValueError:
                # если фильтр по году не число, игнорируем его
                pass

        self.update_table(filtered)

    def reset_filter(self):
        self.filter_genre.delete(0, tk.END)
        self.filter_year.delete(0, tk.END)
        self.apply_filter()

    def update_table(self, movies_list=None):
        """Отображает список фильмов в таблице."""
        if movies_list is None:
            movies_list = self.movies
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполнение
        for movie in movies_list:
            self.tree.insert("", tk.END, values=(movie['title'], movie['genre'],
                                                 movie['year'], movie['rating']))

    def on_closing(self):
        self.save_movies()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()