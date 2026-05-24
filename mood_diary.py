# Run this file to start the Mood Diary program.
# This project uses only Python built-in libraries.

import csv
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


CSV_HEADERS = ["date", "mood", "reason", "diary", "suggestion"]
DATA_FILE = Path("mood_records.csv")

MOOD_OPTIONS = [
    "Happy",
    "Calm",
    "Sad",
    "Angry",
    "Anxious",
    "Tired",
    "Excited",
]

REASON_OPTIONS = [
    "Study",
    "Work",
    "Family",
    "Friendship",
    "Relationship",
    "Health",
    "Money",
    "Other",
]

SUGGESTIONS = {
    "Happy": "Keep this positive energy today.",
    "Calm": "Enjoy this peaceful moment.",
    "Sad": "Write down one thing that comforted you today.",
    "Angry": "Take three deep breaths before reacting.",
    "Anxious": "Break your task into one small step.",
    "Tired": "Take a short rest and drink some water.",
    "Excited": "Use this energy to finish one small goal.",
}


@dataclass
class MoodEntry:
    date: str
    mood: str
    reason: str
    diary: str
    suggestion: str

    def to_dict(self):
        return {
            "date": self.date,
            "mood": self.mood,
            "reason": self.reason,
            "diary": self.diary,
            "suggestion": self.suggestion,
        }

    @classmethod
    def from_dict(cls, row):
        return cls(
            date=row.get("date", ""),
            mood=row.get("mood", ""),
            reason=row.get("reason", ""),
            diary=row.get("diary", ""),
            suggestion=row.get("suggestion", ""),
        )


class MoodManager:
    def __init__(self, file_path=DATA_FILE):
        self.file_path = Path(file_path)
        self.ensure_file_exists()

    def ensure_file_exists(self):
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            with self.file_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
                writer.writeheader()

    def add_entry(self, entry):
        with self.file_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
            writer.writerow(entry.to_dict())

    def load_entries(self):
        self.ensure_file_exists()
        entries = []

        with self.file_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if any(row.values()):
                    entries.append(MoodEntry.from_dict(row))

        return entries

    def get_suggestion(self, mood):
        return SUGGESTIONS.get(mood, "Be kind to yourself today.")

    def get_mood_counts(self):
        entries = self.load_entries()
        return Counter(entry.mood for entry in entries)

    def get_most_common_mood(self):
        mood_counts = self.get_mood_counts()

        if not mood_counts:
            return None

        return mood_counts.most_common(1)[0][0]

    def search_by_mood(self, mood):
        mood_lower = mood.lower()
        return [
            entry
            for entry in self.load_entries()
            if entry.mood.lower() == mood_lower
        ]

    def delete_all_records(self):
        with self.file_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
            writer.writeheader()


def print_header():
    print("=" * 32)
    print("        Mood Diary")
    print("   Your Daily Emotion Space")
    print("=" * 32)


def pause():
    input("\nPress Enter to return to the main menu...")


def choose_from_menu(title, options):
    while True:
        print(f"\n===== {title} =====")
        for index, option in enumerate(options, start=1):
            print(f"{index}. {option}")

        choice = input("Please choose an option: ").strip()

        if choice.isdigit():
            choice_number = int(choice)
            if 1 <= choice_number <= len(options):
                return options[choice_number - 1]

        print("Invalid choice. Please enter a valid number.")


def get_valid_date():
    while True:
        user_input = input(
            "Date (YYYY-MM-DD, press Enter for today): "
        ).strip()

        if user_input == "":
            return datetime.today().strftime("%Y-%m-%d")

        try:
            datetime.strptime(user_input, "%Y-%m-%d")
            return user_input
        except ValueError:
            print("Invalid date format. Example: 2026-05-24")


def get_non_empty_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("This field cannot be empty.")


def add_new_entry(manager):
    print("\n===== Add a New Mood Entry =====")
    entry_date = get_valid_date()
    mood = choose_from_menu("Mood Category", MOOD_OPTIONS)
    reason = choose_from_menu("Mood Reason", REASON_OPTIONS)

    if reason == "Other":
        custom_reason = input("Please describe the reason briefly: ").strip()
        if custom_reason:
            reason = custom_reason

    diary = get_non_empty_text("Diary: ")
    suggestion = manager.get_suggestion(mood)

    entry = MoodEntry(
        date=entry_date,
        mood=mood,
        reason=reason,
        diary=diary,
        suggestion=suggestion,
    )

    manager.add_entry(entry)

    print("\nYour mood entry has been saved.")
    print(f"Self-care suggestion: {suggestion}")


def print_entry(entry, number=None):
    if number is not None:
        print(f"\n--- Entry {number} ---")
    else:
        print("\n----------------------")

    print(f"Date: {entry.date}")
    print(f"Mood: {entry.mood}")
    print(f"Reason: {entry.reason}")
    print(f"Diary: {entry.diary}")
    print(f"Suggestion: {entry.suggestion}")


def view_mood_history(manager):
    entries = manager.load_entries()

    print("\n===== Mood History =====")
    if not entries:
        print("No mood records found.")
        return

    for index, entry in enumerate(entries, start=1):
        print_entry(entry, index)


def view_mood_summary(manager):
    entries = manager.load_entries()

    print("\n===== Mood Summary =====")
    if not entries:
        print("No mood records found.")
        return

    mood_counts = manager.get_mood_counts()

    for mood in MOOD_OPTIONS:
        count = mood_counts.get(mood, 0)
        if count > 0:
            print(f"{mood}: {count} time(s)")

    most_common_mood = manager.get_most_common_mood()
    print(f"\nMost common mood: {most_common_mood}")


def search_entries_by_mood(manager):
    mood = choose_from_menu("Search by Mood", MOOD_OPTIONS)
    results = manager.search_by_mood(mood)

    print(f"\n===== Search Results: {mood} =====")
    if not results:
        print("No matching records found.")
        return

    for index, entry in enumerate(results, start=1):
        print_entry(entry, index)


def delete_all_records(manager):
    print("\n===== Delete All Records =====")
    confirmation = input(
        "This will permanently delete all mood records. Type YES to continue: "
    ).strip()

    if confirmation == "YES":
        manager.delete_all_records()
        print("All records have been deleted.")
    else:
        print("Delete cancelled.")


def main():
    manager = MoodManager()

    while True:
        print()
        print_header()
        print("1. Add a new mood entry")
        print("2. View mood history")
        print("3. View mood summary")
        print("4. Search entries by mood")
        print("5. Delete all records")
        print("6. Exit")

        choice = input("\nPlease choose an option: ").strip()

        if choice == "1":
            add_new_entry(manager)
            pause()
        elif choice == "2":
            view_mood_history(manager)
            pause()
        elif choice == "3":
            view_mood_summary(manager)
            pause()
        elif choice == "4":
            search_entries_by_mood(manager)
            pause()
        elif choice == "5":
            delete_all_records(manager)
            pause()
        elif choice == "6":
            print("Goodbye. Take care of yourself today.")
            break
        else:
            print("Invalid choice. Please choose a number from 1 to 6.")
            pause()


if __name__ == "__main__":
    main()
