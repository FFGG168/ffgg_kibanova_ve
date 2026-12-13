import tkinter as tk


def add_task(entry, task_list):
    task = entry.get().strip()
    if task:
        task_list.insert(tk.END, task)
        entry.delete(0, tk.END)


def delete_task(task_list):
    selected = task_list.curselection()
    if selected:
        task_list.delete(selected[0])


def main():
    window = tk.Tk()
    window.title("Мой список задач")

    entry = tk.Entry(window, width=40)
    entry.pack(padx=10, pady=10)

    task_list = tk.Listbox(window, width=45)
    task_list.pack(padx=10, pady=5)

    add_button = tk.Button(
        window, text="Добавить задачу", command=lambda: add_task(entry, task_list)
    )
    add_button.pack(pady=5)

    delete_button = tk.Button(
        window, text="Удалить задачу", command=lambda: delete_task(task_list)
    )
    delete_button.pack(pady=5)

    window.mainloop()


if __name__ == "__main__":
    main()
