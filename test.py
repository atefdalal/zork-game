"""Tests for all commands available in the text adventure game."""

import pytest

@pytest.fixture
def game():
    from game import Game

    value = Game()
    value.setup(player_name="Alice")
    return value


def first_exit(room, *, destination_must_be=None, destination_must_not_be=None):
    """Return a direction and destination selected from the actual room map."""
    for direction, destination in room.exits.items():
        if destination is None:
            continue
        if destination_must_be is not None and destination is not destination_must_be:
            continue
        if destination_must_not_be is not None and destination is destination_must_not_be:
            continue
        return direction, destination
    pytest.fail(f"No matching exit found for room {room.name!r}")


def first_blocked_direction(room):
    """Return a direction that the map explicitly marks as unavailable."""
    for direction, destination in room.exits.items():
        if destination is None:
            return direction
    pytest.fail(f"Room {room.name!r} has no blocked exit")


def test_history_is_initialized_empty_and_excludes_starting_room(game):
    starting_room = game.player.current_room
    assert starting_room in game.rooms
    assert game.player.history == []


def test_successful_move_records_previous_room(game, capsys):
    starting_room = game.player.current_room
    direction, destination = first_exit(starting_room)

    assert game.player.move(direction) is True

    assert game.player.current_room is destination
    assert game.player.history == [starting_room]
    capsys.readouterr()


def test_failed_move_does_not_change_history(game, capsys):
    starting_room = game.player.current_room
    direction = first_blocked_direction(starting_room)

    assert game.player.move(direction) is False

    assert game.player.current_room is starting_room
    assert game.player.history == []
    capsys.readouterr()


def test_get_history_describes_visited_rooms_in_order(game, capsys):
    starting_room = game.player.current_room
    first_direction, first_room = first_exit(starting_room)
    second_direction, second_room = first_exit(
        first_room, destination_must_not_be=starting_room
    )

    game.player.move(first_direction)
    game.player.move(second_direction)
    capsys.readouterr()

    history = game.player.get_history()

    assert isinstance(history, str)
    assert starting_room.description in history
    assert first_room.description in history
    assert history.index(starting_room.description) < history.index(first_room.description)
    assert second_room is game.player.current_room


def test_history_command_is_registered_and_prints_history(game, capsys):
    starting_room = game.player.current_room
    direction, _ = first_exit(starting_room)

    assert "history" in game.commands
    assert game.commands["history"].number_of_parameters == 0

    game.process_command(f"go {direction}")
    capsys.readouterr()
    game.process_command("history")

    assert starting_room.description in capsys.readouterr().out


def test_back_returns_to_previous_room_and_consumes_history(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    direction, destination = first_exit(starting_room)
    game.player.move(direction)
    capsys.readouterr()

    assert Actions.back(game, ["back"], 0) is True
    assert game.player.current_room is starting_room
    assert game.player.current_room is not destination
    assert game.player.history == []


def test_back_can_unwind_multiple_moves(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    first_direction, first_room = first_exit(starting_room)
    second_direction, second_room = first_exit(
        first_room, destination_must_not_be=starting_room
    )
    game.player.move(first_direction)
    game.player.move(second_direction)
    capsys.readouterr()

    assert Actions.back(game, ["back"], 0) is True
    assert game.player.current_room is first_room
    assert Actions.back(game, ["back"], 0) is True
    assert game.player.current_room is starting_room
    assert game.player.current_room is not second_room
    assert game.player.history == []


def test_back_cannot_go_before_starting_room(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room

    assert Actions.back(game, ["back"], 0) is False
    assert game.player.current_room is starting_room
    assert "départ" in capsys.readouterr().out


def test_back_rejects_parameters_without_changing_state(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room

    assert Actions.back(game, ["back", "N"], 0) is False

    assert game.player.current_room is starting_room
    assert game.player.history == []
    assert "ne prend pas de paramètre" in capsys.readouterr().out


def test_all_commands_are_registered_with_expected_parameter_counts(game):
    expected_parameters = {
        "help": 0,
        "quit": 0,
        "go": 1,
        "back": 0,
        "history": 0,
        "check": 0,
        "look": 0,
        "take": 1,
        "drop": 1,
        "charge": 1,
        "fire": 1,
    }

    assert {
        name: command.number_of_parameters
        for name, command in game.commands.items()
    } == expected_parameters


def test_help_command_lists_every_available_command(game, capsys):
    game.process_command("help")

    output = capsys.readouterr().out
    assert "Voici les commandes disponibles:" in output
    for command in game.commands:
        assert f"- {command}" in output


def test_quit_command_finishes_game(game, capsys):
    game.process_command("quit")

    assert game.finished is True
    assert "Merci Alice d'avoir joué. Au revoir." in capsys.readouterr().out


def test_go_command_accepts_french_direction_names_and_updates_history(game, capsys):
    starting_room = game.player.current_room
    destination = starting_room.get_exit("N")

    game.process_command("go nord")

    assert game.player.current_room is destination
    assert game.player.history == [starting_room]
    assert destination.description in capsys.readouterr().out


def test_go_command_rejects_unavailable_direction_without_moving(game, capsys):
    starting_room = game.player.current_room

    game.process_command("go E")

    assert game.player.current_room is starting_room
    assert "Aucune porte dans cette direction !" in capsys.readouterr().out


def test_back_command_returns_to_previous_room(game, capsys):
    starting_room = game.player.current_room
    game.process_command("go N")
    capsys.readouterr()

    game.process_command("back")

    assert game.player.current_room is starting_room
    assert game.player.history == []
    assert starting_room.description in capsys.readouterr().out


def test_history_command_displays_previous_rooms(game, capsys):
    starting_room = game.player.current_room
    game.process_command("go N")
    capsys.readouterr()

    game.process_command("history")

    assert starting_room.description in capsys.readouterr().out


def test_check_command_displays_empty_and_populated_inventory(game, capsys):
    from item import Item

    game.process_command("check")
    assert "Votre inventaire est vide." in capsys.readouterr().out

    game.player.inventory["sword"] = Item("sword", "une épée", 2)
    game.process_command("check")

    output = capsys.readouterr().out
    assert "sword : une épée (2 kg)" in output


def test_look_command_displays_current_room_inventory(game, capsys):
    game.process_command("look")
    assert "beamer : un téléporteur magique à usage unique (1 kg)" in capsys.readouterr().out

    forest = next(room for room in game.rooms if room.name == "Forest")
    game.player.current_room = forest
    game.process_command("look")

    assert "Il n'y a rien ici." in capsys.readouterr().out


def test_take_command_moves_item_to_player_inventory(game, capsys):
    room = game.player.current_room

    game.process_command("take beamer")

    assert "beamer" not in room.inventory
    assert game.player.inventory["beamer"].name == "beamer"
    assert "Vous avez pris l'objet 'beamer'." in capsys.readouterr().out


def test_take_command_rejects_missing_and_overweight_items(game, capsys):
    from item import Item

    game.process_command("take sword")
    assert "ne se trouve pas" in capsys.readouterr().out

    room = game.player.current_room
    heavy_item = Item("anvil", "une enclume", game.player.max_weight + 1)
    room.inventory["anvil"] = heavy_item
    game.process_command("take anvil")

    assert room.inventory["anvil"] is heavy_item
    assert "poids maximum" in capsys.readouterr().out


def test_drop_command_returns_item_to_room(game, capsys):
    beamer = game.player.current_room.inventory.pop("beamer")
    game.player.inventory["beamer"] = beamer

    game.process_command("drop beamer")

    assert "beamer" not in game.player.inventory
    assert game.player.current_room.inventory["beamer"] is beamer
    assert "Vous avez déposé l'objet 'beamer'." in capsys.readouterr().out


def test_drop_command_rejects_item_not_in_inventory(game, capsys):
    game.process_command("drop sword")

    assert "ne se trouve pas dans votre inventaire" in capsys.readouterr().out


def test_charge_and_fire_commands_teleport_and_consume_beamer_charge(game, capsys):
    starting_room = game.player.current_room
    game.process_command("take beamer")
    capsys.readouterr()

    game.process_command("charge beamer")
    assert "chargé" in capsys.readouterr().out
    beamer = game.player.inventory["beamer"]
    assert beamer.charged_room is starting_room

    game.process_command("go N")
    capsys.readouterr()
    fire_origin = game.player.current_room
    game.process_command("fire beamer")

    assert game.player.current_room is starting_room
    assert game.player.history[-1] is fire_origin
    assert beamer.charged_room is None
    output = capsys.readouterr().out
    assert "Le beamer s'est déchargé." in output


@pytest.mark.parametrize(
    ("command", "expected_message"),
    [
        ("charge beamer", "ne possédez pas de beamer"),
        ("fire beamer", "ne possédez pas de beamer"),
    ],
)
def test_beamer_commands_require_the_item(game, capsys, command, expected_message):
    game.process_command(command)

    assert expected_message in capsys.readouterr().out


def test_fire_command_rejects_an_uncharged_beamer(game, capsys):
    beamer = game.player.current_room.inventory.pop("beamer")
    game.player.inventory["beamer"] = beamer

    game.process_command("fire beamer")

    assert "n'est pas chargé" in capsys.readouterr().out
    assert game.player.current_room.name == "Swamp"
    assert game.player.history == []


@pytest.mark.parametrize(
    ("command", "expected_parameters", "entered"),
    [
        ("help", 0, "help extra"),
        ("quit", 0, "quit extra"),
        ("back", 0, "back extra"),
        ("history", 0, "history extra"),
        ("check", 0, "check extra"),
        ("look", 0, "look extra"),
        ("go", 1, "go"),
        ("go", 1, "go N E"),
        ("take", 1, "take"),
        ("take", 1, "take beamer extra"),
        ("drop", 1, "drop"),
        ("drop", 1, "drop beamer extra"),
        ("charge", 1, "charge"),
        ("charge", 1, "charge beamer extra"),
        ("fire", 1, "fire"),
        ("fire", 1, "fire beamer extra"),
    ],
)
def test_commands_reject_incorrect_parameter_counts(
    game, capsys, command, expected_parameters, entered
):
    game.process_command(entered)

    output = capsys.readouterr().out
    if expected_parameters == 0:
        assert f"La commande '{command}' ne prend pas de paramètre." in output
    else:
        assert f"La commande '{command}' prend 1 seul paramètre." in output
    assert game.finished is False


def test_unknown_and_empty_commands(game, capsys):
    current_room = game.player.current_room

    game.process_command("")
    game.process_command("   ")
    assert capsys.readouterr().out == ""

    game.process_command("dance")

    assert "Commande 'dance' non reconnue." in capsys.readouterr().out
    assert game.player.current_room is current_room
