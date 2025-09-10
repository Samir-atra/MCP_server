import sys
import json
import os
import subprocess
from flask import Flask, jsonify, request

app = Flask(__name__)

# Define the tools available on this server
# The tool name here, 'csv_reader', should match the key in .gemini/settings.json
TOOLS = [
    {
        "name": "csv_reader",
        "description": "Reads a CSV file and returns its contents as a JSON list of rows.",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "The absolute path to the CSV file to read."
                }
            },
            "required": ["filepath"]
        }
    }
]

@app.route('/tools', methods=['GET'])
def list_tools():
    """Endpoint for tool discovery by the Gemini agent."""
    return jsonify(TOOLS)

@app.route('/call_tool', methods=['POST'])
def call_tool():
    """Endpoint to invoke a tool with specific parameters."""
    data = request.get_json()
    tool_name = data.get("tool_name")
    params = data.get("params")

    if tool_name == "csv_reader":
        filepath = params.get("filepath")
        if not filepath:
            return jsonify({"status": "error", "message": "Missing 'filepath' parameter"}), 400

        # Execute the csv_reader.py script using subprocess
        try:
            # We use subprocess to call your script as a separate process.
            # This is a robust way to integrate external scripts.
            # Construct the path to the tool script relative to this app.py file
            script_dir = os.path.dirname(__file__)
            tool_script_path = os.path.join(script_dir, "tools", "csv_reader.py")
            result = subprocess.run(
                [sys.executable, tool_script_path, filepath],
                capture_output=True,
                text=True,
                check=True
            )
            # Assuming your csv_reader.py script prints a JSON string
            output_data = json.loads(result.stdout)
            return jsonify({"status": "success", "data": output_data})
        except subprocess.CalledProcessError as e:
            # Try to parse JSON error from stderr, otherwise return the raw stderr
            try:
                error_details = json.loads(e.stderr)
                return jsonify({"status": "error", "message": f"Tool execution failed: {error_details.get('error', e.stderr)}"}), 500
            except json.JSONDecodeError:
                return jsonify({"status": "error", "message": f"Tool execution failed: {e.stderr}"}), 500
        except json.JSONDecodeError:
            return jsonify({"status": "error", "message": "Failed to parse JSON output from tool."}), 500
    else:
        return jsonify({"status": "error", "message": "Unknown tool"}), 404

if __name__ == '__main__':
    # You can change the port here if needed.
    app.run(port=5000, debug=True)