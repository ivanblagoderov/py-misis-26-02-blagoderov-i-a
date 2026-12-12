import tkinter as tk
from tkinter import messagebox, ttk


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('good morning!')

        tk.Label(self, text='How many hours did you sleep?').pack(pady=5)
        self.hours_input = tk.Entry(self, width=30)
        self.hours_input.pack(padx=10)

        self.mood_input = ttk.Combobox(
            self,
            values=['i am good today', 'i am feel sadness', 'i am happy'],
            state='readonly',
        )
        self.mood_input.current(0)
        self.mood_input.pack(pady=5)

        ready_button = tk.Button(self, text='I AM READY', command=self.button_clicked)
        ready_button.pack()

        self.result = tk.Label(self, wraplength=290)
        self.result.pack(padx=10, pady=5)

    def button_clicked(self):
        text = self.hours_input.get().strip().replace(',', '.')
        if not text.replace('.', '', 1).isdecimal():
            messagebox.showwarning('Sleep Diary', 'Enter a number.', parent=self)
            return

        hours = float(text)
        if hours <= 0 or hours > 24:
            messagebox.showwarning('Sleep Diary', 'Enter more than 0 and at most 24 hours.', parent=self)
            return

        mood = self.mood_input.get()
        if mood == 'i am good today':
            if hours <= 7:
                self.result.config(text='good day, get to bed early tonight')
            else:
                self.result.config(text='you can anything today!')
        elif mood == 'i am feel sadness':
            if hours <= 7:
                self.result.config(text='go to sleep right now')
            else:
                self.result.config(text='what happened? ;(')
        else:
            if hours <= 7:
                self.result.config(text='thats great but start change your sleep habbits')
            else:
                self.result.config(text='i envy you!!!')


if __name__ == '__main__':
    window = MainWindow()
    window.mainloop()
