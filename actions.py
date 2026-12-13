"""The actions module"""

# The actions module contains the functions that are called when a command is executed.
# Each function takes 3 parameters:
# - game: the game object
# - list_of_words: the list of words in the command
# - number_of_parameters: the number of parameters expected by the command
# The functions return True if the command was executed successfully, False otherwise.
# The functions print an error message if the number of parameters is incorrect.
# The error message is different depending on the number of parameters expected by the command.


# The error message is stored in the MSG0 and MSG1 variables and formatted
# with the command_word variable, and the first word in the command.
# The MSG0 variable is used when the command does not take any parameter.
MSG0 = "\nLa commande '{command_word}' ne prend pas de paramètre.\n"
# The MSG1 variable is used when the command takes 1 parameter.
MSG1 = "\nLa commande '{command_word}' prend 1 seul paramètre.\n"

class Actions:
    """
    The Actions class contains static methods that define the actions
    that can be performed in the game.
    """

    @staticmethod
    def go(game, list_of_words, number_of_parameters):
        """
        Move the player in the direction specified by the parameter.
        The parameter must be a direction (N, E, S, O, U, D).

        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:
        
        >>> from game import Game
        >>> game = Game()
        >>> game.setup("TestPlayer")
        >>> Actions.go(game, ["go", "N"], 1) # doctest: +ELLIPSIS
        <BLANKLINE>
        Vous êtes dans le campement des survivants, sous une aile de l'avion.
        <BLANKLINE>
        Sorties: N, S
        ...
        True
        >>> Actions.go(game, ["go", "H"], 1)
        <BLANKLINE>
        Direction 'H' non reconnue.
        <BLANKLINE>
        False
        >>> Actions.go(game, ["go", "sud"], 1) # doctest: +ELLIPSIS
        <BLANKLINE>
        Vous êtes sur une plage où l'avion s'est écrasé. Il y a des débris partout.
        ...
        True
        >>> Actions.go(game, ["go", "N", "E"], 1)
        <BLANKLINE>
        La commande 'go' prend 1 seul paramètre.
        <BLANKLINE>
        False
        >>> Actions.go(game, ["go"], 1)
        <BLANKLINE>
        La commande 'go' prend 1 seul paramètre.
        <BLANKLINE>
        False

        """

        player = game.player
        n = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False

        # Get the direction from the list of words.
        direction = list_of_words[1].upper()
        # If the player wrote the full word (ex: OUEST), keep only the letter
        if direction in game.direction_words:
            direction = game.direction_words[direction]
        # Check that the direction exists
        if direction not in game.directions:
            print(f"\nDirection '{list_of_words[1]}' non reconnue.\n")
            return False
        # Move the player in the direction specified by the parameter.
        return player.move(direction)


    @staticmethod
    def quit(game, list_of_words, number_of_parameters):
        """
        Quit the game.

        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:

        >>> from game import Game
        >>> game = Game()
        >>> game.setup("TestPlayer")
        >>> Actions.quit(game, ["quit"], 0)
        <BLANKLINE>
        Merci TestPlayer d'avoir joué. Au revoir.
        <BLANKLINE>
        True
        >>> Actions.quit(game, ["quit", "N"], 0)
        <BLANKLINE>
        La commande 'quit' ne prend pas de paramètre.
        <BLANKLINE>
        False
        >>> Actions.quit(game, ["quit", "N", "E"], 0)
        <BLANKLINE>
        La commande 'quit' ne prend pas de paramètre.
        <BLANKLINE>
        False

        """
        n = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        # Set the finished attribute of the game object to True.
        player = game.player
        msg = f"\nMerci {player.name} d'avoir joué. Au revoir.\n"
        print(msg)
        game.finished = True
        return True


    @staticmethod
    def help(game, list_of_words, number_of_parameters):
        """
        Print the list of available commands.
        
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:

        >>> from game import Game
        >>> game = Game()
        >>> game.setup("TestPlayer")
        >>> Actions.help(game, ["help"], 0) # doctest: +NORMALIZE_WHITESPACE
        <BLANKLINE>
        Voici les commandes disponibles:
            - help : afficher cette aide
            - quit : quitter le jeu
            - go <direction> : se déplacer (N, E, S, O, U, D)
            - history : voir l'historique des pièces visitées
            - back : revenir en arrière
            - look : regarder ce qu'il y a dans le lieu
            - take <objet> : prendre un objet
            - drop <objet> : poser un objet
            - check : voir son inventaire
        <BLANKLINE>
        True
        >>> Actions.help(game, ["help", "N"], 0)
        <BLANKLINE>
        La commande 'help' ne prend pas de paramètre.
        <BLANKLINE>
        False
        >>> Actions.help(game, ["help", "N", "E"], 0)
        <BLANKLINE>
        La commande 'help' ne prend pas de paramètre.
        <BLANKLINE>
        False
        """

        # If the number of parameters is incorrect, print an error message and return False.
        n = len(list_of_words)
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        # Print the list of available commands.
        print("\nVoici les commandes disponibles:")
        for command in game.commands.values():
            print("\t- " + str(command))
        print()
        return True

    @staticmethod
    def history(game, list_of_words, number_of_parameters):
        n = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        print(game.player.get_history())
        return True

    @staticmethod
    def back(game, list_of_words, number_of_parameters):
        n = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        return game.player.back()

    @staticmethod
    def look(game, list_of_words, number_of_parameters):
        "Show the room description and the items in the room."
        n = len(list_of_words)
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        room = game.player.current_room
        print(room.get_long_description())
        print(room.get_inventory())
        print()
        return True

    @staticmethod
    def take(game, list_of_words, number_of_parameters):
        "Take an item from the room and put it in the player inventory."
        n = len(list_of_words)
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False

        name = list_of_words[1].lower()
        player = game.player
        room = player.current_room

        # The item must be in the room
        if name not in room.inventory:
            print(f"\nL'objet '{name}' n'est pas dans la pièce.\n")
            return False

        # Move the item from the room to the player
        player.inventory[name] = room.inventory.pop(name)
        print(f"\nVous avez pris l'objet '{name}'.\n")
        return True

    @staticmethod
    def drop(game, list_of_words, number_of_parameters):
        'Take an item from the player inventory and put it in the room.'
        n = len(list_of_words)
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False

        name = list_of_words[1].lower()
        player = game.player
        room = player.current_room

        # The item must be in the player inventory
        if name not in player.inventory:
            print(f"\nL'objet '{name}' n'est pas dans l'inventaire.\n")
            return False

        # Move the item from the player to the room
        room.inventory[name] = player.inventory.pop(name)
        print(f"\nVous avez déposé l'objet '{name}'.\n")
        return True

    @staticmethod
    def check(game, list_of_words, number_of_parameters):
        "Show the items carried by the player."
        n = len(list_of_words)
        if n != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        print("\n" + game.player.get_inventory() + "\n")
        return True

