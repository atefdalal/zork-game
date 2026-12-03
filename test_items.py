"""Tests for item inventory and item-related commands."""

import pytest


@pytest.fixture
def game():
    from game import Game

    value = Game()
    value.setup(player_name="Alice")
    return value


def _all_items(game):
    return [
        item
        for room in game.rooms
        for item in room.inventory.values()
    ] + list(game.player.inventory.values())


def _first_room_item(game):
    for room in game.rooms:
        if room.inventory:
            return room, next(iter(room.inventory.items()))
    if game.player.inventory:
        item_key, item = next(iter(game.player.inventory.items()))
        game.player.inventory.pop(item_key)
        game.player.current_room.inventory[item_key] = item
        return game.player.current_room, (item_key, item)
    pytest.fail("The game has no item in a room or in the player's inventory")


def _first_room_item_with_attribute(game, attribute):
    for room in game.rooms:
        for item_key, item in room.inventory.items():
            if hasattr(item, attribute):
                return room, item_key, item
    for item_key, item in game.player.inventory.items():
        if hasattr(item, attribute):
            room = game.player.current_room
            game.player.inventory.pop(item_key)
            room.inventory[item_key] = item
            return room, item_key, item
    pytest.fail(f"The game has no item with a {attribute!r} attribute")


def _first_exit(room):
    for direction, destination in room.exits.items():
        if destination is not None:
            return direction, destination
    pytest.skip(f"Room {room.name!r} has no available exit")


def test_check_command_displays_empty_and_populated_inventory(game, capsys):
    room, (item_key, item) = _first_room_item(game)
    game.player.inventory.clear()
    game.process_command("check")
    assert "Votre inventaire est vide." in capsys.readouterr().out

    room.inventory.pop(item_key)
    game.player.inventory[item_key] = item
    game.process_command("check")

    assert item.name in capsys.readouterr().out


def test_look_command_displays_current_room_inventory(game, capsys):
    room, (_, item) = _first_room_item(game)
    game.player.current_room = room
    game.process_command("look")
    assert item.name in capsys.readouterr().out

    empty_rooms = [room for room in game.rooms if not room.inventory]
    if empty_rooms:
        game.player.current_room = empty_rooms[0]
        game.process_command("look")

        assert "Il n'y a rien ici." in capsys.readouterr().out


def test_take_command_moves_item_to_player_inventory(game, capsys):
    room, (item_key, item) = _first_room_item(game)
    game.player.inventory.clear()
    game.player.current_room = room

    game.process_command(f"take {item_key}")

    assert item_key not in room.inventory
    assert game.player.inventory[item_key] is item
    assert item.name in capsys.readouterr().out


def test_take_command_rejects_missing_and_overweight_items(game, capsys):
    existing_names = {item.name for item in _all_items(game)}
    missing_name = "__missing_item__"
    while missing_name in existing_names:
        missing_name += "_"
    game.process_command(f"take {missing_name}")
    assert "ne se trouve pas" in capsys.readouterr().out

    room, (item_key, item) = _first_room_item(game)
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
    room, (item_key, item) = _first_room_item(game)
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
    item_names = {item.name for item in _all_items(game)}
    missing_name = "__missing_item__"
    while missing_name in item_names:
        missing_name += "_"
    game.process_command(f"drop {missing_name}")

    assert "ne se trouve pas dans votre inventaire" in capsys.readouterr().out


def test_charge_and_fire_commands_teleport_and_consume_charge(game, capsys):
    room, item_key, chargeable_item = _first_room_item_with_attribute(
        game, "charged_room"
    )
    game.player.current_room = room
    starting_room = room
    game.process_command(f"take {item_key}")
    capsys.readouterr()

    game.process_command(f"charge {item_key}")
    assert "chargé" in capsys.readouterr().out
    assert chargeable_item.charged_room is starting_room

    direction, _ = _first_exit(starting_room)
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
def test_charge_and_fire_commands_require_an_item(
    game, capsys, command, expected_message
):
    game.player.inventory.clear()
    game.process_command(command)

    assert expected_message in capsys.readouterr().out


def test_fire_command_rejects_an_uncharged_item(game, capsys):
    room, item_key, chargeable_item = _first_room_item_with_attribute(
        game, "charged_room"
    )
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
def test_item_commands_reject_incorrect_parameter_counts(
    game, capsys, command, expected_parameters, entered
):
    game.process_command(entered)

    output = capsys.readouterr().out
    assert f"La commande '{command}' prend 1 seul paramètre." in output
    assert game.finished is False
