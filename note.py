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

NOTES_FILE = Path("/Users/avxshv/Documents/notes.json") #add your p[ath] here instead

def load_notes():
    if (Path.exists(NOTES_FILE) == 0):
        return []
    with open(NOTES_FILE, "r") as f:
        return json.load(f)


def save_notes(notes):
    with open(NOTES_FILE, "w") as f:
        json.dump(notes, f, indent = 2)

def add_note(text):
    notes = load_notes()
    highest = 0
    for note in notes: 
        if note["id"] > highest:
            highest = note["id"]
    next_id = highest + 1
    notes.append({"id": next_id, "text": text, "created": datetime.now().strftime("%Y-%m-%d %H:%M")})
    save_notes(notes)
    print("Added note : ", next_id)

def list_notes():
    notes = load_notes()
    if not notes:
        print("No notes yet.")
        return
    else:
        for note in notes:
            print(note["id"],note["text"],note["created"])

def delete_notes(note_id):
    notes = load_notes()
    if not notes:
        print("No notes yet.")
        return
    else:
        id = note_id
        found = False
        for note in notes:
            if note["id"] == note_id:
                found = True
                notes.remove(note)
                save_notes(notes)
                break
            else:
                found = False

        if found == True:
            print("succesfully deleted")
        else:
            print("entry not found")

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
        new_text = str(sys.argv[2:])
        edit_notes(note_id,new_text)
    else:
        print("unknown command")

if __name__ == "__main__":
    main()