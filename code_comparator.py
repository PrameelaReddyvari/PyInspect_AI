
import ast

from quality_scorer import calculate_quality_score
from complexity_analyzer import analyze_complexity


def compare_code(code1, code2):

    try:
        tree1 = ast.parse(code1)
        tree2 = ast.parse(code2)

        quality1 = calculate_quality_score(code1)
        quality2 = calculate_quality_score(code2)

        complexity1 = analyze_complexity(code1)
        complexity2 = analyze_complexity(code2)

        if not complexity1.get("success"):
            return {
                "success": False,
                "error": "Could not analyze the first code."
            }

        if not complexity2.get("success"):
            return {
                "success": False,
                "error": "Could not analyze the second code."
            }

        def get_code_metrics(tree, source):

            functions = sum(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                for node in ast.walk(tree)
            )

            loops = sum(
                isinstance(node, (ast.For, ast.While))
                for node in ast.walk(tree)
            )

            lines = len(source.splitlines())

            return {
                "lines": lines,
                "functions": functions,
                "loops": loops
            }

        metrics1 = get_code_metrics(tree1, code1)
        metrics2 = get_code_metrics(tree2, code2)

        def get_score(result):

            if isinstance(result, dict):
                for key in ("score", "quality_score", "total_score"):
                    if key in result:
                        try:
                            return float(result[key])
                        except (TypeError, ValueError):
                            pass

            return None

        score1 = get_score(quality1)
        score2 = get_score(quality2)

        if score1 is None or score2 is None:
            score_comparison = "Quality scores could not be compared."
            better_quality = "Not available"

        elif score1 > score2:
            score_comparison = "Code 1 has a higher quality score."
            better_quality = "Code 1"

        elif score2 > score1:
            score_comparison = "Code 2 has a higher quality score."
            better_quality = "Code 2"

        else:
            score_comparison = "Both codes have equal quality scores."
            better_quality = "Both are equal"

        return {
            "success": True,
            "code1": {
                **metrics1,
                "quality_score": score1,
                "time_complexity": complexity1["time_complexity"],
                "space_complexity": complexity1["space_complexity"]
            },
            "code2": {
                **metrics2,
                "quality_score": score2,
                "time_complexity": complexity2["time_complexity"],
                "space_complexity": complexity2["space_complexity"]
            },
            "comparison": {
                "quality": score_comparison,
                "better_quality": better_quality
            },
            "note": (
                "Complexity values are static estimates. "
                "A shorter program is not necessarily faster or better."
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
