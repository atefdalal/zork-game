"""Define the Player class."""


class Player():
    """Un joueur possède un nom et un lieu actuel, et peut se déplacer d'un lieu à un autre.

    Attributes:
        name (str): Le nom du joueur.
        current_room (Room): Le lieu dans lequel se trouve actuellement le joueur.
        history (list): L'historique des lieux visités par le joueur.
        inventory (dict): Les objets que le joueur porte (nom -> Item).

    Methods:
        __init__(self, name): Initialise un nouveau joueur.
        move(self, direction): Déplace le joueur dans la direction indiquée.
        get_history(self): Retourne l'historique des pièces visitées.
        back(self): Ramène le joueur dans la pièce précédente.
        get_inventory(self): Retourne la liste des objets du joueur.

    Examples:
        >>> from room import Room
        >>> player = Player("Alice")
        >>> player.name
        'Alice'
        >>> room1 = Room("Room1", "une première pièce")
        >>> room2 = Room("Room2", "une deuxième pièce")
        >>> room1.exits["N"] = room2
        >>> player.current_room = room1
        >>> player.move("N") # doctest: +ELLIPSIS
        <BLANKLINE>
        Vous êtes dans une deuxième pièce
        ...
        True
    """

    def __init__(self, name):
        """Initialize a new player.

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
        self.inventory = {}

    def move(self, direction):
        """Move the player in the specified direction.

        Args:
            direction (str): The direction to move (N, E, S, O, U, D).

        Returns:
            bool: True if the move was successful, False otherwise.

        Examples:
            >>> from room import Room
            >>> player = Player("Dave")
            >>> room1 = Room("Room1", "la pièce 1")
            >>> room2 = Room("Room2", "la pièce 2")
            >>> room3 = Room("Room3", "la pièce 3")
            >>> room1.exits = {"N": room2, "E": None, "S": None, "O": None}
            >>> room2.exits = {"S": room1, "E": room3, "O": None}
            >>> player.current_room = room1
            >>> player.move("N") # doctest: +ELLIPSIS
            <BLANKLINE>
            Vous êtes dans la pièce 2
            ...
            True
            >>> player.current_room.name
            'Room2'
            >>> player.move("E") # doctest: +ELLIPSIS
            <BLANKLINE>
            Vous êtes dans la pièce 3
            ...
            True
        """
        # Get the next room from the exits dictionary of the current room.
        next_room = self.current_room.get_exit(direction)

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
        """Return a formatted string listing the previously visited rooms.

        Returns:
            str: The history of visited rooms.

        Examples:
            >>> from room import Room
            >>> player = Player("Alice")
            >>> "pas encore visité" in player.get_history()
            True
            >>> room1 = Room("Hall", "un grand hall")
            >>> player.history.append(room1)
            >>> "un grand hall" in player.get_history()
            True
        """
        msg = "Vous avez déja visité les pièces suivantes:\n"

        if len(self.history) == 0:
            return "Vous n'avez pas encore visité de pièce.\n"

        for room in self.history:
            msg = msg + f"- {room.description}\n"
        return msg

    def back(self):
        """Move the player back to the previous room in history.

        Returns:
            bool: True if moving back succeeded, False otherwise.

        Examples:
            >>> from room import Room
            >>> player = Player("Alice")
            >>> room1 = Room("Hall", "un grand hall")
            >>> room2 = Room("Cuisine", "une cuisine")
            >>> player.current_room = room2
            >>> player.history.append(room1)
            >>> player.back() # doctest: +ELLIPSIS
            <BLANKLINE>
            Vous êtes dans un grand hall
            ...
            True
            >>> player.current_room == room1
            True
        """
        if len(self.history) > 0:
            p = self.history.pop()
            self.current_room = p
            print(self.current_room.get_long_description())
            print(self.get_history())

            return True
        else:
            print("Pas possible de revenir en arrière")

            return False

    def get_inventory(self):
        """Return the list of the items carried by the player.

        >>> from item import Item
        >>> player = Player("Alice")
        >>> print(player.get_inventory())
        Votre inventaire est vide.
        >>> player.inventory["trousse"] = Item("trousse", "une trousse de soins", 1)
        >>> print(player.get_inventory())
        Vous disposez des items suivants :
            - trousse : une trousse de soins (1 kg)
        """
        if len(self.inventory) == 0:
            return "Votre inventaire est vide."

        msg = "Vous disposez des items suivants :"
        for item in self.inventory.values():
            msg = msg + f"\n    - {item}"
        return msg
