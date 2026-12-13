"""Game class"""

# Import modules
from pathlib import Path
import sys

# Tkinter imports for GUI
import tkinter as tk
from tkinter import ttk, simpledialog

from room import Room
from item import Item
from player import Player
from command import Command
from actions import Actions


class Game:
    """The Game class manages the overall game state and flow."""

    def __init__(self):
        self.finished = False
        self.rooms = []
        self.commands = {}
        self.player = None
        self.directions = set()
        # Full words the player can type instead of the letter
        self.direction_words = {"NORD": "N", "SUD": "S", "EST": "E",
                                "OUEST": "O", "HAUT": "U", "BAS": "D"}

    # Setup the game
    def setup(self, player_name=None):
        """Initialize the game with rooms and commands"""
        self._setup_commands()
        self._setup_rooms()
        self._setup_player(player_name)


    def _setup_commands(self):
        """Initialize all game commands."""
        self.commands["help"] = Command("help"
                                        , " : afficher cette aide"
                                        , Actions.help
                                        , 0)
        self.commands["quit"] = Command("quit"
                                        , " : quitter le jeu"
                                        , Actions.quit
                                        , 0)
        self.commands["go"] = Command("go"
                                      , " <direction> : se déplacer (N, E, S, O, U, D)"
                                      , Actions.go
                                      , 1)
        self.commands["history"] = Command("history"
                                        , " : voir l'historique des pièces visitées"
                                        , Actions.history
                                        , 0)
        self.commands["back"] = Command("back"
                                        , " : revenir en arrière"
                                        , Actions.back
                                        , 0)
        self.commands["look"] = Command("look"
                                        , " : regarder ce qu'il y a dans le lieu"
                                        , Actions.look
                                        , 0)
        self.commands["take"] = Command("take"
                                        , " <objet> : prendre un objet"
                                        , Actions.take
                                        , 1)
        self.commands["drop"] = Command("drop"
                                        , " <objet> : poser un objet"
                                        , Actions.drop
                                        , 1)
        self.commands["check"] = Command("check"
                                         , " : voir son inventaire"
                                         , Actions.check
                                         , 0)


    def _setup_rooms(self):
        """Initialize all rooms and their exits."""
        # Create rooms with their associated images
        s = "une plage où l'avion s'est écrasé. Il y a des débris partout."
        beach = Room("Plage", s, image="plage.png", preposition="sur")

        s = "l'épave de l'avion. Il y a des valises par terre."
        wreck = Room("Epave", s, image="epave.png")

        s = "le campement des survivants, sous une aile de l'avion."
        camp = Room("Campement", s, image="campement.png")

        s = "une jungle très dense. Le brouillard est épais ici."
        jungle = Room("Jungle", s, image="jungle.png")

        s = "un vieux bunker plein de rouille."
        bunker = Room("Bunker", s, image="bunker.png")

        s = "une falaise avec beaucoup de vent. Un chemin descend vers la plage."
        cliff = Room("Falaise", s, image="falaise.png", preposition="sur")

        s = "une salle des machines toute noire. Il y a un vieux générateur."
        machine_room = Room("Salle des machines", s, image="salle_machines.png")

        s = "un vieux phare. La lumière est éteinte."
        lighthouse = Room("Phare", s, image="phare.png")

        # Add rooms to game
        rooms = [beach, wreck, camp, jungle, bunker, machine_room, cliff, lighthouse]
        for room in rooms:
            self.rooms.append(room)

        # Create exits
        beach.exits = {"N": camp, "E": None, "S": None, "O": wreck, "U": None, "D": None}
        wreck.exits = {"N": None, "E": beach, "S": None, "O": None, "U": None, "D": None}
        camp.exits = {"N": jungle, "E": None, "S": beach, "O": None, "U": None, "D": None}
        jungle.exits = {"N": None, "E": cliff, "S": camp, "O": bunker, "U": None, "D": None}
        bunker.exits = {"N": None, "E": jungle, "S": None, "O": None, "U": None, "D": machine_room}
        machine_room.exits = {"N": None, "E": None, "S": None, "O": None, "U": bunker, "D": None}
        # One way: we can go from Falaise to Plage but not back
        cliff.exits = {"N": None, "E": lighthouse, "S": beach, "O": jungle, "U": None, "D": None}
        lighthouse.exits = {"N": None, "E": None, "S": None, "O": cliff, "U": None, "D": None}

        # Add all the directions used in the map
        for room in self.rooms:
            self.directions.update(room.exits.keys())

        # Put the items in the rooms
        lamp = Item("lampe", "une lampe torche qui marche encore", 2)
        kit = Item("trousse", "une trousse de soins", 1)
        diary = Item("journal", "le journal du chercheur", 1)
        card = Item("carte", "une carte d'accès magnétique", 1)
        wreck.inventory["lampe"] = lamp
        wreck.inventory["trousse"] = kit
        bunker.inventory["journal"] = diary
        machine_room.inventory["carte"] = card


    def _setup_player(self, player_name=None):
        """Initialize the player."""
        if player_name is None:
            player_name = input("\nEntrez votre nom: ")

        self.player = Player(player_name)
        # Find the starting room by name instead of using index
        starting_room_name = "Plage"
        starting_room = next((room for room in self.rooms if room.name == starting_room_name))
        self.player.current_room = starting_room


    # Play the game
    def play(self):
        """Main game loop."""

        self.setup()
        self.print_welcome()
        # Loop until the game is finished
        while not self.finished:
            # Get the command from the player
            self.process_command(input("> "))


    # Process the command entered by the player
    def process_command(self, command_string) -> None:
        """Process the command entered by the player."""

        if not command_string.strip():
            return
        
        # Split the command string into a list of words
        list_of_words = command_string.strip().split(" ")
        
        command_word = list_of_words[0]

        # If the command is not recognized, print an error message
        if command_word not in self.commands:
            msg = f"\nCommande '{command_word}' non reconnue."
            msg += " Entrez 'help' pour voir la liste des commandes disponibles.\n"
            print(msg)
        # If the command is recognized, execute it
        else:
            command = self.commands[command_word]
            command.action(self, list_of_words, command.number_of_parameters)


    # Print the welcome message
    def print_welcome(self):
        """Print the welcome message."""
        # Guard against None values
        if not self.player or not self.player.name:
            return

        print(f"\nBienvenue {self.player.name} dans ce jeu d'aventure !")
        print("Entrez 'help' si vous avez besoin d'aide.")

        if self.player.current_room:
            print(self.player.current_room.get_long_description())


##############################
# Tkinter GUI Implementation #
##############################

class _StdoutRedirector:
    """Redirect sys.stdout writes into a Tkinter Text widget."""
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, msg):
        """Write message to the Text widget."""
        if msg:
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", msg)
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")

    def flush(self):
        """Flush method required by sys.stdout interface (no-op for Text widget)."""


class GameGUI(tk.Tk):
    """Tkinter GUI for the text-based adventure game.

    Layout layers:
    L3 (top): Split into left image area (600x400) and right buttons.
    L2 (middle): Scrolling terminal output.
    L1 (bottom): Command entry field.
    """

    IMAGE_WIDTH = 600
    IMAGE_HEIGHT = 400

    def __init__(self):
        super().__init__()
        self.title("TBA")
        self.geometry("900x700")  # Provide enough space
        self.minsize(900, 650)

        # Underlying game logic instance
        self.game = Game()

        # Ask player name via dialog (fallback to 'Joueur')
        name = simpledialog.askstring("Nom", "Entrez votre nom:", parent=self)
        if not name:
            name = "Joueur"
        self.game.setup(player_name=name)  # Pass name to avoid double prompt

        # Build UI layers
        self._build_layout()

        # Redirect stdout so game prints appear in terminal output area
        self.original_stdout = sys.stdout
        sys.stdout = _StdoutRedirector(self.text_output)

        # Print welcome text in GUI
        self.game.print_welcome()

        # Load initial room image
        self._update_room_image()

        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)


    # -------- Layout construction --------
    def _build_layout(self):
        # Configure root grid: 3 rows (L3, L2, L1)
        self.grid_rowconfigure(0, weight=0)  # Image/buttons fixed height
        self.grid_rowconfigure(1, weight=1)  # Terminal output expands
        self.grid_rowconfigure(2, weight=0)  # Entry fixed
        self.grid_columnconfigure(0, weight=1)

        # L3 Top frame
        top_frame = ttk.Frame(self)
        top_frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=(6,3))
        top_frame.grid_columnconfigure(0, weight=0)
        top_frame.grid_columnconfigure(1, weight=1)

        # L3L Image area (left)
        image_frame = ttk.Frame(top_frame, width=self.IMAGE_WIDTH, height=self.IMAGE_HEIGHT)
        image_frame.grid(row=0, column=0, sticky="nw", padx=(0,6))
        image_frame.grid_propagate(False)  # Keep requested size
        self.canvas = tk.Canvas(image_frame,
                                width=self.IMAGE_WIDTH,
                                height=self.IMAGE_HEIGHT,
                                bg="#222")
        self.canvas.pack(fill="both", expand=True)

        # Initialize image reference (will be loaded by _update_room_image)
        self._image_ref = None  # Keep reference to prevent garbage collection
        # Initial image will be loaded after welcome message

        # L3R Buttons area (right)
        buttons_frame = ttk.Frame(top_frame)
        buttons_frame.grid(row=0, column=1, sticky="ne")
        for i in range(10):
            buttons_frame.grid_rowconfigure(i, weight=0)
        buttons_frame.grid_columnconfigure(0, weight=1)

        # Load button images (keep references to prevent garbage collection)
        assets_dir = Path(__file__).parent / 'assets'
        # Load pre-resized 50x50 PNG images for better quality
        self._btn_help = tk.PhotoImage(file=str(assets_dir / 'help-50.png'))
        self._btn_up = tk.PhotoImage(file=str(assets_dir / 'up-arrow-50.png'))
        self._btn_down = tk.PhotoImage(file=str(assets_dir / 'down-arrow-50.png'))
        self._btn_left = tk.PhotoImage(file=str(assets_dir / 'left-arrow-50.png'))
        self._btn_right = tk.PhotoImage(file=str(assets_dir / 'right-arrow-50.png'))
        self._btn_quit = tk.PhotoImage(file=str(assets_dir / 'quit-50.png'))

        # Command buttons
        tk.Button(buttons_frame,
                  image=self._btn_help,
                  command=lambda: self._send_command("help"),
                  bd=0).grid(row=0, column=0, sticky="ew", pady=2)
        # Movement buttons (N,E,S,O)
        move_frame = ttk.LabelFrame(buttons_frame, text="Déplacements")
        move_frame.grid(row=1, column=0, sticky="ew", pady=4)
        tk.Button(move_frame,
                  image=self._btn_up,
                  command=lambda: self._send_command("go N"),
                  bd=0).grid(row=0, column=0, columnspan=2)
        tk.Button(move_frame,
                  image=self._btn_left,
                  command=lambda: self._send_command("go O"),
                  bd=0).grid(row=1, column=0)
        tk.Button(move_frame,
                  image=self._btn_right,
                  command=lambda: self._send_command("go E"),
                  bd=0).grid(row=1, column=1)
        tk.Button(move_frame,
                  image=self._btn_down,
                  command=lambda: self._send_command("go S"),
                  bd=0).grid(row=2, column=0, columnspan=2)

        # Quit button
        tk.Button(buttons_frame,
                  image=self._btn_quit,
                  command=lambda: self._send_command("quit"),
                  bd=0).grid(row=2, column=0, sticky="ew", pady=(8,2))

        # L2 Terminal output area (Text + Scrollbar)
        output_frame = ttk.Frame(self)
        output_frame.grid(row=1, column=0, sticky="nsew", padx=6, pady=3)
        output_frame.grid_rowconfigure(0, weight=1)
        output_frame.grid_columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(output_frame, orient="vertical")
        self.text_output = tk.Text(output_frame,
                                   wrap="word",
                                   yscrollcommand=scrollbar.set,
                                   state="disabled",
                                   bg="#111", fg="#eee")
        scrollbar.config(command=self.text_output.yview)
        self.text_output.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # L1 Entry area
        entry_frame = ttk.Frame(self)
        entry_frame.grid(row=2, column=0, sticky="ew", padx=6, pady=(3,6))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.entry_var)
        self.entry.grid(row=0, column=0, sticky="ew")
        self.entry.bind("<Return>", self._on_enter)
        self.entry.focus_set()


    # -------- Image update --------
    def _update_room_image(self):
        """Update the canvas image based on the current room."""
        if not self.game.player or not self.game.player.current_room:
            return

        room = self.game.player.current_room
        assets_dir = Path(__file__).parent / 'assets'

        # Use room-specific image if available, otherwise fallback
        if room.image:
            image_path = assets_dir / room.image
        else:
            image_path = assets_dir / 'scene.png'

        try:
            # Load new image
            self._image_ref = tk.PhotoImage(file=str(image_path))
            # Clear canvas and redraw image
            self.canvas.delete("all")
            self.canvas.create_image(
                self.IMAGE_WIDTH/2,
                self.IMAGE_HEIGHT/2,
                image=self._image_ref
            )
        except (FileNotFoundError, tk.TclError):
            # Fallback to text if image not found or cannot be loaded
            self.canvas.delete("all")
            self.canvas.create_text(
                self.IMAGE_WIDTH/2,
                self.IMAGE_HEIGHT/2,
                text=f"Image: {room.name}",
                fill="white",
                font=("Helvetica", 18)
            )


    # -------- Event handlers --------
    def _on_enter(self, _event=None):
        """Handle Enter key press in the entry field."""
        value = self.entry_var.get().strip()
        if value:
            self._send_command(value)
        self.entry_var.set("")


    def _send_command(self, command):
        if self.game.finished:
            return
        # Echo the command in output area
        print(f"> {command}\n")
        self.game.process_command(command)
        # Update room image after command (in case player moved)
        self._update_room_image()
        if self.game.finished:
            # Disable further input and schedule close (brief delay to show farewell)
            self.entry.configure(state="disabled")
            self.after(600, self._on_close)


    def _on_close(self):
        # Restore stdout and destroy window
        sys.stdout = self.original_stdout
        self.destroy()


def main():
    """Entry point.

    If '--cli' is passed as an argument, start the classic console version.
    Otherwise launch the Tkinter GUI.
    Fallback to CLI if GUI cannot be initialized (e.g., headless environment).
    """
    args = sys.argv[1:]
    if '--cli' in args:
        Game().play()
        return
    try:
        app = GameGUI()
        app.mainloop()
    except tk.TclError as e:
        # Fallback to CLI if GUI fails (e.g., no DISPLAY, Tkinter not available)
        print(f"GUI indisponible ({e}). Passage en mode console.")
        Game().play()


if __name__ == "__main__":
    main()
