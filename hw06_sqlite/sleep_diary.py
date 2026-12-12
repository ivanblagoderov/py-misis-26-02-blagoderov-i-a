import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from PyQt6.QtCore import QStandardPaths
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QHeaderView, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)


ADVICE = {
    'i am good today': ('good day, get to bed early tonight', 'you can anything today!'),
    'i am feel sadness': ('go to sleep right now', 'what happened? ;('),
    'i am happy': ('thats great but start change your sleep habbits', 'i envy you!!!'),
}


def prepare_database(db):
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS sleep_entries (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            hours REAL NOT NULL CHECK (hours > 0 AND hours <= 24),
            mood TEXT NOT NULL,
            saved_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        );
    ''')


def save_entry(db, name, hours, mood):
    with db:
        db.execute('INSERT OR IGNORE INTO users (name) VALUES (?)', (name,))
        user_id, = db.execute('SELECT id FROM users WHERE name = ?', (name,)).fetchone()
        db.execute(
            'INSERT INTO sleep_entries (user_id, hours, mood) VALUES (?, ?, ?)',
            (user_id, hours, mood),
        )


def load_history(db):
    return db.execute('''
        SELECT sleep_entries.saved_at, users.name, sleep_entries.hours, sleep_entries.mood
        FROM sleep_entries
        JOIN users ON sleep_entries.user_id = users.id
        ORDER BY sleep_entries.id DESC
    ''').fetchall()


def create_window(db):
    window = QWidget()
    window.setWindowTitle('good morning! — Sleep Diary')
    window.resize(720, 440)

    name_input = QLineEdit()
    name_input.setPlaceholderText('Your name')
    hours_input = QLineEdit()
    hours_input.setPlaceholderText('Hours slept')
    mood_input = QComboBox()
    mood_input.addItems(ADVICE)
    save_button = QPushButton('I AM READY')
    result = QLabel()
    result.setWordWrap(True)
    history = QTableWidget(0, 4)
    history.setHorizontalHeaderLabels(['Saved at', 'Name', 'Hours', 'Mood'])
    history.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    history.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

    def show_history():
        rows = load_history(db)
        history.setRowCount(len(rows))
        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                history.setItem(row, column, QTableWidgetItem(str(value)))

    def button_clicked():
        name = name_input.text().strip()
        if not name:
            QMessageBox.warning(window, 'Sleep Diary', 'Enter your name.')
            return
        try:
            hours = float(hours_input.text().replace(',', '.'))
            if not 0 < hours <= 24:
                raise ValueError
        except ValueError:
            QMessageBox.warning(window, 'Sleep Diary', 'Enter hours greater than 0 and up to 24.')
            return

        mood = mood_input.currentText()
        try:
            save_entry(db, name, hours, mood)
        except sqlite3.Error as error:
            QMessageBox.critical(window, 'Sleep Diary', f'Could not save your entry. {error}')
            return

        short_sleep, long_sleep = ADVICE[mood]
        result.setText(short_sleep if hours <= 7 else long_sleep)
        hours_input.clear()
        show_history()

    layout = QVBoxLayout(window)
    for widget in (QLabel('How did you sleep today?'), name_input, hours_input,
                   mood_input, save_button, result, QLabel('Sleep history'), history):
        layout.addWidget(widget)
    save_button.clicked.connect(button_clicked)
    show_history()
    return window


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('Sleep Diary')
    folder = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    folder.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(folder / 'sleep_diary.sqlite3')) as db:
        prepare_database(db)
        window = create_window(db)
        window.show()
        return app.exec()


if __name__ == '__main__':
    sys.exit(main())
