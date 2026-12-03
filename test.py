"""Tests for all commands available in the text adventure game."""

import pytest

@pytest.fixture
def game():
    from game import Game

    value = Game()
    value.setup(player_name="Alice")
    return value


def first_exit(
    room,
    graph=None,
    *,
    destination_must_be=None,
    destination_must_not_be=None,
):
    """Return a direction and destination selected from the actual room map."""
    exits = (graph if graph is not None else {room: room.exits}).get(room, {})
    for direction, destination in exits.items():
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


def get_all_rooms(game):
    """Return a list of all rooms in the game."""
    return list(game.rooms)


def get_all_items(game):
    """Return all items currently in rooms or in the player's inventory."""
    return [
        item
        for room in get_all_rooms(game)
        for item in room.inventory.values()
    ] + list(game.player.inventory.values())


def first_room_item(game):
    for room in get_all_rooms(game):
        if room.inventory:
            return room, next(iter(room.inventory.items()))
    if game.player.inventory:
        item_key, item = next(iter(game.player.inventory.items()))
        game.player.inventory.pop(item_key)
        game.player.current_room.inventory[item_key] = item
        return game.player.current_room, (item_key, item)
    pytest.fail("The game has no room containing an item")


def first_room_item_with_attribute(game, attribute):
    for room in get_all_rooms(game):
        for item_key, item in room.inventory.items():
            if hasattr(item, attribute):
                return room, item_key, item
    for item_key, item in game.player.inventory.items():
        if hasattr(item, attribute):
            room = game.player.current_room
            game.player.inventory.pop(item_key)
            room.inventory[item_key] = item
            return room, item_key, item
    pytest.fail(f"The game has no room item with a {attribute!r} attribute")


def first_two_step_path(graph, starting_room):
    for first_direction, first_room in graph[starting_room].items():
        for second_direction, second_room in graph[first_room].items():
            if second_room is not starting_room:
                return first_direction, first_room, second_direction, second_room
    pytest.skip("The room graph has no two-step path to a different room")


def get_all_commands(game):
    """Return a list of all commands in the game."""
    return list(game.commands.keys())


def get_game_graph(game):
    return {
        room: {
            direction: destination
            for direction, destination in room.exits.items()
            if destination is not None
        }
        for room in get_all_rooms(game)
    }


def test_game_graph_matches_available_room_exits(game):
    rooms = get_all_rooms(game)
    graph = get_game_graph(game)

    assert set(graph) == set(rooms)
    for room in rooms:
        assert graph[room] == {
            direction: destination
            for direction, destination in room.exits.items()
            if destination is not None
        }


def test_history_is_initialized_empty_and_excludes_starting_room(game):
    starting_room = game.player.current_room
    assert starting_room in get_all_rooms(game)
    assert game.player.history == []


def test_successful_move_records_previous_room(game, capsys):
    starting_room = game.player.current_room
    direction, destination = first_exit(starting_room, get_game_graph(game))

    assert game.player.move(direction) is True

    assert game.player.current_room is destination
    assert game.player.history == [starting_room]
    capsys.readouterr()


def test_failed_move_does_not_change_history(game, capsys):
    room = next(
        (
            room
            for room in get_all_rooms(game)
            if any(destination is None for destination in room.exits.values())
        ),
        None,
    )
    if room is None:
        pytest.skip("The game graph has no explicitly blocked exit")
    starting_room = room
    direction = first_blocked_direction(room)
    game.player.current_room = starting_room

    assert game.player.move(direction) is False

    assert game.player.current_room is starting_room
    assert game.player.history == []
    capsys.readouterr()


def test_get_history_describes_visited_rooms_in_order(game, capsys):
    starting_room = game.player.current_room
    graph = get_game_graph(game)
    first_direction, first_room, second_direction, second_room = first_two_step_path(
        graph, starting_room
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
    direction, _ = first_exit(starting_room, get_game_graph(game))

    assert "history" in get_all_commands(game)
    assert game.commands["history"].number_of_parameters == 0

    game.process_command(f"go {direction}")
    capsys.readouterr()
    game.process_command("history")

    assert starting_room.description in capsys.readouterr().out


def test_back_returns_to_previous_room_and_consumes_history(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    direction, destination = first_exit(starting_room, get_game_graph(game))
    game.player.move(direction)
    capsys.readouterr()

    assert Actions.back(game, ["back"], 0) is True
    assert game.player.current_room is starting_room
    assert game.player.current_room is not destination
    assert game.player.history == []


def test_back_can_unwind_multiple_moves(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    graph = get_game_graph(game)
    first_direction, first_room, second_direction, second_room = first_two_step_path(
        graph, starting_room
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

    assert Actions.back(game, ["back", "extra"], 0) is False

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

    assert set(get_all_commands(game)) == set(expected_parameters)
    assert {
        name: command.number_of_parameters
        for name, command in game.commands.items()
    } == expected_parameters


def test_help_command_lists_every_available_command(game, capsys):
    game.process_command("help")

    output = capsys.readouterr().out
    assert "Voici les commandes disponibles:" in output
    for command in get_all_commands(game):
        assert f"- {command}" in output


def test_quit_command_finishes_game(game, capsys):
    game.process_command("quit")

    assert game.finished is True
    assert f"Merci {game.player.name} d'avoir joué. Au revoir." in capsys.readouterr().out


def test_go_command_accepts_french_direction_names_and_updates_history(game, capsys):
    starting_room = game.player.current_room
    graph = get_game_graph(game)
    direction, destination = first_exit(starting_room, graph)

    game.process_command(f"go {direction}")

    assert game.player.current_room is destination
    assert game.player.history == [starting_room]
    assert destination.description in capsys.readouterr().out


def test_go_command_rejects_unavailable_direction_without_moving(game, capsys):
    starting_room = game.player.current_room
    graph = get_game_graph(game)
    invalid_direction = "__invalid_direction__"
    while any(invalid_direction in exits for exits in graph.values()):
        invalid_direction += "_"

    game.process_command(f"go {invalid_direction}")

    assert game.player.current_room is starting_room
    assert "Aucune porte dans cette direction !" in capsys.readouterr().out


def test_back_command_returns_to_previous_room(game, capsys):
    starting_room = game.player.current_room
    direction, _ = first_exit(starting_room, get_game_graph(game))
    game.process_command(f"go {direction}")
    capsys.readouterr()

    game.process_command("back")

    assert game.player.current_room is starting_room
    assert game.player.history == []
    assert starting_room.description in capsys.readouterr().out


def test_history_command_displays_previous_rooms(game, capsys):
    starting_room = game.player.current_room
    
    direction, _ = first_exit(starting_room, get_game_graph(game))
    game.process_command(f"go {direction}")
    capsys.readouterr()

    game.process_command("history")

    assert starting_room.description in capsys.readouterr().out


def test_check_command_displays_empty_and_populated_inventory(game, capsys):
    room, (item_key, item) = first_room_item(game)
    game.player.inventory.clear()
    game.process_command("check")
    assert "Votre inventaire est vide." in capsys.readouterr().out

    room.inventory.pop(item_key)
    game.player.inventory[item_key] = item
    game.process_command("check")

    output = capsys.readouterr().out
    assert item.name in output


def test_look_command_displays_current_room_inventory(game, capsys):
    room, (_, item) = first_room_item(game)
    game.player.current_room = room
    game.process_command("look")
    assert item.name in capsys.readouterr().out

    empty_rooms = [room for room in get_all_rooms(game) if not room.inventory]
    if empty_rooms:
        game.player.current_room = empty_rooms[0]
        game.process_command("look")

        assert "Il n'y a rien ici." in capsys.readouterr().out


def test_take_command_moves_item_to_player_inventory(game, capsys):
    room, (item_key, item) = first_room_item(game)
    game.player.inventory.clear()
    game.player.current_room = room

    game.process_command(f"take {item_key}")

    assert item_key not in room.inventory
    assert game.player.inventory[item_key] is item
    assert item.name in capsys.readouterr().out


def test_take_command_rejects_missing_and_overweight_items(game, capsys):
    existing_names = {item.name for item in get_all_items(game)}
    missing_name = "__missing_item__"
    while missing_name in existing_names:
        missing_name += "_"
    game.process_command(f"take {missing_name}")
    assert "ne se trouve pas" in capsys.readouterr().out

    room, (item_key, item) = first_room_item(game)
    game.player.inventory.clear()
    game.player.current_room = room
    original_max_weight = game.player.max_weight
    game.player.max_weight = item.weight - 1
    try:
        game.process_command(f"take {item_key}")
        output = capsys.readouterr().out
    finally:
        game.player.max_weight = original_max_weight

    assert room.inventory[item_key] is item
    assert item_key not in game.player.inventory
    assert "poids maximum" in output


def test_drop_command_returns_item_to_room(game, capsys):
    room, (item_key, item) = first_room_item(game)
    game.player.inventory.clear()
    game.player.current_room = room
    room.inventory.pop(item_key)
    game.player.inventory[item_key] = item

    game.process_command(f"drop {item_key}")

    assert item_key not in game.player.inventory
    assert game.player.current_room.inventory[item_key] is item
    assert item.name in capsys.readouterr().out


def test_drop_command_rejects_item_not_in_inventory(game, capsys):
    game.player.inventory.clear()
    item_names = {item.name for item in get_all_items(game)}
    missing_name = "__missing_item__"
    while missing_name in item_names:
        missing_name += "_"
    game.player.inventory.clear()
    game.process_command(f"drop {missing_name}")

    assert "ne se trouve pas dans votre inventaire" in capsys.readouterr().out


def test_charge_and_fire_commands_teleport_and_consume_charge(game, capsys):
    room, item_key, chargeable_item = first_room_item_with_attribute(game, "charged_room")
    game.player.current_room = room
    starting_room = room
    game.process_command(f"take {item_key}")
    capsys.readouterr()

    game.process_command(f"charge {item_key}")
    assert "chargé" in capsys.readouterr().out
    assert chargeable_item.charged_room is starting_room

    direction, _ = first_exit(starting_room, get_game_graph(game))
    game.process_command(f"go {direction}")
    capsys.readouterr()
    fire_origin = game.player.current_room
    game.process_command(f"fire {item_key}")

    assert game.player.current_room is starting_room
    assert game.player.history[-1] is fire_origin
    assert chargeable_item.charged_room is None
    output = capsys.readouterr().out
    assert item_key in output
    assert "déchargé" in output


@pytest.mark.parametrize(
    ("command", "expected_message"),
    [
        ("charge __item__", "ne possédez pas"),
        ("fire __item__", "ne possédez pas"),
    ],
)
def test_charge_and_fire_commands_require_an_item(game, capsys, command, expected_message):
    game.player.inventory.clear()
    game.process_command(command)

    assert expected_message in capsys.readouterr().out


def test_fire_command_rejects_an_uncharged_item(game, capsys):
    room, item_key, chargeable_item = first_room_item_with_attribute(game, "charged_room")
    game.player.current_room = room
    chargeable_item.charged_room = None
    room.inventory.pop(item_key)
    game.player.inventory[item_key] = chargeable_item

    game.process_command(f"fire {item_key}")

    assert "n'est pas chargé" in capsys.readouterr().out
    assert game.player.current_room is room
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
        ("go", 1, "go direction extra"),
        ("take", 1, "take"),
        ("take", 1, "take item extra"),
        ("drop", 1, "drop"),
        ("drop", 1, "drop item extra"),
        ("charge", 1, "charge"),
        ("charge", 1, "charge item extra"),
        ("fire", 1, "fire"),
        ("fire", 1, "fire item extra"),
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
    unknown_command = "__unknown_command__"
    while unknown_command in get_all_commands(game):
        unknown_command += "_"

    game.process_command("")
    game.process_command("   ")
    assert capsys.readouterr().out == ""

    game.process_command(unknown_command)

    assert f"Commande '{unknown_command}' non reconnue." in capsys.readouterr().out
    assert game.player.current_room is current_room
