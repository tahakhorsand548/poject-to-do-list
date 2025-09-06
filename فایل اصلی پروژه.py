import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
from datetime import datetime

TASKS_FILE = "ذخيره سازي ديتا هاي ورودي.json"

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("يرنامه مدريت کار هاي روزانه")
        self.root.geometry("800x600")

        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")

        self.tasks = []
        
        self.load_tasks()

        self.create_widgets()
        
        self.populate_tasks_list()

    def create_widgets(self):

        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(input_frame, text="عنوان:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.title_entry = ttk.Entry(input_frame, width=40)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="تاریخ (YYYY-MM-DD):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = ttk.Entry(input_frame, width=40)
        self.date_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.date_entry.insert(0, datetime.now().strftime("1404-04-04"))

        ttk.Label(input_frame, text="توضیحات:").grid(row=2, column=0, padx=5, pady=5, sticky="nw")
        self.description_text = tk.Text(input_frame, height=5, width=40)
        self.description_text.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        input_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(self.root, padding="10")
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        self.add_button = ttk.Button(button_frame, text="افزودن کار به ليست برنامه ها", command=self.add_task)
        self.add_button.pack(side=tk.RIGHT, padx=5)

        self.delete_button = ttk.Button(button_frame, text="حذف کار انتخاب شده از ليست برنامه ها", command=self.delete_task)
        self.delete_button.pack(side=tk.LEFT, padx=5)

        self.complete_button = ttk.Button(button_frame, text="پايان يافتن کار /لغو", command=self.toggle_task_completion)
        self.complete_button.pack(side=tk.LEFT, padx=5)
        
        list_frame = ttk.Frame(self.root, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.task_listbox = tk.Listbox(list_frame, height=15, selectbackground="#a6a6a6", activestyle="none", font=("Tahoma", 11))
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.task_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.task_listbox.config(yscrollcommand=scrollbar.set)
        
        self.task_listbox.bind("<<ListboxSelect>>", self.show_task_details)

    def load_tasks(self):
        """وظایف را از فایل JSON بارگذاری می کند"""
        try:
            with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                self.tasks = json.load(f)
        except FileNotFoundError:
            self.tasks = []
        except json.JSONDecodeError:
            messagebox.showerror("خطا", f"فایل {TASKS_FILE} خراب است. یک فایل جدید ایجاد خواهد شد.")
            self.tasks = []


    def save_tasks(self):
        """وظایف را در فایل JSON ذخیره می کند"""
        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, indent=4, ensure_ascii=False)

    def populate_tasks_list(self):
        """لیست باکس را با وظایف موجود پر می کند و رنگ آمیزی می کند"""
        self.task_listbox.delete(0, tk.END)
        today = datetime.now().date()

        for i, task in enumerate(self.tasks):
            status_icon = "✅" if task['done'] else "❌"
            display_text = f"{status_icon} {task['title']} ({task['date']})"
            self.task_listbox.insert(tk.END, display_text)
            
            if task['done']:
                self.task_listbox.itemconfig(i, {'fg': 'green'})
            else:
                try:
                    task_date = datetime.strptime(task['date'], '%Y-%m-%d').date()
                    if task_date < today:
                        self.task_listbox.itemconfig(i, {'fg': 'red'})
                except ValueError:
                    pass

    def add_task(self):
        """یک وظیفه جدید به لیست اضافه می کند"""
        title = self.title_entry.get()
        date_str = self.date_entry.get()
        description = self.description_text.get("1.0", tk.END).strip()

        if not title or not date_str:
            messagebox.showwarning("ورودی ناقص", "لطفاً عنوان و تاریخ را وارد کنید.")
            return

        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showwarning("فرمت اشتباه", "لطفاً تاریخ را با فرمت YYYY-MM-DD وارد کنید.")
            return

        new_task = {
            "title": title,
            "description": description,
            "date": date_str,
            "done": False
        }
        
        self.tasks.append(new_task)
        self.save_tasks()
        self.populate_tasks_list()

        self.title_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.description_text.delete("1.0", tk.END)

    def delete_task(self):
        """وظیفه انتخاب شده را حذف می کند"""
        selected_indices = self.task_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("انتخاب نشده", "لطفاً یک کار را برای حذف انتخاب کنید.")
            return
        
        selected_index = selected_indices[0]
        
        confirm = messagebox.askyesno("تایید حذف", f"آیا از حذف وظیفه '{self.tasks[selected_index]['title']}' مطمئن هستید؟")
        if confirm:
            del self.tasks[selected_index]
            self.save_tasks()
            self.populate_tasks_list()

    def toggle_task_completion(self):
        """وضعیت انجام شدن یک وظیفه را تغییر می دهد"""
        selected_indices = self.task_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("انتخاب نشده", "لطفاً یک کار را برای تغییر وضعیت انتخاب کنید.")
            return
        
        selected_index = selected_indices[0]
        self.tasks[selected_index]['done'] = not self.tasks[selected_index]['done']
        self.save_tasks()
        self.populate_tasks_list()

    def show_task_details(self, event):
        """جزئیات وظیفه انتخاب شده را در فیلدهای ورودی نمایش می دهد"""
        selected_indices = self.task_listbox.curselection()
        if not selected_indices:
            return

        selected_index = selected_indices[0]
        task = self.tasks[selected_index]

        self.title_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.description_text.delete("1.0", tk.END)

        self.title_entry.insert(0, task['title'])
        self.date_entry.insert(0, task['date'])
        self.description_text.insert("1.0", task['description'])



if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
