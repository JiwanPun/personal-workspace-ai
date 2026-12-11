import json
import os

from data_structures import NotesLinkedList, DeletedNotesStack


# ==========================================
# FILE LOCATIONS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NOTES_FILE = os.path.join(BASE_DIR, "notes.json")
DELETED_NOTES_FILE = os.path.join(BASE_DIR, "deleted_notes.json")


# ==========================================
# CREATE DATA STRUCTURES
# ==========================================

notes_list = NotesLinkedList()
deleted_stack = DeletedNotesStack()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def restore_notes(notes):
    notes_list.head = None

    for note in notes:
        notes_list.add_note(note["title"], note["content"])


# ==========================================
# LOAD NOTES
# ==========================================

def load_notes():

    notes_list.head = None
    deleted_stack.notes.clear()

    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, "r", encoding="utf-8") as file:
                notes = json.load(file)

            if isinstance(notes, list):
                for note in notes:
                    if isinstance(note, dict):
                        title = note.get("title", "")
                        content = note.get("content", "")

                        if isinstance(title, str) and isinstance(content, str):
                            if title.strip() and content.strip():
                                notes_list.add_note(title, content)

        except (json.JSONDecodeError, OSError):
            print("Error loading notes.")

    load_deleted_notes()

    return notes_list.get_notes()


# ==========================================
# SAVE NOTES
# ==========================================

def save_notes():

    try:
        with open(NOTES_FILE, "w", encoding="utf-8") as file:
            json.dump(
                notes_list.get_notes(),
                file,
                indent=4,
                ensure_ascii=False
            )
        return True

    except OSError:
        print("Error saving notes.")
        return False


# ==========================================
# LOAD DELETED NOTES
# ==========================================

def load_deleted_notes():

    deleted_stack.notes.clear()

    if os.path.exists(DELETED_NOTES_FILE):
        try:
            with open(DELETED_NOTES_FILE, "r", encoding="utf-8") as file:
                deleted_notes = json.load(file)

            if isinstance(deleted_notes, list):
                for note in deleted_notes:
                    if isinstance(note, dict):
                        title = note.get("title")
                        content = note.get("content")

                        if isinstance(title, str) and isinstance(content, str):
                            deleted_stack.push({
                                "title": title,
                                "content": content
                            })

        except (json.JSONDecodeError, OSError):
            print("Error loading deleted notes.")


# ==========================================
# SAVE DELETED NOTES
# ==========================================

def save_deleted_notes():

    try:
        with open(DELETED_NOTES_FILE, "w", encoding="utf-8") as file:
            json.dump(
                deleted_stack.get_notes(),
                file,
                indent=4,
                ensure_ascii=False
            )
        return True

    except OSError:
        print("Error saving deleted notes.")
        return False


# ==========================================
# SAVE BOTH FILES
# ==========================================

def save_all():
    return save_notes() and save_deleted_notes()


# ==========================================
# ADD NOTE
# ==========================================

def add_note(title, content):

    if not isinstance(title, str) or not isinstance(content, str):
        return None

    title = title.strip()
    content = content.strip()

    if not title or not content:
        return None

    notes_list.add_note(title, content)

    if not save_notes():
        notes_list.delete_note(len(notes_list.get_notes()) - 1)
        return None

    return notes_list.get_notes()


# ==========================================
# DELETE NOTE
# ==========================================

def delete_note(index):

    try:
        index = int(index)
    except (ValueError, TypeError):
        return None

    old_notes = notes_list.get_notes()
    old_deleted = deleted_stack.get_notes().copy()

    if index < 0 or index >= len(old_notes):
        return None

    deleted_note = old_notes[index]

    if not notes_list.delete_note(index):
        return None

    deleted_stack.push(deleted_note)

    if not save_all():
        restore_notes(old_notes)
        deleted_stack.notes = old_deleted
        save_all()
        return None

    return notes_list.get_notes()


# ==========================================
# UNDO DELETE NOTE
# ==========================================

def undo_delete_note():

    if deleted_stack.is_empty():
        return None

    old_notes = notes_list.get_notes()
    old_deleted = deleted_stack.get_notes().copy()

    deleted_note = deleted_stack.pop()

    notes_list.add_note(
        deleted_note["title"],
        deleted_note["content"]
    )

    if not save_all():
        restore_notes(old_notes)
        deleted_stack.notes = old_deleted
        save_all()
        return None

    return notes_list.get_notes()


# ==========================================
# EDIT NOTE
# ==========================================

def edit_note(index, title, content):

    try:
        index = int(index)
    except (ValueError, TypeError):
        return None

    if not isinstance(title, str) or not isinstance(content, str):
        return None

    title = title.strip()
    content = content.strip()

    if not title or not content:
        return None

    old_notes = notes_list.get_notes()

    if index < 0 or index >= len(old_notes):
        return None

    if not notes_list.edit_note(index, title, content):
        return None

    if not save_notes():
        restore_notes(old_notes)
        save_notes()
        return None

    return notes_list.get_notes()


# ==========================================
# SEARCH NOTES
# ==========================================

def search_notes(keyword):

    if not isinstance(keyword, str):
        return []

    return notes_list.search_notes(keyword.strip())
