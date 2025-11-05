from flask import Flask, request, send_file, jsonify
from pywavefront import Wavefront
import tempfile, json, os

app = Flask(__name__)

def obj_to_mimodel(obj_path):
    scene = Wavefront(obj_path, collect_faces=True)
    model = {
        "name": os.path.basename(obj_path),
        "type": "mimodel",
        "version": "1.0",
        "meshes": []
    }

    for name, mesh in scene.meshes.items():
        mesh_data = {
            "name": name,
            "vertices": scene.vertices,
            "faces": mesh.faces,
            "material": mesh.material.name if mesh.material else "default"
        }
        model["meshes"].append(mesh_data)
    return model

@app.route("/convert", methods=["POST"])
def convert_obj():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    obj_file = request.files["file"]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".obj")
    obj_file.save(tmp.name)

    mimodel_data = obj_to_mimodel(tmp.name)
    output_path = tmp.name.replace(".obj", ".mimodel")

    with open(output_path, "w") as f:
        json.dump(mimodel_data, f, indent=2)

    return send_file(output_path, as_attachment=True, download_name="model.mimodel")

@app.route("/", methods=["GET"])
def home():
    return "✅ OBJ → MIMODEL Converter Online!"
