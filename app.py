"""app.py - website service. Shows the page and passes /api/ calls to api.py."""
import os
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)
API_URL = os.environ.get("API_URL", "http://127.0.0.1:5001")


@app.get("/")
def index():
    return render_template("index.html")


@app.route("/api/<path:path>", methods=["GET", "POST"])
def call_api(path):
    req = urllib.request.Request(
        API_URL + "/" + urllib.parse.quote(path), method=request.method,
        data=request.get_data() if request.method == "POST" else None,
        headers={"Content-Type": "application/json"})
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            reply = Response(r.read(), r.status, mimetype="application/json")
    except urllib.error.HTTPError as e:      # api.py answered with an error
        reply = Response(e.read(), e.code, mimetype="application/json")
    except OSError:                          # api.py did not answer at all
        reply = jsonify(error="app.py is running, but it cannot reach api.py")
        reply.status_code = 502
    reply.headers["X-Web-Host"] = socket.gethostname()
    reply.headers["X-Api-Ms"] = str(round((time.time() - start) * 1000))
    return reply


if __name__ == "__main__":
    app.run(port=5000)
