const API_URL = "http://127.0.0.1:5000";

let currentNotes = [];
let currentNoteIndex = null;


// ======================================
// PAGE LOAD
// ======================================

document.addEventListener("DOMContentLoaded", function () {
    loadNotes();

    document.getElementById("noteModal").addEventListener("click", function (event) {
        if (event.target === this) {
            closeNote();
        }
    });
});


// ======================================
// LOAD NOTES
// ======================================

async function loadNotes() {

    try {
        const response = await fetch(`${API_URL}/notes`);

        if (!response.ok) {
            throw new Error("Failed to load notes.");
        }

        const result = await response.json();

        currentNotes = Array.isArray(result)
            ? result
            : result.notes || [];

        displayNotes();

    } catch (error) {
        console.error("Load Notes Error:", error);
        alert("Cannot connect to Flask backend.");
    }
}


// ======================================
// ADD NOTE
// ======================================

async function addNote() {

    const title = document.getElementById("noteTitle").value.trim();
    const content = document.getElementById("noteContent").value.trim();

    if (!title || !content) {
        alert("Please enter both title and content.");
        return;
    }

    try {
        const response = await fetch(`${API_URL}/add-note`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ title, content })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unable to add note.");
        }

        currentNotes = result.notes;

        document.getElementById("noteTitle").value = "";
        document.getElementById("noteContent").value = "";
        document.getElementById("searchInput").value = "";

        displayNotes();

        alert("Note added successfully!");

    } catch (error) {
        console.error("Add Note Error:", error);
        alert(error.message);
    }
}


// ======================================
// DISPLAY NOTES
// ======================================

function displayNotes() {

    const notesList = document.getElementById("notesList");
    const noteCount = document.getElementById("noteCount");
    const searchText = document.getElementById("searchInput").value.trim().toLowerCase();

    notesList.innerHTML = "";

    noteCount.textContent =
        `${currentNotes.length} ${currentNotes.length === 1 ? "Note" : "Notes"}`;

    const filteredNotes = currentNotes
        .map((note, index) => ({ note, index }))
        .filter(item =>
            item.note.title.toLowerCase().includes(searchText) ||
            item.note.content.toLowerCase().includes(searchText)
        );

    if (filteredNotes.length === 0) {

        const emptyMessage = document.createElement("div");
        emptyMessage.className = "empty-notes";

        emptyMessage.textContent = searchText
            ? "No matching notes found."
            : "No notes yet. Add your first note!";

        notesList.appendChild(emptyMessage);
        return;
    }

    filteredNotes.forEach(function (item) {

        const note = item.note;
        const index = item.index;

        const card = document.createElement("div");
        card.className = "note-card";

        const heading = document.createElement("h3");
        heading.textContent = note.title;

        const preview = document.createElement("p");
        preview.className = "note-preview";
        preview.textContent = note.content.length > 120
            ? note.content.substring(0, 120) + "..."
            : note.content;

        const buttons = document.createElement("div");
        buttons.className = "note-buttons";

        const openButton = document.createElement("button");
        openButton.className = "open-note-btn";
        openButton.textContent = "Open";
        openButton.onclick = () => openNote(index);

        const deleteButton = document.createElement("button");
        deleteButton.className = "delete-note-btn";
        deleteButton.textContent = "Delete";
        deleteButton.onclick = () => deleteNote(index);

        buttons.appendChild(openButton);
        buttons.appendChild(deleteButton);

        card.appendChild(heading);
        card.appendChild(preview);
        card.appendChild(buttons);

        notesList.appendChild(card);
    });
}


// ======================================
// SEARCH NOTES
// ======================================

function searchNotes() {
    displayNotes();
}


// ======================================
// OPEN NOTE
// ======================================

function openNote(index) {

    const note = currentNotes[index];

    if (!note) return;

    currentNoteIndex = index;

    document.getElementById("modalTitle").textContent = note.title;
    document.getElementById("readTitle").textContent = note.title;
    document.getElementById("modalContent").textContent = note.content;

    document.getElementById("noteReadView").style.display = "block";
    document.getElementById("noteEditView").style.display = "none";

    document.getElementById("noteModal").style.display = "flex";
}


// ======================================
// CLOSE NOTE
// ======================================

function closeNote() {

    document.getElementById("noteModal").style.display = "none";
    currentNoteIndex = null;
}


// ======================================
// START EDIT
// ======================================

function startEditNote() {

    if (currentNoteIndex === null) return;

    const note = currentNotes[currentNoteIndex];

    document.getElementById("editNoteTitle").value = note.title;
    document.getElementById("editNoteContent").value = note.content;

    document.getElementById("noteReadView").style.display = "none";
    document.getElementById("noteEditView").style.display = "block";
}


// ======================================
// CANCEL EDIT
// ======================================

function cancelEditNote() {

    document.getElementById("noteReadView").style.display = "block";
    document.getElementById("noteEditView").style.display = "none";
}


// ======================================
// SAVE EDITED NOTE
// ======================================

async function saveEditedNote() {

    if (currentNoteIndex === null) return;

    const title = document.getElementById("editNoteTitle").value.trim();
    const content = document.getElementById("editNoteContent").value.trim();

    if (!title || !content) {
        alert("Please enter both title and content.");
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/edit-note/${currentNoteIndex}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ title, content })
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unable to edit note.");
        }

        currentNotes = result.notes;

        displayNotes();
        openNote(currentNoteIndex);

        alert("Note updated successfully!");

    } catch (error) {
        console.error("Edit Note Error:", error);
        alert(error.message);
    }
}


// ======================================
// DELETE NOTE
// ======================================

async function deleteNote(index) {

    if (!confirm("Are you sure you want to delete this note?")) {
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/delete-note/${index}`,
            { method: "DELETE" }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unable to delete note.");
        }

        currentNotes = result.notes;
        displayNotes();

        if (currentNoteIndex === index) {
            closeNote();
        }

        alert("Note deleted successfully!");

    } catch (error) {
        console.error("Delete Note Error:", error);
        alert(error.message);
    }
}


// ======================================
// UNDO DELETE NOTE
// ======================================

async function undoDeleteNote() {

    try {
        const response = await fetch(
            `${API_URL}/undo-delete-note`,
            { method: "POST" }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "No deleted note available.");
        }

        currentNotes = result.notes;
        displayNotes();

        alert("Note restored successfully!");

    } catch (error) {
        console.error("Undo Error:", error);
        alert(error.message);
    }
}
