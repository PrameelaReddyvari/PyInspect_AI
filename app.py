
from flask import Flask, request, jsonify, render_template, send_file

from code_checker import analyze_code
from ai_service import explain_code_issues
from execution_tracker import analyze_execution
from practice_generator import detect_concepts, generate_practice_questions
from quality_scorer import calculate_quality_score
from bug_predictor import predict_bugs
from complexity_analyzer import analyze_complexity
from code_comparator import compare_code
from flask import send_file
from report_generator import generate_pdf_report


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024


# ========================================
# COMMON CODE VALIDATION
# ========================================

def get_source_code():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None, jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    source_code = data.get("code", "")

    if not isinstance(source_code, str):
        return None, jsonify({
            "success": False,
            "message": "Code must be text."
        }), 400

    source_code = source_code.strip()

    if not source_code:
        return None, jsonify({
            "success": False,
            "message": "Please enter Python code."
        }), 400

    if len(source_code) > 50000:
        return None, jsonify({
            "success": False,
            "message": "Code exceeds the 50 KB limit."
        }), 413

    return source_code, None, None


# ========================================
# HOME PAGE
# ========================================

@app.route("/")
def home():
    return render_template("index.html")


# ========================================
# HEALTH CHECK
# ========================================

@app.route("/health")
def health():
    return jsonify({
        "success": True,
        "message": "PyInspect AI is running."
    })


# ========================================
# FEATURE 1: PYTHON CODE ANALYSIS
# ========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        result = analyze_code(source_code)

        return jsonify({
            "success": True,
            "analysis": result
        })

    except Exception:
        app.logger.exception("Code analysis failed")

        return jsonify({
            "success": False,
            "message": "Code analysis failed."
        }), 500


# ========================================
# FEATURE 2: AI CODE EXPLANATION
# ========================================

@app.route("/api/ai-explain", methods=["POST"])
def ai_explain():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        analysis_results = analyze_code(source_code)

        explanation = explain_code_issues(
            source_code,
            analysis_results
        )

        return jsonify({
            "success": True,
            "explanation": explanation
        })

    except Exception:
        app.logger.exception("AI explanation failed")

        return jsonify({
            "success": False,
            "message": "AI explanation failed. Check the terminal."
        }), 500


# ========================================
# FEATURE 3: CODE QUALITY SCORE
# ========================================

@app.route("/api/quality-score", methods=["POST"])
def quality_score():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        result = calculate_quality_score(source_code)

        return jsonify({
            "success": True,
            "quality": result
        })

    except Exception:
        app.logger.exception("Quality scoring failed")

        return jsonify({
            "success": False,
            "message": "Quality scoring failed. Check the terminal."
        }), 500


# ========================================
# FEATURE 4: VISUAL EXECUTION TRACKER
# ========================================

@app.route("/api/trace", methods=["POST"])
def trace():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        result = analyze_execution(source_code)

        if not isinstance(result, dict):
            return jsonify({
                "success": False,
                "message": "Invalid execution tracker response."
            }), 500

        return jsonify(result), 200 if result.get("success") else 422

    except Exception:
        app.logger.exception("Execution tracking failed")

        return jsonify({
            "success": False,
            "message": "Execution tracking failed. Check the terminal."
        }), 500


# ========================================
# FEATURE 5: AI PYTHON PRACTICE GENERATOR
# ========================================

@app.route("/api/practice", methods=["POST"])
def practice():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        detected = detect_concepts(source_code)

        if isinstance(detected, dict):
            concepts = detected.get("concepts", [])
        else:
            concepts = detected

        questions = generate_practice_questions(concepts)

        return jsonify({
            "success": True,
            "concepts": concepts,
            "questions": questions
        })

    except Exception:
        app.logger.exception("Practice generation failed")

        return jsonify({
            "success": False,
            "message": "Practice generation failed. Check the terminal."
        }), 500


# ========================================
# FEATURE 6: SMART BUG PREDICTOR
# ========================================

@app.route("/api/bug-predict", methods=["POST"])
def bug_predict():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        result = predict_bugs(source_code)

        if not isinstance(result, dict):
            return jsonify({
                "success": False,
                "message": "Invalid bug predictor response."
            }), 500

        if not result.get("success"):
            return jsonify(result), 422

        return jsonify(result)

    except Exception:
        app.logger.exception("Bug prediction failed")

        return jsonify({
            "success": False,
            "message": "Bug prediction failed. Check the terminal."
        }), 500


# ========================================
# FEATURE 7: CODE COMPLEXITY ANALYZER
# ========================================

@app.route("/api/complexity", methods=["POST"])
def analyze_code_complexity():

    source_code, error_response, status_code = get_source_code()

    if error_response:
        return error_response, status_code

    try:
        result = analyze_complexity(source_code)

        if not isinstance(result, dict):
            return jsonify({
                "success": False,
                "error": "Invalid complexity analyzer response."
            }), 500

        if not result.get("success"):
            return jsonify(result), 422

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Complexity analysis failed")

        return jsonify({
            "success": False,
            "error": "Complexity analysis failed. Check the Flask terminal."
        }), 500


# ========================================
# FEATURE 8: CODE COMPARISON TOOL
# ========================================

@app.route("/api/compare", methods=["POST"])
def compare():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Invalid request."
            }), 400

        code1 = data.get("code1", "")
        code2 = data.get("code2", "")

        if not isinstance(code1, str) or not isinstance(code2, str):
            return jsonify({
                "success": False,
                "error": "Both code inputs must be text."
            }), 400

        code1 = code1.strip()
        code2 = code2.strip()

        if not code1 or not code2:
            return jsonify({
                "success": False,
                "error": "Please enter both Python programs."
            }), 400

        if len(code1) + len(code2) > 50000:
            return jsonify({
                "success": False,
                "error": "Combined code exceeds the 50 KB limit."
            }), 413

        result = compare_code(code1, code2)

        if not isinstance(result, dict):
            return jsonify({
                "success": False,
                "error": "Invalid code comparison response."
            }), 500

        if not result.get("success"):
            return jsonify(result), 422

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Code comparison failed")

        return jsonify({
            "success": False,
            "error": "Code comparison failed. Check the Flask terminal."
        }), 500

# ========================================
# FEATURE 9: DOWNLOAD ANALYSIS REPORT
# ========================================

@app.route("/api/download-report", methods=["POST"])
def download_report():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Invalid request."
            }), 400

        source_code = data.get("code", "")

        if not isinstance(source_code, str) or not source_code.strip():
            return jsonify({
                "success": False,
                "error": "Please enter Python code first."
            }), 400

        source_code = source_code.strip()

        if len(source_code) > 50000:
            return jsonify({
                "success": False,
                "error": "Code exceeds the 50 KB limit."
            }), 413

        analysis_results = analyze_code(source_code)
        quality_results = calculate_quality_score(source_code)
        complexity_results = analyze_complexity(source_code)
        bug_results = predict_bugs(source_code)

        pdf_buffer = generate_pdf_report(
            source_code,
            analysis_results,
            quality_results,
            complexity_results,
            bug_results
        )

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="PyInspect_AI_Analysis_Report.pdf"
        )

    except Exception:
        app.logger.exception("PDF report generation failed")

        return jsonify({
            "success": False,
            "error": "Could not generate the PDF report. Check the Flask terminal."
        }), 500

# ========================================
# ERROR HANDLERS
# ========================================

@app.errorhandler(404)
def page_not_found(error):

    if request.path.startswith("/api/"):
        return jsonify({
            "success": False,
            "message": "API endpoint not found."
        }), 404

    return "Page not found.", 404


@app.errorhandler(413)
def request_too_large(error):

    return jsonify({
        "success": False,
        "message": "Request is too large. Maximum size is 50 KB."
    }), 413


# ========================================
# RUN APPLICATION
# ========================================

if __name__ == "__main__":
    app.run(debug=True)
