"""Define the Item class."""


class Item:
    """Un objet que le joueur peut trouver, prendre et poser.

    Attributes:
        name (str): Le nom de l'objet (utilisé dans les commandes).
        description (str): La description de l'objet.
        weight (int): Le poids de l'objet en kg.

    Methods:
        __init__(self, name, description, weight): Crée un objet.
        __str__(self): Retourne le texte qui décrit l'objet.

    Examples:
        >>> lamp = Item("lampe", "une lampe torche qui marche encore", 2)
        >>> lamp.name
        'lampe'
        >>> print(lamp)
        lampe : une lampe torche qui marche encore (2 kg)
    """

    def __init__(self, name, description, weight):
        """Create an item with a name, a description and a weight.

        >>> item = Item("carte", "une carte d'accès", 1)
        >>> item.weight
        1
        """
        self.name = name
        self.description = description
        self.weight = weight

    def __str__(self):
        """Return the item as a string.

        >>> str(Item("journal", "le journal du chercheur", 1))
        'journal : le journal du chercheur (1 kg)'
        """
        return f"{self.name} : {self.description} ({self.weight} kg)"
