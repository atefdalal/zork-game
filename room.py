"""Define the Room class."""


class Room:
    """Chaque lieu possède un nom, une description, une image optionnelle et des sorties vers d'autres lieux.

    Attributes:
        name (str): Le nom du lieu.
        description (str): La description du lieu.
        image (str): Le nom du fichier image associé au lieu (optionnel).
        preposition (str): Le mot avant la description ('dans' ou 'sur').
        exits (dict): Dictionnaire associant les directions ('N', 'E', 'S', 'O', 'U', 'D') aux lieux voisins.
        inventory (dict): Les objets présents dans le lieu (nom -> Item).

    Methods:
        __init__(self, name, description, image=None, preposition="dans"): Initialise un lieu.
        get_exit(self, direction): Retourne le lieu dans la direction donnée s'il existe.
        get_exit_string(self): Retourne une chaîne de caractères listant les sorties disponibles.
        get_long_description(self): Retourne la description complète du lieu avec ses sorties.
        get_inventory(self): Retourne la liste des objets présents dans le lieu.

    Examples:
        >>> room1 = Room("Hall", "un grand hall")
        >>> room2 = Room("Kitchen", "une cuisine")
        >>> room1.exits["N"] = room2
        >>> room1.get_exit("N") == room2
        True
    """

    # Define the constructor.
    def __init__(self, name, description, image=None, preposition="dans"):
        """Initialize a Room with a name and description.

        >>> room = Room("Hall", "dans un grand hall")
        >>> room.name
        'Hall'
        >>> room.description
        'dans un grand hall'
        >>> room.exits
        {}
        >>> room.image is None
        True
        >>> room.preposition
        'dans'
        >>> room.inventory
        {}
        """
        self.name = name
        self.description = description
        self.image = image  # Path to image file (PNG/JPG) for this room
        self.preposition = preposition
        self.exits = {}
        self.inventory = {}

    # Define the get_exit method.
    def get_exit(self, direction):
        """Return the room in the given direction if it exists.

        >>> room1 = Room("Room1", "dans une pièce")
        >>> room2 = Room("Room2", "dans une autre pièce")
        >>> room1.exits["N"] = room2
        >>> room1.get_exit("N") == room2
        True
        >>> room1.get_exit("S") is None
        True
        """
        if direction in self.exits:
            return self.exits[direction]
        return None

    # Return a string describing the room's exits.
    def get_exit_string(self):
        """Return a string describing the room's exits.

        >>> room1 = Room("Room1", "dans une pièce")
        >>> room2 = Room("Room2", "dans une autre pièce")
        >>> room3 = Room("Room3", "dans une troisième pièce")
        >>> room1.exits["N"] = room2
        >>> room1.exits["E"] = room3
        >>> room1.get_exit_string() # doctest: +ELLIPSIS
        'Sorties: ...'
        """
        exit_string = "Sorties: "
        for _exit in self.exits:
            if self.exits.get(_exit) is not None:
                exit_string += _exit + ", "
        exit_string = exit_string.strip(", ")
        return exit_string

    # Return a long description of this room including exits.
    def get_long_description(self):
        """Return a long description of this room including exits.

        >>> room1 = Room("Hall", "un grand hall")
        >>> room2 = Room("Kitchen", "une cuisine")
        >>> room1.exits["N"] = room2
        >>> print(room1.get_long_description()) # doctest: +ELLIPSIS
        <BLANKLINE>
        Vous êtes dans un grand hall
        <BLANKLINE>
        Sorties: ...
        <BLANKLINE>
        >>> beach = Room("Plage", "une plage de sable gris", preposition="sur")
        >>> print(beach.get_long_description())
        <BLANKLINE>
        Vous êtes sur une plage de sable gris
        <BLANKLINE>
        Sorties:
        <BLANKLINE>
        """
        return f"\nVous êtes {self.preposition} {self.description}\n\n{self.get_exit_string()}\n"

    def get_inventory(self):
        """Return the list of the items in the room.

        >>> from item import Item
        >>> room = Room("Epave", "l'épave de l'avion.")
        >>> print(room.get_inventory())
        Il n'y a rien ici.
        >>> room.inventory["lampe"] = Item("lampe", "une lampe torche", 2)
        >>> print(room.get_inventory())
        La pièce contient :
            - lampe : une lampe torche (2 kg)
        """
        if len(self.inventory) == 0:
            return "Il n'y a rien ici."

        msg = "La pièce contient :"
        for item in self.inventory.values():
            msg = msg + f"\n    - {item}"
        return msg
