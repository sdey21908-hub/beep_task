"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON list, newest first."""
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()  # loaded once at startup; path is resolved relative to the package, not the cwd

FALSE_VALUES = {"false", "0", "no", "off"}


@app.get("/jobs")
def jobs():
    city = request.args.get("city")
    q = request.args.get("q")
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in FALSE_VALUES
    return jsonify(search(JOBS, city=city, role_contains=q, fresher_only=fresher_only))


@app.get("/")
def health():
    return jsonify(status="ok", try_it="/jobs?city=Pune&q=analyst")


if __name__ == "__main__":
    app.run(debug=False)
