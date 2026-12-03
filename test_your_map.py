"""Tests for the structure of the game's room map."""

import pytest


@pytest.fixture
def game():
    from game import Game

    value = Game()
    value.setup(player_name="Test")
    return value


@pytest.fixture
def rooms(game):
    return tuple(game.rooms)


def _connections(room):
    return {
        direction: destination
        for direction, destination in room.exits.items()
        if destination is not None
    }


def _find_route(rooms, start, target):
    pending = [(start, [])]
    visited = {start}
    while pending:
        room, route = pending.pop(0)
        if room is target:
            return route
        for direction, destination in _connections(room).items():
            if destination not in visited and destination in rooms:
                visited.add(destination)
                pending.append((destination, route + [(direction, destination)]))
    return None


def _find_two_routes(rooms, start, target):
    routes = []

    def search(room, route, visited):
        if len(routes) == 2:
            return
        if room is target:
            routes.append(route)
            return
        for direction, destination in _connections(room).items():
            if destination in rooms and destination not in visited:
                search(
                    destination,
                    route + [(direction, destination)],
                    visited | {destination},
                )

    search(start, [], {start})
    return routes


def test_map_has_at_least_one_place(rooms):
    assert rooms, "The map must contain at least one place"


def test_game_directions_is_a_set(game):
    assert hasattr(game, "directions"), "Game must define a directions attribute"
    assert isinstance(game.directions, set), "Game.directions must be a set"


def test_go_rejects_a_direction_not_in_game_directions(game):
    from actions import Actions

    invalid_direction = "__invalid_direction__"
    assert invalid_direction not in game.directions
    starting_room = game.player.current_room

    result = Actions.go(game, ["go", invalid_direction], 1)

    assert result is False
    assert game.player.current_room is starting_room


@pytest.mark.parametrize(
    ("direction", "aliases"),
    (
        ("N", ("N", "NORD", "Nord", "nord")),
        ("E", ("E", "EST", "Est", "est")),
        ("S", ("S", "SUD", "Sud", "sud")),
        ("O", ("O", "OUEST", "Ouest", "ouest")),
    ),
)
def test_go_accepts_direction_name_variants(game, direction, aliases):
    starting_room = next(
        (
            room
            for room in game.rooms
            if room.exits.get(direction) is not None
        ),
        None,
    )
    assert starting_room is not None, (
        f"The map must have at least one usable {direction!r} exit "
        "to test its direction aliases"
    )
    destination = starting_room.exits[direction]

    for alias in aliases:
        game.player.current_room = starting_room
        game.process_command(f"go {alias}")
        assert game.player.current_room is destination, (
            f"Direction {alias!r} should move the player from "
            f"{starting_room.name!r} to {destination.name!r}"
        )


def test_every_connection_leads_to_an_existing_place(rooms):
    for room in rooms:
        for destination in _connections(room).values():
            assert destination in rooms, (
                f"Connection from {room.name!r} leads to a place outside the map"
            )


def test_map_has_no_duplicate_connections(rooms):
    for room in rooms:
        connections = tuple(_connections(room).values())
        assert len(connections) == len({id(destination) for destination in connections}), (
            f"Place {room.name!r} has duplicate connections"
        )


def test_no_place_connects_to_itself(rooms):
    for room in rooms:
        assert all(
            destination is not room for destination in _connections(room).values()
        ), f"Place {room.name!r} must not connect to itself"


def test_each_place_has_between_one_and_six_connections(rooms):
    for room in rooms:
        connection_count = len(_connections(room))
        assert 1 <= connection_count <= 6, (
            f"Place {room.name!r} has {connection_count} connections; "
            "expected between 1 and 6"
        )


@pytest.mark.parametrize("direction", ("up", "down"))
def test_map_has_vertical_connection(rooms, direction):
    assert any(
        exit_direction.casefold() == direction
        for room in rooms
        for exit_direction in _connections(room)
    ), f"The map must have at least one {direction!r} connection"


def test_all_places_are_accessible_from_the_starting_place(game, rooms):
    start = game.player.current_room
    reachable = {start}
    pending = [start]

    while pending:
        room = pending.pop()
        for destination in _connections(room).values():
            if destination in rooms and destination not in reachable:
                reachable.add(destination)
                pending.append(destination)

    inaccessible = [room.name for room in rooms if room not in reachable]
    assert not inaccessible, (
        "Places must be accessible from the starting place; "
        f"unreachable: {', '.join(inaccessible)}"
    )


def test_some_place_is_accessible_by_multiple_routes(game, rooms):
    start = game.player.current_room
    assert any(
        len(_find_two_routes(rooms, start, target)) == 2
        for target in rooms
        if target is not start
    ), "At least one place must be reachable by two distinct routes"


def test_intermediate_places_do_not_block_the_player(game, rooms):
    start = game.player.current_room
    routes = [
        _find_route(rooms, start, target)
        for target in rooms
        if target is not start
    ]
    routes_with_intermediates = [
        route for route in routes if route is not None and len(route) >= 2
    ]
    assert routes_with_intermediates, (
        "The map must have a route through at least one intermediate place"
    )

    for route in routes_with_intermediates:
        game.player.current_room = start
        for direction, destination in route:
            game.process_command(f"go {direction}")
            assert game.player.current_room is destination, (
                f"Moving {direction!r} should reach {destination.name!r}; "
                "an intermediate place blocked the route"
            )
