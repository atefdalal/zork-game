"""Define the Player class."""

class Player():
    """The Player class represents the player in the game.
    Un joueur possède un nom et un lieu actuel, et peut se déplacer d'un lieu à un autre.

    Attributs :
        name (str) : Le nom du joueur.
        current_room (Room) : Le lieu dans lequel se trouve actuellement le joueur.

    Méthodes :
        __init__(self, name) : Initialise un nouveau joueur.
        move(self, direction) : Déplace le joueur dans la direction indiquée.

    Exemples :
        >>> from room import Room
        >>> player = Player("Alice")
        >>> player.name
        'Alice'
        >>> room1 = Room("Room1", "une première pièce")
        >>> room2 = Room("Room2", "une deuxième pièce")
        >>> room1.exits["N"] = room2
        >>> player.current_room = room1
        >>> player.move("N")
        <BLANKLINE>
        Vous êtes dans une deuxième pièce
        <BLANKLINE>
        Sorties:
        <BLANKLINE>
        True
    """

    def __init__(self, name):
        """
        Initialize a new player.
        
        Args:
            name (str): The name of the player.
            
        Examples:
        
        >>> player = Player("Alice")
        >>> player.name
        'Alice'
        """
        self.name = name
        self.current_room = None
        self.history = []
      # Define the move method.


    def move(self, direction):
        """
        Move the player in the specified direction.
        
        Args:
            direction (str): The direction to move (N, E, S, O).
            
        Returns:
            bool: True if the move was successful, False otherwise.
            
        Examples:
        
        >>> from room import Room
        >>> player = Player("Dave")
        >>> room1 = Room("Room1", "in room 1")
        >>> room2 = Room("Room2", "in room 2")
        >>> room3 = Room("Room3", "in room 3")
        >>> room1.exits = {"N": room2, "E": None, "S": None, "O": None}
        >>> room2.exits = {"S": room1, "E": room3, "S": None, "O": None}
        >>> player.current_room = room1
        >>> player.move("N")
        <BLANKLINE>
        Vous êtes in room 2
        <BLANKLINE>
        Sorties: E
        <BLANKLINE>
        True
        >>> player.current_room.name
        'Room2'
        >>> player.move("E")
        <BLANKLINE>
        Vous êtes in room 3
        <BLANKLINE>
        Sorties:
        <BLANKLINE>
        True
        """
        # Get the next room from the exits dictionary of the current room.
        next_room = self.current_room.exits[direction]

        # If the next room is None, print an error message and return False.
        if next_room is None:
            print("\nAucune porte dans cette direction !\n")
            return False
        else:
            self.history.append(self.current_room)

        # Set the current room to the next room.
        self.current_room = next_room
        print(self.current_room.get_long_description())

        print(self.get_history())
        return True

    def get_history(self):
        msg = "Vous avez déja visité les pièces suivantes:\n"
        
        if len(self.history) == 0:   
            return "Vous n'avez pas encore visité de pièce.\n"

        for room in self.history:
            msg = msg + f"- {room.description}\n"
        return msg

    def back(self):
        if len(self.history) > 0:
            p = self.history.pop()
            self.current_room = p
            print(self.current_room.get_long_description())
            print(self.get_history())
            
            return True
        else:
            print("Pas possible de revenir en arrière")

            return False

        
    

