from tkinter import *
import psutil
import time


def update_info():
    cpu = psutil.cpu_percent(interval=0.1)
    cpu_label.config(text=f"Загрузка: {cpu}%")
    cpu_progress['value'] = cpu

    ram = psutil.virtual_memory()
    ram_label.config(text=f"Загрузка: {ram.percent}%")
    ram_progress['value'] = ram.percent
    ram_total.config(text=f"Всего: {ram.total / 1024 ** 3:.2f} ГБ")
    ram_used.config(text=f"Использовано: {ram.used / 1024 ** 3:.2f} ГБ")
    ram_free.config(text=f"Свободно: {ram.available / 1024 ** 3:.2f} ГБ")

    disk = psutil.disk_usage('/')
    disk_label.config(text=f"Загрузка: {disk.percent}%")
    disk_progress['value'] = disk.percent
    disk_total.config(text=f"Всего: {disk.total / 1024 ** 3:.2f} ГБ")
    disk_used.config(text=f"Использовано: {disk.used / 1024 ** 3:.2f} ГБ")
    disk_free.config(text=f"Свободно: {disk.free / 1024 ** 3:.2f} ГБ")

    time_label.config(text=f"Время: {time.strftime('%H:%M:%S')}")

    if monitoring:
        root.after(2000, update_info)


def start_monitoring():
    global monitoring
    monitoring = True
    start_btn.config(state=DISABLED)
    stop_btn.config(state=NORMAL)
    update_info()


def stop_monitoring():
    global monitoring
    monitoring = False
    start_btn.config(state=NORMAL)
    stop_btn.config(state=DISABLED)


root = Tk()
root.title("Системный монитор")
root.geometry("500x500")
root.resizable(False, False)

monitoring = False

Label(root, text="СИСТЕМНЫЙ МОНИТОР", font=("Arial", 18, "bold")).pack(pady=10)

cpu_frame = LabelFrame(root, text="ПРОЦЕССОР", padx=10, pady=10)
cpu_frame.pack(fill=X, padx=20, pady=5)

cpu_label = Label(cpu_frame, text="Загрузка: 0%")
cpu_label.pack(anchor=W)

cpu_progress = Progressbar(cpu_frame, length=400, mode='determinate')
cpu_progress.pack(pady=5)

Label(cpu_frame, text=f"Ядер: {psutil.cpu_count()}").pack(anchor=W)

ram_frame = LabelFrame(root, text="ОПЕРАТИВНАЯ ПАМЯТЬ", padx=10, pady=10)
ram_frame.pack(fill=X, padx=20, pady=5)

ram_label = Label(ram_frame, text="Загрузка: 0%")
ram_label.pack(anchor=W)

ram_progress = Progressbar(ram_frame, length=400, mode='determinate')
ram_progress.pack(pady=5)

ram_total = Label(ram_frame, text="Всего: 0 ГБ")
ram_total.pack(anchor=W)

ram_used = Label(ram_frame, text="Использовано: 0 ГБ")
ram_used.pack(anchor=W)

ram_free = Label(ram_frame, text="Свободно: 0 ГБ")
ram_free.pack(anchor=W)

disk_frame = LabelFrame(root, text="ЖЕСТКИЙ ДИСК", padx=10, pady=10)
disk_frame.pack(fill=X, padx=20, pady=5)

disk_label = Label(disk_frame, text="Загрузка: 0%")
disk_label.pack(anchor=W)

disk_progress = Progressbar(disk_frame, length=400, mode='determinate')
disk_progress.pack(pady=5)

disk_total = Label(disk_frame, text="Всего: 0 ГБ")
disk_total.pack(anchor=W)

disk_used = Label(disk_frame, text="Использовано: 0 ГБ")
disk_used.pack(anchor=W)

disk_free = Label(disk_frame, text="Свободно: 0 ГБ")
disk_free.pack(anchor=W)

time_label = Label(root, text="Время: --:--:--", font=("Arial", 12, "bold"))
time_label.pack(pady=10)

btn_frame = Frame(root)
btn_frame.pack(pady=10)

start_btn = Button(btn_frame, text="ЗАПУСТИТЬ", command=start_monitoring, bg="#32CD32")
start_btn.pack(side=LEFT, padx=5)

stop_btn = Button(btn_frame, text="ОСТАНОВИТЬ", command=stop_monitoring, bg="#FF6346", state=DISABLED)
stop_btn.pack(side=LEFT, padx=5)

update_info()

root.mainloop()