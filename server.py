from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess

app = Flask(__name__)
CORS(app)

def run_script(cmd):
    try:
        # Run command and capture output
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        # Check if the process exited with an error
        if result.returncode != 0:
             return jsonify({
                 "success": False, 
                 "output": result.stdout, 
                 "error": result.stderr
             })
             
        return jsonify({
            "success": True, 
            "output": result.stdout
        })
    except subprocess.TimeoutExpired as e:
        return jsonify({"success": False, "error": f"Script timed out. Output so far: {e.stdout}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/run/fire', methods=['POST'])
def run_fire():
    return run_script(["python", "fire.py"])

@app.route('/run/weather', methods=['POST'])
def run_weather():
    city = request.json.get("city", "Delhi") if request.json else "Delhi"
    return run_script(["python", "weather.py", city])

@app.route('/run/ml', methods=['POST'])
def run_ml():
    return run_script(["python", "ml.py"])

@app.route('/run/aqi', methods=['POST'])
def run_aqi():
    return run_script(["python", "generate_aqi.py"])

if __name__ == '__main__':
    app.run(port=5000, debug=True)
