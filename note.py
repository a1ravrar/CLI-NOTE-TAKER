#!/Users/avxshv/Desktop/note/.venv/bin/python
import json
from pathlib import Path
from datetime import datetime
import sys
import rich
import pyfiglet
from rich.console import Console
console = Console(highlight=False)
from rich.panel import Panel
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, DataTable, Static, Input
from textual.screen import Screen, ModalScreen

NOTES_FILE = Path("/Users/avxshv/Documents/notes.json") #add your p[ath] here instead

def load_notes():
    if (Path.exists(NOTES_FILE) == 0):
        return []
    with open(NOTES_FILE, "r") as f:
        return json.load(f)


def save_notes(notes):
    with open(NOTES_FILE, "w") as f:
        json.dump(notes, f, indent = 2)


def create_note(text):
    notes = load_notes()
    highest = 0
    for note in notes: 
        if note["id"] > highest:
            highest = note["id"]
    next_id = highest + 1
    new_note = {"id":next_id,"text":text,"created": datetime.now().strftime("%Y-%m-%d %H:%M")}
    notes.append(new_note)
    save_notes(notes)
    return new_note

def add_note(text):
    new_note = create_note(text)
    print("Added note : ", new_note["id"])

def list_notes():
    notes = load_notes()
    if not notes:
        print("No notes yet.")
        return
    else:
        for note in notes:
            print(note["id"],note["text"],note["created"])

def remove_notes(note_id):
    notes = load_notes()
    if not notes:
        return False
    else:
        found = False
        for note in notes:
            if note["id"] == note_id:
                found = True
                notes.remove(note)
                save_notes(notes)
                break
            else:
                found = False

        return found

def delete_notes(note_id):
    if remove_notes(note_id):
        print("Successfully deleted")
    else:
        print("Not Found")

def search_notes(query):
    notes = load_notes()
    found = False
    for note in notes:
        if query.lower() in note["text"].lower():
            print(note["id"],note["created"],note["text"])
            found = True
    if found:
        return
    else:
        print("no matches")

def cli():
    text = pyfiglet.figlet_format("NOTE MAKER")
    console.print(text, style = "bold red")

def show_usage():
    console.print("Usage: python3 note.py <command> [arguments]", style="bold")
    console.print("""
Commands:
  add <text>            Add a new note
  list                  Show all notes
  search <text>         Find notes containing the text
  search_id <id>        Show one note by its id
  edit <id> <text>      Replace a note's text
  delete <id>           Delete the note with that id
  tui                   TUI Mode
""", highlight=False)

def display_notes(notes):
    if not notes:
        print("no matches found")
    else:
        for note in notes:
            console.print(Panel(note["text"], title=f"Note {note['id']}", subtitle=note["created"], expand=False, border_style="green"))


def search_id(note_id):
    notes = load_notes()
    matches = []
    for note in notes:
        if note["id"] == note_id:
            matches.append(note)
    display_notes(matches)


def edit_notes(note_id, new_text):
    notes = load_notes()
    for note in notes:
        if note["id"] == note_id:
            note["text"] = new_text
            print("Successfully edited note to : ", new_text)

    save_notes(notes)

class AddNoteScreen(ModalScreen):
    BINDINGS = [("escape", "dismiss", "Cancel")]

    def compose(self) -> ComposeResult:
        yield Input(placeholder="Type your note and press Enter")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value)

class NotesScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Back"),
        ("d", "delete_note", "Delete"),
        ("a","add_note","Add"),
                ]
    def compose(self) -> ComposeResult:
        yield Header()
        yield DataTable()
        yield Footer()

    def action_add_note(self) -> None:
        self.app.push_screen(AddNoteScreen(), self.handle_new_note)

    def handle_new_note(self, text) -> None:
        if text and text.strip():
            text = text.strip()
            new_note = create_note(text)
            table = self.query_one(DataTable)
            table.add_row(new_note["id"],new_note["created"],new_note["text"],key=str(new_note["id"]))
            self.notify("Note Added")

    def action_delete_note(self) -> ComposeResult:
        table = self.query_one(DataTable)
        if table.row_count:
            row_key = table.coordinate_to_cell_key(table.cursor_coordinate).row_key
            id = int(row_key.value)
            returned = remove_notes(id)
            if returned:
                table.remove_row(row_key)
                self.notify("Note Deleted")
            else:
                self.notify("Note Not Found", severity="error")


    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("ID","Created","Note")
        table.cursor_type = "row"
        notes = load_notes()
        for note in notes:
            table.add_row(note["id"],note["created"],note["text"],key = str(note["id"]))

class NotesApp(App):
    BINDINGS = [("q", "app.quit", "Quit")]
    def on_mount(self) -> None:
        self.push_screen(Homescreen())

class Homescreen(Screen):
    BINDINGS = [("enter", "open_notes", "Browse notes")]
    def action_open_notes(self) -> None:
        self.app.push_screen(NotesScreen())
    def compose(self) -> ComposeResult:
        yield Static(pyfiglet.figlet_format("NOTE MAKER"),markup = False)
        yield Footer()
         


# sys.argv is a list of everything typed after python3

def main():  # python3 note.py "add"
    cli()
    if len(sys.argv) <2: 
        show_usage()
        return
    command = sys.argv[1]
    if command == "add":
        result = " ".join(sys.argv[2:])
        if not result: 
            print("add valid text")
        add_note(result)
    elif command == "list":
        list_notes()
    elif command == "delete":
        note_id = int(sys.argv[2])
        delete_notes(note_id)
    elif command == "search":
        query = " ".join(sys.argv[2:])
        search_notes(query)
    elif command == "search_id":
        note_id = int(sys.argv[2])
        search_id(note_id)
    elif command == "edit":
        note_id = int(sys.argv[2])
        new_text = " ".join(sys.argv[3:])
        edit_notes(note_id,new_text)
    elif command == "tui":
        NotesApp().run()
    else:
        print("unknown command")

if __name__ == "__main__":
    main()