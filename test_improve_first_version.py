"""Documentation checks for the first-version improvement exercise."""

import ast
from pathlib import Path
import re

import pytest


MODULE_CLASSES = (
    ("room.py", "Room"),
    ("player.py", "Player"),
)

SECTION_HEADINGS = {"attributes", "methods", "examples", "raises"}


def _read_class(module_name, class_name):
    source_path = Path(__file__).with_name(module_name)
    # Read the source and convert file or syntax failures into pytest failures.
    try:
        source = source_path.read_text(encoding="utf-8")
    except OSError as error:
        pytest.fail(f"Cannot read {module_name}: {error}")

    try:
        module = ast.parse(source, filename=str(source_path))
    except SyntaxError as error:
        pytest.fail(f"{module_name} has invalid Python syntax: {error}")

    # Search the parsed module for the requested class.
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

    # Inspect direct class assignments and annotated assignments.
    for node in class_node.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            attributes.add(node.target.id)
        elif isinstance(node, ast.Assign):
            attributes.update(
                target.id for target in node.targets if isinstance(target, ast.Name)
            )

    # Traverse nested class nodes to find attributes assigned to self.
    for node in ast.walk(class_node):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Store)
            and isinstance(node.value, ast.Name)
            and node.value.id == "self"
        ):
            attributes.add(node.attr)
    return attributes


def _section_text(docstring, section_name):
    lines = docstring.splitlines()

    # Find the heading that begins the requested documentation section.
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.strip().rstrip(":").casefold() == section_name
        ),
        None,
    )
    assert start is not None, (
        f"Class docstring must contain an {section_name} section"
    )

    # End extraction when another recognized section heading is encountered.
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].strip().rstrip(":").casefold() in SECTION_HEADINGS
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def _assert_names_listed(names, section, section_name, class_name):
    # Compare whole names and collect every documentation entry that is missing.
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

    # Use a pending-room stack to traverse the directed graph iteratively.
    pending = [start]
    while pending:
        room = pending.pop()
        # Skip rooms already processed to keep the traversal finite.
        if room in reached:
            continue
        reached.add(room)
        pending.extend(graph.get(room, ()))
    return reached


def _get_room_graph(rooms):
    # Build a directed graph while omitting exits that have no destination.
    return {
        room: {
            destination
            for destination in room.exits.values()
            if destination is not None
        }
        for room in rooms
    }


def test_game_has_a_pair_of_rooms_without_a_path_between_them():
    """Check that the game map contains two disconnected rooms."""
    from game import Game

    # Build the map graph from the room exits.
    game = Game()
    game.setup(player_name="Test")
    rooms = tuple(game.rooms)
    graph = _get_room_graph(rooms)

    # Compare every unordered room pair for absence of both direct exit directions.
    assert any(
        second not in graph[first]
        and first not in graph[second]
        for index, first in enumerate(rooms)
        for second in rooms[index + 1 :]
    ), "At least one pair of rooms must have no directed path between them"


def test_game_has_a_pair_of_rooms_connected_in_only_one_direction():
    """Check that the game map contains a one-way room connection."""
    from game import Game

    # Build the map graph from the room exits.
    game = Game()
    game.setup(player_name="Test")
    rooms = tuple(game.rooms)
    graph = _get_room_graph(rooms)

    # Compare every unordered room pair for exactly one direct exit direction.
    assert any(
        (second in graph[first]) != (first in graph[second])
        for index, first in enumerate(rooms)
        for second in rooms[index + 1 :]
    ), "At least one pair of rooms must have a connection in only one direction"


def test_empty_command_produces_no_output(capsys):
    """Check that submitting an empty command produces no output."""
    from game import Game

    # Initialize the game, discard setup output, and submit the empty command.
    game = Game()
    game.setup(player_name="Test")
    capsys.readouterr()

    game.process_command("")

    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(("module_name", "class_name"), MODULE_CLASSES)
def test_class_and_methods_have_conventional_docstrings(module_name, class_name):
    """Check class and method docstrings against the documentation convention."""

    # Load the class AST and extract its conventional docstring structure.
    class_node = _read_class(module_name, class_name)
    class_docstring = ast.get_docstring(class_node, clean=True)

    # Validate the required summary, spacing, and doctest structure.
    assert class_docstring, f"{class_name} must have a class docstring"
    lines = class_docstring.splitlines()
    assert lines[0].strip(), f"{class_name} docstring must start with a summary"
    assert len(lines) > 1 and not lines[1].strip(), (
        f"{class_name} docstring must have a blank line after its summary"
    )
    assert ">>>" in class_docstring, (
        f"{class_name} docstring must include a doctest example"
    )

    # Validate attribute documentation before collecting method documentation.
    attributes_section = _section_text(class_docstring, "attributes")
    _assert_names_listed(
        _class_attributes(class_node),
        attributes_section,
        "attributes",
        class_name,
    )

    # Select only method definitions declared directly by the class.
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

    # Collect methods whose AST nodes do not contain docstrings.
    missing_docstrings = [
        method.name
        for method in methods
        if not ast.get_docstring(method, clean=True)
    ]
    assert not missing_docstrings, (
        f"{class_name} methods must have docstrings: "
        f"{', '.join(missing_docstrings)}"
    )
