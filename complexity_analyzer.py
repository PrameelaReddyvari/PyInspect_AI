
import ast


def analyze_complexity(source_code):
    """
    Estimate time and auxiliary space complexity using Python AST.
    These are heuristic estimates, not guaranteed Big O bounds.
    """

    try:
        tree = ast.parse(source_code)

        loops = 0
        nested_loops = 0
        recursion = False
        function_names = set()

        # Attach parent references to AST nodes
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                child.parent = parent

        # Collect function names
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_names.add(node.name)

        # Count loops and nested loops
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)):
                loops += 1

                parent = getattr(node, "parent", None)

                while parent is not None:
                    if isinstance(parent, (ast.For, ast.While)):
                        nested_loops += 1
                        break

                    parent = getattr(parent, "parent", None)

        # Check for direct self-recursion
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                current_function = node.name

                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        if (
                            isinstance(child.func, ast.Name)
                            and child.func.id == current_function
                        ):
                            recursion = True

        # Estimate time complexity
        if nested_loops > 0:
            time_complexity = "O(n²) or higher (estimated)"
            explanation = (
                "Nested loops were detected. "
                "Execution time may increase with input size."
            )
        elif loops > 0:
            time_complexity = "O(n) (estimated)"
            explanation = (
                "A loop was detected. "
                "Execution time may grow with the input size."
            )
        else:
            time_complexity = "O(1) (estimated)"
            explanation = (
                "No loops were detected. "
                "The code appears to use a constant number of operations."
            )

        if recursion:
            time_complexity += " - recursion detected"
            explanation += (
                " A function calls itself, so recursion may affect "
                "execution time."
            )

        # Basic auxiliary space estimate
        if recursion:
            space_complexity = "Depends on recursion depth"
        else:
            space_complexity = (
                "O(1) auxiliary space (estimated); "
                "data structures may require additional space"
            )

        return {
            "success": True,
            "time_complexity": time_complexity,
            "space_complexity": space_complexity,
            "loops_detected": loops,
            "nested_loops": nested_loops,
            "recursion_detected": recursion,
            "explanation": explanation,
            "note": (
                "These are static heuristic estimates. "
                "Actual complexity depends on input size, operations, "
                "and data structures."
            )
        }

    except SyntaxError as error:
        return {
            "success": False,
            "error": f"Invalid Python syntax: {error}"
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
