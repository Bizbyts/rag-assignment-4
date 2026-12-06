from flask import Flask, render_template, request, jsonify
from rag import answer_question

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json(silent=True) or {}

        question = data.get("question", "").strip()

        if not question:
            return jsonify({
                "error": "Please enter a question."
            }), 400

        result = answer_question(question)

        return jsonify({
            "answer": result["answer"],
            "sources": result["sources"]
        })

    except Exception as e:
        print("Error:", str(e))

        return jsonify({
            "error": "Something went wrong while processing your question."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
