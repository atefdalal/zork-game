"""Tests for player history and the back command."""

import pytest


@pytest.fixture
def game():
    from game import Game

    value = Game()
    value.setup(player_name="Alice")
    return value


def _available_exits(room):
    return {
        direction: destination
        for direction, destination in room.exits.items()
        if destination is not None
    }


def _first_two_step_path(starting_room):
    for first_direction, first_room in _available_exits(starting_room).items():
        for second_direction, second_room in _available_exits(first_room).items():
            if second_room is not starting_room:
                return first_direction, first_room, second_direction, second_room
    pytest.skip("The room graph has no two-step path to a different room")


def test_history_is_initialized_empty_and_excludes_starting_room(game):
    assert game.player.current_room in game.rooms
    assert game.player.history == []


def test_successful_move_records_previous_room(game, capsys):
    starting_room = game.player.current_room
    direction, destination = next(iter(_available_exits(starting_room).items()))

    assert game.player.move(direction) is True

    assert game.player.current_room is destination
    assert game.player.history == [starting_room]
    capsys.readouterr()


def test_failed_move_does_not_change_history(game, capsys):
    room_and_exit = next(
        (
            (room, direction)
            for room in game.rooms
            for direction, destination in room.exits.items()
            if destination is None
        ),
        None,
    )
    if room_and_exit is None:
        pytest.skip("The game graph has no explicitly blocked exit")

    room, direction = room_and_exit
    game.player.current_room = room

    assert game.player.move(direction) is False

    assert game.player.current_room is room
    assert game.player.history == []
    capsys.readouterr()


def test_get_history_describes_visited_rooms_in_order(game, capsys):
    starting_room = game.player.current_room
    first_direction, first_room, second_direction, second_room = _first_two_step_path(
        starting_room
    )

    game.player.move(first_direction)
    game.player.move(second_direction)
    capsys.readouterr()

    history = game.player.get_history()

    assert isinstance(history, str)
    assert starting_room.description in history
    assert first_room.description in history
    assert history.index(starting_room.description) < history.index(
        first_room.description
    )
    assert second_room is game.player.current_room


def test_history_command_is_registered_and_prints_history(game, capsys):
    starting_room = game.player.current_room
    direction = next(iter(_available_exits(starting_room)))

    assert "history" in game.commands
    assert game.commands["history"].number_of_parameters == 0

    game.process_command(f"go {direction}")
    capsys.readouterr()
    game.process_command("history")

    assert starting_room.description in capsys.readouterr().out


def test_back_returns_to_previous_room_and_consumes_history(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    direction, destination = next(iter(_available_exits(starting_room).items()))
    game.player.move(direction)
    capsys.readouterr()

    assert Actions.back(game, ["back"], 0) is True
    assert game.player.current_room is starting_room
    assert game.player.current_room is not destination
    assert game.player.history == []


def test_back_can_unwind_multiple_moves(game, capsys):
    from actions import Actions

    starting_room = game.player.current_room
    first_direction, first_room, second_direction, second_room = _first_two_step_path(
        starting_room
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
