# ==========================================
# PRIORITY QUEUE FOR TASKS
# ==========================================

class PriorityQueue:

    def __init__(self):
        self.tasks = []

    # Add task according to priority
    def enqueue(self, task):

        self.tasks.append(task)

        priority_value = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        self.tasks.sort(
            key=lambda x: priority_value.get(
                x.get("priority"), 4
            )
        )

    # Remove highest priority task
    def dequeue(self):

        if self.is_empty():
            return None

        return self.tasks.pop(0)

    # Get all tasks
    def get_tasks(self):
        return self.tasks

    # Check empty queue
    def is_empty(self):
        return len(self.tasks) == 0


# ==========================================
# QUEUE FOR TASK REMINDERS (FIFO)
# ==========================================

class ReminderQueue:

    def __init__(self):
        self.reminders = []

    # Add reminder
    def enqueue(self, reminder):
        self.reminders.append(reminder)

    # Remove oldest reminder
    def dequeue(self):

        if self.is_empty():
            return None

        return self.reminders.pop(0)

    # Get all reminders
    def get_reminders(self):
        return self.reminders

    # Check empty queue
    def is_empty(self):
        return len(self.reminders) == 0


# ==========================================
# NODE FOR NOTES LINKED LIST
# ==========================================

class NoteNode:

    def __init__(self, title, content):

        self.title = title
        self.content = content
        self.next = None


# ==========================================
# LINKED LIST FOR NOTES
# ==========================================

class NotesLinkedList:

    def __init__(self):
        self.head = None

    # Add note at the end
    def add_note(self, title, content):

        new_node = NoteNode(title, content)

        if self.head is None:
            self.head = new_node
            return

        current = self.head

        while current.next is not None:
            current = current.next

        current.next = new_node

    # Get all notes
    def get_notes(self):

        notes = []
        current = self.head

        while current is not None:

            notes.append({
                "title": current.title,
                "content": current.content
            })

            current = current.next

        return notes

    # Delete note by index
    def delete_note(self, index):

        if not isinstance(index, int) or index < 0:
            return False

        if self.head is None:
            return False

        # Delete first node
        if index == 0:
            self.head = self.head.next
            return True

        current = self.head

        for _ in range(index - 1):

            if current.next is None:
                return False

            current = current.next

        if current.next is None:
            return False

        current.next = current.next.next

        return True

    # Edit note
    def edit_note(self, index, title, content):

        if not isinstance(index, int) or index < 0:
            return False

        current = self.head

        for _ in range(index):

            if current is None:
                return False

            current = current.next

        if current is None:
            return False

        current.title = title
        current.content = content

        return True

    # Search notes
    def search_notes(self, keyword):

        results = []

        current = self.head

        keyword = str(keyword).lower().strip()

        if not keyword:
            return results

        index = 0

        while current is not None:

            if (
                keyword in current.title.lower()
                or keyword in current.content.lower()
            ):

                results.append({
                    "index": index,
                    "title": current.title,
                    "content": current.content
                })

            current = current.next
            index += 1

        return results


# ==========================================
# STACK FOR DELETED NOTES (LIFO)
# ==========================================

class DeletedNotesStack:

    def __init__(self):
        self.notes = []

    # Push deleted note
    def push(self, note):
        self.notes.append(note)

    # Pop most recently deleted note
    def pop(self):

        if self.is_empty():
            return None

        return self.notes.pop()

    # Check if stack is empty
    def is_empty(self):
        return len(self.notes) == 0

    # Get all deleted notes
    def get_notes(self):
        return self.notes

