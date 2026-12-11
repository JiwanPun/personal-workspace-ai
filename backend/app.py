from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import uuid
import json
import os
from groq import Groq
from dotenv import load_dotenv

from data_structures import (
    PriorityQueue,
    ReminderQueue
)

from notes import (
    load_notes,
    add_note,
    delete_note,
    undo_delete_note as restore_deleted_note,
    edit_note,
    search_notes
)


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)
CORS(app)

# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(BASE_DIR, "data.json")
SCHEDULE_FILE = os.path.join(BASE_DIR, "schedules.json")

# ==========================================
# GROQ AI CHATBOT CONFIGURATION
# ==========================================

load_dotenv(os.path.join(BASE_DIR, ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

groq_client = (
    Groq(api_key=GROQ_API_KEY)
    if GROQ_API_KEY
    else None
)

CHATBOT_MODEL ="openai/gpt-oss-120b"

# ==========================================
# DATA STRUCTURES
# ==========================================

task_queue = PriorityQueue()

reminder_queue = ReminderQueue()

queued_reminders = set()


# Load saved notes
load_notes()


# ==========================================
# JSON FILE FUNCTIONS
# ==========================================

def read_json(file_path, default):

    if not os.path.exists(file_path):
        return default

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data

    except (json.JSONDecodeError, OSError):
        return default


def write_json(file_path, data):

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# ==========================================
# TASK MANAGER
# ==========================================

# Load saved tasks
def load_tasks():

    task_queue.tasks.clear()

    tasks = read_json(DATA_FILE, [])

    for task in tasks:

        if not isinstance(task, dict):
            continue

        if "id" not in task:
            task["id"] = str(uuid.uuid4())

        if task.get("priority") not in ["High", "Medium", "Low"]:
            task["priority"] = "Low"

        task_queue.enqueue(task)

    save_tasks()


# Save tasks
def save_tasks():

    write_json(DATA_FILE, task_queue.get_tasks())


# Load tasks when Flask starts
load_tasks()


# Home route
@app.route("/")
def home():

    return "Personal Workspace AI Backend is Running!"


# Add Task
@app.route("/add-task", methods=["POST"])
def add_task():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    priority = data.get("priority", "Low")

    if not name:
        return jsonify({
            "success": False,
            "message": "Task name is required"
        }), 400

    if priority not in ["High", "Medium", "Low"]:
        return jsonify({
            "success": False,
            "message": "Invalid task priority"
        }), 400

    task = {
        "id": str(uuid.uuid4()),
        "name": name,
        "priority": priority,
        "deadline": data.get("deadline", ""),
        "completed": False
    }

    task_queue.enqueue(task)

    save_tasks()

    return jsonify({
        "success": True,
        "message": "Task added successfully",
        "tasks": task_queue.get_tasks()
    }), 201


# Get Tasks
@app.route("/tasks", methods=["GET"])
def get_tasks():

    return jsonify(task_queue.get_tasks())


# Complete Task
@app.route("/complete-task/<int:index>", methods=["PUT"])
def complete_task(index):

    tasks = task_queue.get_tasks()

    if index < 0 or index >= len(tasks):

        return jsonify({
            "success": False,
            "message": "Task not found"
        }), 404

    tasks[index]["completed"] = True

    save_tasks()

    return jsonify({
        "success": True,
        "message": "Task completed successfully",
        "tasks": tasks
    })


# Delete Task
@app.route("/delete-task/<int:index>", methods=["DELETE"])
def delete_task(index):

    tasks = task_queue.get_tasks()

    if index < 0 or index >= len(tasks):

        return jsonify({
            "success": False,
            "message": "Task not found"
        }), 404

    tasks.pop(index)

    save_tasks()

    return jsonify({
        "success": True,
        "message": "Task deleted successfully",
        "tasks": tasks
    })


# ==========================================
# TASK REMINDERS
# ==========================================

@app.route("/reminders", methods=["GET"])
def get_reminders():

    tasks = task_queue.get_tasks()

    now = datetime.now()

    for task in tasks:

        if not task.get("deadline") or task.get("completed"):
            continue

        reminder_key = task["id"]

        if reminder_key in queued_reminders:
            continue

        try:

            deadline_text = task["deadline"]

            if len(deadline_text) == 10:

                deadline = datetime.strptime(
                    deadline_text,
                    "%Y-%m-%d"
                ).replace(hour=9)

            else:

                deadline = datetime.fromisoformat(deadline_text)

            if now >= deadline:

                reminder_queue.enqueue(task)

                queued_reminders.add(reminder_key)

        except (ValueError, TypeError):
            continue

    reminders = []

    while not reminder_queue.is_empty():

        reminders.append(
            reminder_queue.dequeue()
        )

    return jsonify(reminders)


# ==========================================
# NOTES MANAGER
# ==========================================

# Get Notes
@app.route("/notes", methods=["GET"])
def get_notes():

    return jsonify(load_notes())


# Add Note
@app.route("/add-note", methods=["POST"])
def create_note():

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:

        return jsonify({
            "success": False,
            "message": "Title and content are required"
        }), 400

    notes = add_note(title, content)

    return jsonify({
        "success": True,
        "message": "Note added successfully",
        "notes": notes
    }), 201


# Search Notes
@app.route("/search-notes", methods=["GET"])
def find_notes():

    keyword = request.args.get(
        "keyword",
        request.args.get("q", "")
    )

    results = search_notes(keyword)

    return jsonify({
        "success": True,
        "keyword": keyword,
        "notes": results
    })


# Delete Note (notes.py manages the Deleted Notes Stack)
@app.route("/delete-note/<int:index>", methods=["DELETE"])
def remove_note(index):

    updated_notes = delete_note(index)

    if updated_notes is None:
        return jsonify({
            "success": False,
            "message": "Note not found or could not be deleted."
        }), 404

    return jsonify({
        "success": True,
        "message": "Note deleted successfully",
        "notes": updated_notes
    })


# Undo Delete Note
@app.route("/undo-delete-note", methods=["POST"])
def undo_deleted_note_route():

    notes = restore_deleted_note()

    if notes is None:
        return jsonify({
            "success": False,
            "message": "No deleted notes available to restore."
        }), 400

    return jsonify({
        "success": True,
        "message": "Note restored successfully",
        "notes": notes
    })


# Edit Note
@app.route("/edit-note/<int:index>", methods=["PUT"])
def update_note(index):

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:

        return jsonify({
            "success": False,
            "message": "Title and content are required"
        }), 400

    notes = edit_note(
        index,
        title,
        content
    )

    if notes is None:

        return jsonify({
            "success": False,
            "message": "Note not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Note updated successfully",
        "notes": notes
    })


# ==========================================
# SCHEDULE MANAGER
# ==========================================

# Load saved schedules
def load_schedules():

    schedules = read_json(SCHEDULE_FILE, [])

    return schedules if isinstance(schedules, list) else []


# Save schedules
def save_schedules(schedules):

    write_json(SCHEDULE_FILE, schedules)


# Check schedule conflicts
def find_schedule_conflicts(new_schedule, schedules):

    conflicts = []

    new_start = datetime.fromisoformat(
        new_schedule["date"] + "T" + new_schedule["start_time"]
    )

    new_end = datetime.fromisoformat(
        new_schedule["date"] + "T" + new_schedule["end_time"]
    )

    for schedule in schedules:

        try:

            if schedule["date"] != new_schedule["date"]:
                continue

            existing_start = datetime.fromisoformat(
                schedule["date"] + "T" + schedule["start_time"]
            )

            existing_end = datetime.fromisoformat(
                schedule["date"] + "T" + schedule["end_time"]
            )

            if (
                new_start < existing_end
                and existing_start < new_end
            ):

                conflicts.append(schedule)

        except (KeyError, ValueError, TypeError):
            continue

    return conflicts


# Validate schedule details
def validate_schedule(data):

    name = data.get("name", "").strip()

    date_text = data.get("date", "")
    start_time = data.get("start_time", "")
    end_time = data.get("end_time", "")

    if not all([name, date_text, start_time, end_time]):
        return None

    try:

        datetime.strptime(date_text, "%Y-%m-%d")

        start = datetime.strptime(start_time, "%H:%M")

        end = datetime.strptime(end_time, "%H:%M")

    except ValueError:
        return None

    if end <= start:
        return None

    return {
        "name": name,
        "date": date_text,
        "start_time": start_time,
        "end_time": end_time
    }


# Get all schedules
@app.route("/schedules", methods=["GET"])
def get_schedules():

    return jsonify(load_schedules())


# Add Schedule
@app.route("/add-schedule", methods=["POST"])
def add_schedule():

    data = request.get_json(silent=True) or {}

    details = validate_schedule(data)

    if details is None:

        return jsonify({
            "success": False,
            "message": "Please enter valid activity details and times."
        }), 400

    schedules = load_schedules()

    new_schedule = {
        "id": str(uuid.uuid4()),
        **details
    }

    conflicts = find_schedule_conflicts(
        new_schedule,
        schedules
    )

    if conflicts and not data.get("allow_conflict", False):

        return jsonify({
            "success": False,
            "conflict": True,
            "message": "This activity overlaps with an existing activity.",
            "conflicts": conflicts
        }), 409

    schedules.append(new_schedule)

    save_schedules(schedules)

    return jsonify({
        "success": True,
        "conflict": len(conflicts) > 0,
        "message": (
            "Activity saved with a conflict warning."
            if conflicts
            else "Activity scheduled successfully."
        ),
        "schedule": new_schedule,
        "conflicts": conflicts,
        "schedules": schedules
    }), 201


# Edit Schedule
@app.route("/edit-schedule/<string:schedule_id>", methods=["PUT"])
def edit_schedule(schedule_id):

    data = request.get_json(silent=True) or {}

    details = validate_schedule(data)

    if details is None:

        return jsonify({
            "success": False,
            "message": "Please enter valid activity details and times."
        }), 400

    schedules = load_schedules()

    existing = None

    for activity in schedules:

        if activity.get("id") == schedule_id:
            existing = activity
            break

    if existing is None:

        return jsonify({
            "success": False,
            "message": "Scheduled activity not found."
        }), 404

    updated_schedule = {
        "id": schedule_id,
        **details
    }

    other_schedules = [
        activity for activity in schedules
        if activity.get("id") != schedule_id
    ]

    conflicts = find_schedule_conflicts(
        updated_schedule,
        other_schedules
    )

    if conflicts and not data.get("allow_conflict", False):

        return jsonify({
            "success": False,
            "conflict": True,
            "message": "This activity overlaps with another activity.",
            "conflicts": conflicts
        }), 409

    for index, activity in enumerate(schedules):

        if activity.get("id") == schedule_id:

            schedules[index] = updated_schedule
            break

    save_schedules(schedules)

    return jsonify({
        "success": True,
        "message": (
            "Activity updated with a conflict warning."
            if conflicts
            else "Activity updated successfully."
        ),
        "conflicts": conflicts,
        "schedules": schedules
    })


# Delete Schedule
@app.route("/delete-schedule/<string:schedule_id>", methods=["DELETE"])
def delete_schedule(schedule_id):

    schedules = load_schedules()

    updated_schedules = [
        activity for activity in schedules
        if activity.get("id") != schedule_id
    ]

    if len(updated_schedules) == len(schedules):

        return jsonify({
            "success": False,
            "message": "Scheduled activity not found."
        }), 404

    save_schedules(updated_schedules)

    return jsonify({
        "success": True,
        "message": "Activity deleted successfully.",
        "schedules": updated_schedules
    })


# ==========================================
# AI CHATBOT
# ==========================================

@app.route("/chat", methods=["POST"])
def chatbot():

    if groq_client is None:
        return jsonify({
            "success": False,
            "message": "Groq API key is missing. Please configure your .env file."
        }), 500

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    history = data.get("history", [])

    if not message:
        return jsonify({
            "success": False,
            "message": "Please enter a question."
        }), 400

    if not isinstance(message, str) or not isinstance(history, list):
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    # System instructions
    system_prompt = """
You are Personal Workspace AI, a helpful chatbot for students
and general users.

YOUR RESPONSE STYLE:

1. Use simple, natural and student-friendly language.
2. Keep simple answers short.
3. Use Markdown formatting properly.
4. Never print Markdown symbols as decorative text.

HEADINGS:
- Use ## for main headings.
- Use ### for subheadings.
- Do not use headings for short answers.

TEXT:
- Use **bold** only for important words.
- Use normal paragraphs for explanations.
- Keep paragraphs short.

LISTS:
- Use - for bullet points.
- Use numbered lists for steps.
- Keep each point on a separate line.

TABLES:
- Use Markdown tables only when comparing information.
- Always include a header row and separator row.
- Keep each row and column properly aligned.
- Do not use tables for ordinary explanations.
- Never create incomplete tables.

Example:

| Feature | Description |
|---|---|
| RAM | Temporary memory |
| ROM | Permanent memory |

PROGRAMMING:
- Explain the logic briefly.
- Put code inside fenced code blocks.
- Always specify the programming language.
- Do not put code inside tables.

ANSWER LENGTH:
- Simple questions: 2-4 sentences.
- Explanations: short paragraphs with headings when needed.
- Comparisons: use a table.
- Step-by-step questions: use numbered lists.
- Detailed answers: only when requested.

IMPORTANT:
- Do not write unnecessary introductions.
- Do not repeat the user's question.
- Avoid unnecessary conclusions.
- Make answers easy to read on a computer or mobile screen.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    # Add previous conversation
    for item in history[-20:]:

        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role not in ["user", "assistant"]:
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        messages.append({
            "role": role,
            "content": content[:5000]
        })

    # Add current question
    if (
        len(messages) == 1
        or messages[-1]["role"] != "user"
        or messages[-1]["content"] != message
    ):
        messages.append({
            "role": "user",
            "content": message[:5000]
        })

    try:

        response = groq_client.chat.completions.create(
            model=CHATBOT_MODEL,
            messages=messages,
            temperature=0.4,
            max_completion_tokens=1000
        )

        answer = response.choices[0].message.content

        if not answer:
            raise ValueError("Empty AI response")

        return jsonify({
            "success": True,
            "reply": answer.strip()
        })

    except Exception as e:

        print("Chatbot Error:", str(e))

        return jsonify({
            "success": False,
            "message": "Sorry, something went wrong. Please try again."
        }), 500

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=False,
        host="127.0.0.1",
        port=5000
    )
