'''
Adaptador Genérico de Escritorio a Web Real (web_adaptor.py)
Analiza dinámicamente tu archivo de Tkinter y expone sus funciones en la Web.
'''
from flask import Flask, render_template_string, request, jsonify, send_file
import importlib
import inspect
import os
import io

app = Flask(__name__)

# 1. DETECTAR AUTOMÁTICAMENTE EL ARCHIVO DEL PROYECTO
# Busca cualquier archivo .py que no sea este mismo adaptador
archivos_py = [f[:-3] for f in os.listdir('.') if f.endswith('.py') and f != 'web_adaptor']
NOMBRE_PROYECTO = archivos_py[0] if archivos_py else "editor"

componentes_web = []
logica_clase = None

try:
    modulo = importlib.import_module(NOMBRE_PROYECTO)
    # Buscamos la clase principal que creaste (ej: TextEditor, TypingSpeedTest, etc.)
    for name, obj in inspect.getmembers(modulo, inspect.isclass):
        if obj.__module__ == NOMBRE_PROYECTO:
            logica_clase = obj
            break
except Exception as e:
    print(f"Error al cargar el módulo original: {e}")

# 2. INTERFAZ WEB ADAPTATIVA
HTML_DINAMICO = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Entorno Web: {{ nombre_proyecto }}</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; text-align: center; margin-top: 40px; background-color: #f4f7f6; color: #333; }
        .contenedor { background: white; padding: 30px; display: inline-block; border-radius: 8px; box-shadow: 0px 4px 12px rgba(0,0,0,0.1); width: 90%; max-width: 600px; }
        h2 { color: #028090; text-transform: uppercase; margin-bottom: 25px; }
        textarea { width: 100%; height: 200px; padding: 12px; margin-bottom: 20px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; resize: vertical; font-size: 14px; }
        .btn-group { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
        button { padding: 12px 20px; background-color: #00a896; color: white; border: none; border-radius: 4px; font-size: 15px; cursor: pointer; font-weight: bold; min-width: 120px; }
        button:hover { background-color: #028090; }
        .status { margin-top: 20px; font-weight: bold; color: #2a9d8f; }
    </style>
</head>
<body>
    <div class="contenedor">
        <h2>{{ nombre_proyecto.replace('_', ' ') }}</h2>
        
        <textarea id="campo-texto" placeholder="Escribí o cargá tu texto acá..."></textarea>
        
        <div class="btn-group">
            {% if nombre_proyecto == "editor_texto" or nombre_proyecto == "EDITOR_TEXTO" %}
                <button onclick="ejecutarAccion('guardar')">Guardar Archivo</button>
                <button onclick="ejecutarAccion('limpiar')">Limpiar Pantalla</button>
            {% else %}
                <button onclick="ejecutarAccion('procesar')">Procesar Lógica</button>
            {% endif %}
        </div>
        
        <div id="status-msg" class="status"></div>
    </div>

    <script>
function ejecutarAccion(accion) {
    const texto = document.getElementById('campo-texto').value;
    const statusDiv = document.getElementById('status-msg');
    
    if (!texto) {
        statusDiv.innerText = "Escribí algo antes de procesar.";
        return;
    }

    statusDiv.innerText = "Descargando archivo...";

    // Hacemos la petición para descargar el archivo directamente
    fetch('/api/ejecutar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ accion: accion, contenido: texto })
    })
    .then(res => {
        if (res.ok) return res.blob(); // Convertimos la respuesta en un archivo binario (blob)
        throw new Error("Error en el servidor");
    })
    .then(blob => {
        // Truco en JS para forzar la descarga en el navegador del cliente
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'archivo_guardado.txt';
        document.body.appendChild(a);
        a.click();
        a.remove();
        statusDiv.innerText = "¡Archivo descargado con éxito!";
    })
    .catch(err => { statusDiv.innerText = "Error al intentar guardar el archivo."; });
}
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_DINAMICO, nombre_proyecto=NOMBRE_PROYECTO)

@app.route('/api/ejecutar', methods=['POST'])
def ejecutar_api():
    data = request.get_json()
    accion = data.get('accion')
    contenido = data.get('contenido')

    # Si el usuario hace clic en el botón de procesar/guardar
    if contenido:
        # 1. Creamos un archivo de texto en la memoria del servidor
        buffer_texto = io.BytesIO()
        buffer_texto.write(contenido.encode('utf-8'))
        buffer_texto.seek(0)
        
        # 2. Se lo enviamos al navegador para que se descargue automáticamente
        return send_file(
            buffer_texto,
            mimetype='text/plain',
            as_attachment=True,
            download_name='archivo_guardado.txt'
        )
            
    return jsonify({"mensaje": "El campo de texto está vacío."}), 400

if __name__ == '__main__':
    app.run(debug=True)