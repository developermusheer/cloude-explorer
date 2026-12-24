"""api.py - backend service (port 5001). Returns JSON and uses db.py."""
import socket

from flask import Flask, jsonify, request

import db

app = Flask(__name__)
db.setup()

QUIZ = [
    ("Which service is a virtual server?", ["S3", "EC2", "IAM"], 1),
    ("Where would you store uploaded photos?", ["S3", "VPC", "Route 53"], 0),
    ("What controls which ports are open on an instance?", ["RDS", "Lambda", "Security Group"], 2),
    ("What shares traffic between servers?", ["Load Balancer", "EBS", "DynamoDB"], 0),
    ("Which file here is imported, not run as a service?", ["app.py", "api.py", "db.py"], 2),
]


def field(name, limit):
    data = request.get_json(silent=True)
    value = data.get(name) if isinstance(data, dict) else None
    return value.strip()[:limit] if isinstance(value, str) else ""


@app.get("/services")
def services():
    return jsonify(db.query("SELECT * FROM services ORDER BY id"))


@app.post("/services/<int:sid>/like")
def like(sid):
    db.query("UPDATE services SET likes = likes + 1 WHERE id = ?", (sid,))
    rows = db.query("SELECT likes FROM services WHERE id = ?", (sid,))
    return jsonify(rows[0]) if rows else (jsonify(error="Service not found"), 404)


@app.get("/services/<int:sid>/comments")
def comments(sid):
    return jsonify(db.query("SELECT name, text FROM comments WHERE service_id = ?"
                            " ORDER BY id DESC LIMIT 20", (sid,)))


@app.post("/services/<int:sid>/comments")
def add_comment(sid):
    name, text = field("name", 30), field("text", 200)
    if not name or not text:
        return jsonify(error="Name and comment are required"), 400
    db.query("INSERT INTO comments (service_id, name, text) VALUES (?, ?, ?)", (sid, name, text))
    return comments(sid)


@app.get("/quiz")
def quiz():
    return jsonify([{"q": q, "options": options} for q, options, _ in QUIZ])


@app.post("/quiz")
def submit_quiz():
    data = request.get_json(silent=True) or {}
    name, answers = field("name", 30), data.get("answers") if isinstance(data, dict) else None
    if not name or not isinstance(answers, list) or len(answers) != len(QUIZ):
        return jsonify(error="Enter your name and answer every question"), 400
    correct = [q[2] for q in QUIZ]
    score = sum(a == c for a, c in zip(answers, correct))
    db.query("INSERT INTO scores (name, score) VALUES (?, ?)", (name, score))
    return jsonify(score=score, correct=correct)


@app.get("/scores")
def scores():
    return jsonify(db.query("SELECT name, score FROM scores ORDER BY score DESC, id LIMIT 10"))


@app.get("/health")
def health():
    counts = db.query("SELECT (SELECT SUM(likes) FROM services) AS likes,"
                      " (SELECT COUNT(*) FROM comments) AS comments,"
                      " (SELECT COUNT(*) FROM scores) AS quizzes")[0]
    return jsonify(host=socket.gethostname(), counts=counts)


if __name__ == "__main__":
    app.run(port=5001)
