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
from textual.widgets import Header, Footer, DataTable, Static, Input, Label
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
    reformat()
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
                reformat()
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


def update_notes(note_id, new_text):
    notes = load_notes()
    edited = False
    for note in notes:
        if note["id"] == note_id:
            note["text"] = new_text
            save_notes(notes)
            return True
    return False

def edit_notes(note_id, new_text):
    edited = update_notes(note_id,new_text)
    if edited:
        print("Successfully edited note to : ", new_text)
    else:
        print("id not found")

class NoteInputScreen(ModalScreen):
    BINDINGS = [("escape", "dismiss", "Cancel")]

    def __init__(self, initial_text="", title="New note"):
        super().__init__()
        self.initial_text = initial_text
        self.title_text = title

    def compose(self) -> ComposeResult:
        yield Label(self.title_text)
        yield Input(value=self.initial_text, placeholder="Type your note and hit Enter")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value)


class NotesScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Back"),
        ("a", "add_note", "Add"),
        ("e", "edit_note", "Edit"),
        ("d", "delete_note", "Delete"),
        #("r", "renumber", "Renumber"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield DataTable()
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("ID", "Created")
        table.add_column("Note", key="note")
        table.cursor_type = "row"
        self.fill_table()

    def fill_table(self) -> None:
        table = self.query_one(DataTable)
        table.clear()
        for note in load_notes():
            table.add_row(note["id"],note["created"],note["text"],key = str(note["id"]))

    def action_renumber(self) -> None:
        count = reformat()
        self.fill_table()
        self.notify(f"Renumbered {count} notes")

    def action_add_note(self) -> None:
        self.app.push_screen(NoteInputScreen(), self.handle_new_note)

    def handle_new_note(self, text) -> None:
        if text and text.strip():
            new_note = create_note(text.strip())
            self.fill_table()
            self.notify("Note Added")

    def action_edit_note(self) -> None:
        table = self.query_one(DataTable)
        if not table.row_count:
            return
        row_key = table.coordinate_to_cell_key(table.cursor_coordinate).row_key
        note_id = int(row_key.value)

        current_text = None
        for note in load_notes():
            if note["id"] == note_id:
                current_text = note["text"]
                break
        if current_text is None:
            self.notify("Note Not Found", severity="error")
            return

        self.editing_id = note_id
        self.app.push_screen(NoteInputScreen(current_text, "Edit note"), self.handle_edit_note)

    def handle_edit_note(self, text) -> None:
        if not (text and text.strip()):
            return
        text = text.strip()
        if update_notes(self.editing_id, text):
            table = self.query_one(DataTable)
            table.update_cell(str(self.editing_id), "note", text)
            self.notify("Note Edited")
        else:
            self.notify("Note Not Found", severity="error")

    def action_delete_note(self) -> None:
        table = self.query_one(DataTable)
        if table.row_count:
            row_key = table.coordinate_to_cell_key(table.cursor_coordinate).row_key
            note_id = int(row_key.value)
            if remove_notes(note_id):
                self.fill_table()
                self.notify("Note Deleted")
            else:
                self.notify("Note Not Found", severity="error")

class Homescreen(Screen):
    BINDINGS = [("enter", "open_notes", "Browse notes")]
    FONTS = ["big", "doom", "slant", "standard", "banner3"]

    DEFAULT_CSS = """
    Homescreen {
    align: center middle;
    }
    Homescreen > Static {
    width: auto;
    height: auto;
    color: red;
    text-style: bold;
    }
    """
    def compose(self) -> ComposeResult:
        yield Static(self.banner_text(self.FONTS[0]), id="banner", markup=False)
        yield Footer()

    def on_mount(self) -> None:
        self.font_index = 0
        self.set_interval(1.5, self.next_font)

    def banner_text(self, font: str) -> str:
        return pyfiglet.figlet_format("NOTE MAKER", font=font)

    def next_font(self) -> None:
        self.font_index = (self.font_index + 1) % len(self.FONTS)
        font = self.FONTS[self.font_index]
        text = self.banner_text(font)
        self.query_one("#banner", Static).update(text)

    def action_open_notes(self) -> None:
        self.app.push_screen(NotesScreen())


class NotesApp(App):
    BINDINGS = [("q", "app.quit", "Quit")]

    def on_mount(self) -> None:
        self.push_screen(Homescreen())

def reformat():
    notes = load_notes()
    notes.sort(key = lambda n: n["id"])
    for counter, note in enumerate(notes,start = 1):
        note["id"] = counter
    save_notes(notes)
    return len(notes)


         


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
    elif command == "reformat":
        count = reformat
        print(f"Renumbered {count} notes")
    else:
        print("unknown command")

if __name__ == "__main__":
    main()