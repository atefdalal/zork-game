"""Documentation checks for the first-version improvement exercise."""

import ast
from pathlib import Path
import re

import pytest


MODULE_CLASSES = (
    ("room.py", "Room"),
    ("player.py", "Player"),
)

SECTION_HEADINGS = {
    "attributes": {"attributes", "attributs"},
    "methods": {"methods", "méthodes", "methodes"},
}
ALL_SECTION_HEADINGS = set().union(*SECTION_HEADINGS.values()) | {
    "examples",
    "exemples",
    "raises",
    "exceptions",
}


def _read_class(module_name, class_name):
    source_path = Path(__file__).with_name(module_name)
    try:
        source = source_path.read_text(encoding="utf-8")
    except OSError as error:
        pytest.fail(f"Cannot read {module_name}: {error}")

    try:
        module = ast.parse(source, filename=str(source_path))
    except SyntaxError as error:
        pytest.fail(f"{module_name} has invalid Python syntax: {error}")

    class_node = next(
        (
            node
            for node in module.body
            if isinstance(node, ast.ClassDef) and node.name == class_name
        ),
        None,
    )
    assert class_node is not None, f"{module_name} must define class {class_name}"
    return class_node


def _class_attributes(class_node):
    attributes = set()
    for node in class_node.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            attributes.add(node.target.id)
        elif isinstance(node, ast.Assign):
            attributes.update(
                target.id for target in node.targets if isinstance(target, ast.Name)
            )

    for node in ast.walk(class_node):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "self"
        ):
            attributes.add(node.attr)
    return attributes


def _section_text(docstring, section_name):
    lines = docstring.splitlines()
    heading_aliases = SECTION_HEADINGS[section_name]
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.strip().rstrip(":").casefold() in heading_aliases
        ),
        None,
    )
    assert start is not None, (
        f"Class docstring must contain an {section_name} section "
        f"({', '.join(sorted(heading_aliases))})"
    )

    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].strip().rstrip(":").casefold() in ALL_SECTION_HEADINGS
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def _assert_names_listed(names, section, section_name, class_name):
    missing = sorted(
        name
        for name in names
        if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", section) is None
    )
    assert not missing, (
        f"{class_name} docstring {section_name} section must list: "
        f"{', '.join(missing)}"
    )


def _reachable_rooms(graph, start):
    reached = set()
    pending = [start]
    while pending:
        room = pending.pop()
        if room in reached:
            continue
        reached.add(room)
        pending.extend(graph.get(room, ()))
    return reached


def _get_room_graph(rooms):
    return {
        room: {
            destination
            for destination in room.exits.values()
            if destination is not None
        }
        for room in rooms
    }


def test_game_has_a_pair_of_rooms_without_a_path_between_them():
    from game import Game

    game = Game()
    game.setup(player_name="Test")
    rooms = tuple(game.rooms)
    graph = _get_room_graph(rooms)

    assert any(
        second not in _reachable_rooms(graph, first)
        and first not in _reachable_rooms(graph, second)
        for index, first in enumerate(rooms)
        for second in rooms[index + 1 :]
    ), "At least one pair of rooms must have no directed path between them"


def test_game_has_a_pair_of_rooms_connected_in_only_one_direction():
    from game import Game

    game = Game()
    game.setup(player_name="Test")
    rooms = tuple(game.rooms)
    graph = _get_room_graph(rooms)

    assert any(
        second in _reachable_rooms(graph, first)
        and first not in _reachable_rooms(graph, second)
        for index, first in enumerate(rooms)
        for second in rooms[index + 1 :]
    ), "At least one pair of rooms must have a directed path in only one direction"


def test_empty_command_produces_no_output(capsys):
    from game import Game

    game = Game()
    game.setup(player_name="Test")
    capsys.readouterr()

    game.process_command("")

    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(("module_name", "class_name"), MODULE_CLASSES)
def test_class_and_methods_have_conventional_docstrings(module_name, class_name):
    class_node = _read_class(module_name, class_name)
    class_docstring = ast.get_docstring(class_node, clean=True)

    assert class_docstring, f"{class_name} must have a class docstring"
    lines = class_docstring.splitlines()
    assert lines[0].strip(), f"{class_name} docstring must start with a summary"
    assert len(lines) > 1 and not lines[1].strip(), (
        f"{class_name} docstring must have a blank line after its summary"
    )
    assert ">>>" in class_docstring, (
        f"{class_name} docstring must include a doctest example"
    )

    attributes_section = _section_text(class_docstring, "attributes")
    _assert_names_listed(
        _class_attributes(class_node),
        attributes_section,
        "attributes",
        class_name,
    )

    methods = [
        node
        for node in class_node.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    methods_section = _section_text(class_docstring, "methods")
    _assert_names_listed(
        (method.name for method in methods),
        methods_section,
        "methods",
        class_name,
    )

    missing_docstrings = [
        method.name
        for method in methods
        if not ast.get_docstring(method, clean=True)
    ]
    assert not missing_docstrings, (
        f"{class_name} methods must have docstrings: "
        f"{', '.join(missing_docstrings)}"
    )
