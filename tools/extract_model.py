
from pathlib import Path
import ast

SOURCE = Path("reference/robot_arm_teleop.py")
DESTINATION = Path("robot/model.py")

# Constants required by the original robot model.
MODEL_GLOBALS = {
    "MM",
    "RAD",
    "A0",
    "A2",
    "A3",
    "GRIPPER_OFFSET",
    "LIMITS",
    "HOME",
    "GEAR",
    "T",
    "CUBE",
    "GRIP_OPEN",
    "GRIP_CLOSE",
    "TABLE_HX",
    "TABLE_HY",
    "CUBE_START",
    "BIN_POS",
    "BIN_HALF",
    "BIN_WALL",
    "BIN_H",
    "BIN_FLOOR",
    "START_TCP",
    "DARK",
    "GREEN",
    "METAL",
    "BLUE_BIN",
    "RED_CUBE",
    "JNAMES",
}

# Functions needed to generate the original MJCF.
MODEL_FUNCTIONS = {
    "frustum",
    "_f",
    "_rgb",
    "build_xml",
}


def assigned_names(node):
    """Return names assigned by an AST assignment node."""

    targets = (
        node.targets
        if isinstance(node, ast.Assign)
        else [node.target]
    )

    names = set()

    for target in targets:
        for child in ast.walk(target):
            if isinstance(child, ast.Name):
                names.add(child.id)

    return names


def extract_model():

    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Original source not found: {SOURCE}"
        )

    source_code = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source_code)

    selected_nodes = []

    for node in tree.body:

        # Extract required constants.
        if isinstance(node, (ast.Assign, ast.AnnAssign)):

            if assigned_names(node) & MODEL_GLOBALS:
                selected_nodes.append(node)

        # Extract model-related functions.
        elif isinstance(node, ast.FunctionDef):

            if node.name in MODEL_FUNCTIONS:
                selected_nodes.append(node)

    # Build an independent Python module.
    module = ast.Module(
        body=[
            ast.Import(
                names=[ast.alias(name="math")]
            ),
            ast.Import(
                names=[ast.alias(name="numpy", asname="np")]
            ),
            *selected_nodes,
        ],
        type_ignores=[],
    )

    ast.fix_missing_locations(module)

    generated_code = ast.unparse(module)

    DESTINATION.write_text(
        generated_code + "\n",
        encoding="utf-8"
    )

    print("Robot model extracted successfully!")
    print(f"Output: {DESTINATION}")


if __name__ == "__main__":
    extract_model()
