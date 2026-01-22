from flask import Flask, request, jsonify, send_from_directory
from agent.graph import agent

app = Flask(__name__, static_folder="frontend", static_url_path='')

@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    instruction = data.get("instruction", "")

    try:
        result = agent.invoke({"instruction": instruction})
        return jsonify({
            "status": result["result"],
            "steps": result.get("steps", []),
            "screenshots": result.get("screenshots", [])
        })
    except Exception as e:
        print(f"Error executing agent: {e}")
        return jsonify({"status": f"Error: {str(e)}", "steps": [], "screenshots": []}), 500




@app.route("/history", methods=["GET"])
def get_history():
    import os, json
    report_dir = "reports"
    if not os.path.exists(report_dir):
        return jsonify([])
    
    files = sorted(os.listdir(report_dir), reverse=True)
    history = []
    
    for f in files:
        if f.endswith(".json"):
            try:
                with open(os.path.join(report_dir, f), "r") as r:
                    data = json.load(r)
                    history.append({
                        "id": data.get("id"),
                        "timestamp": data.get("timestamp"),
                        "status": data.get("status"),
                        "preview": data.get("steps", [{}])[0].get("name", "Unknown Test")
                    })
            except: pass
            
    return jsonify(history)

@app.route("/history/<report_id>", methods=["GET"])
def get_report(report_id):
    import os, json
    try:
        with open(f"reports/{report_id}.json", "r") as f:
            return jsonify(json.load(f))
    except:
        return jsonify({"error": "Not found"}), 404

if __name__ == "__main__":
    print("Starting Flask server on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
