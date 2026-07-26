'''
Adaptador Genérico de Escritorio a Web Real (web_adaptor.py)
'''
from flask import Flask, render_template_string, request, jsonify, send_file
import importlib
import inspect
import os
import io
import sys

app = Flask(__name__)

# 1. DETECTAR AUTOMÁTICAMENTE EL ARCHIVO DEL PROYECTO
# Busca cualquier archivo .py en el directorio de este adaptador
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

archivos_py = [f[:-3] for f in os.listdir(BASE_DIR) if f.endswith('.py') and f != 'web_adaptor']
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

# 2. INTERFAZ WEB ADAPTATIVA PREMIUM
HTML_DINAMICO = r'''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="icon" href="/static/favicon.ico?v=2" type="image/x-icon">
    <title>Editor de Texto Premium - {{ nombre_proyecto }}</title>
    <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0b0f19;
            --card-bg: rgba(17, 25, 40, 0.75);
            --border-color: rgba(255, 255, 255, 0.125);
            --primary-color: #00f2fe;
            --primary-hover: #4facfe;
            --text-color: #f3f4f6;
            --text-secondary: #9ca3af;
            --danger-color: #ef4444;
        }
        
        body { 
            font-family: 'Outfit', sans-serif; 
            background: radial-gradient(circle at 50% 50%, #111827 0%, #030712 100%);
            color: var(--text-color);
            margin: 0;
            padding: 40px 20px;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            box-sizing: border-box;
        }

        .contenedor { 
            background: var(--card-bg);
            backdrop-filter: blur(16px) saturate(180%);
            -webkit-backdrop-filter: blur(16px) saturate(180%);
            border: 1px solid var(--border-color);
            padding: 40px; 
            border-radius: 16px; 
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
            width: 100%; 
            max-width: 750px; 
        }

        h2 { 
            font-size: 2.2rem;
            font-weight: 700;
            margin-top: 0;
            margin-bottom: 8px;
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-hover) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .sub {
            color: var(--text-secondary);
            margin-bottom: 25px;
            font-size: 1rem;
        }

        .editor-container {
            position: relative;
            margin-bottom: 20px;
        }

        textarea { 
            width: 100%; 
            height: 300px; 
            padding: 18px; 
            background: rgba(10, 15, 26, 0.8);
            color: #50fa7b; /* Estilo terminal hacker verde suave */
            font-family: 'Fira Code', monospace;
            border: 1px solid var(--border-color); 
            border-radius: 8px; 
            box-sizing: border-box; 
            resize: vertical; 
            font-size: 14px; 
            line-height: 1.6;
            outline: none;
            transition: border-color 0.3s, box-shadow 0.3s;
        }

        textarea:focus {
            border-color: var(--primary-color);
            box-shadow: 0 0 15px rgba(0, 242, 254, 0.25);
        }

        .bar-info {
            display: flex;
            justify-content: space-between;
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-top: -15px;
            margin-bottom: 20px;
            padding: 0 5px;
        }

        .btn-group { 
            display: flex; 
            gap: 15px; 
            justify-content: center; 
            flex-wrap: wrap; 
        }

        button { 
            padding: 12px 28px; 
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-hover) 100%); 
            color: #040814; 
            border: none; 
            border-radius: 8px; 
            font-size: 15px; 
            cursor: pointer; 
            font-weight: 700; 
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 242, 254, 0.2);
        }

        button:hover { 
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 242, 254, 0.4);
            filter: brightness(1.1);
        }

        button.btn-clear {
            background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
            color: var(--text-color);
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
            border: 1px solid var(--border-color);
        }

        button.btn-clear:hover {
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
            background: linear-gradient(135deg, #4b5563 0%, #374151 100%);
        }

        .status { 
            margin-top: 25px; 
            font-weight: 600; 
            color: #10b981; 
            min-height: 20px;
            font-size: 0.95rem;
            transition: color 0.3s;
        }

        .status.error {
            color: var(--danger-color);
        }
    </style>
</head>
<body>
    <div class="contenedor">
        <h2>{{ nombre_proyecto.replace('_', ' ') }} Premium</h2>
        <div class="sub">Un entorno minimalista y fluido para redactar y guardar tus ideas.</div>
        
        <div class="editor-container">
            <textarea id="campo-texto" placeholder="Comenzá a escribir o pegá tu texto acá..." oninput="actualizarEstadisticas()"></textarea>
        </div>
        
        <div class="bar-info">
            <span id="char-count">Caracteres: 0</span>
            <span id="word-count">Palabras: 0</span>
        </div>
        
        <div class="btn-group">
            {% if nombre_proyecto == "editor" or nombre_proyecto == "editor_texto" or nombre_proyecto == "EDITOR_TEXTO" %}
                <button onclick="ejecutarAccion('guardar')">Guardar Archivo</button>
                <button class="btn-clear" onclick="ejecutarAccion('limpiar')">Limpiar Pantalla</button>
            {% else %}
                <button onclick="ejecutarAccion('procesar')">Procesar Lógica</button>
            {% endif %}
        </div>
        
        <div id="status-msg" class="status"></div>
    </div>

    <script>
        function actualizarEstadisticas() {
            const texto = document.getElementById('campo-texto').value;
            const charCount = texto.length;
            const wordCount = texto.trim() === "" ? 0 : texto.trim().split(/\s+/).length;
            
            document.getElementById('char-count').innerText = `Caracteres: ${charCount}`;
            document.getElementById('word-count').innerText = `Palabras: ${wordCount}`;
        }

        function ejecutarAccion(accion) {
            const campo = document.getElementById('campo-texto');
            const texto = campo.value;
            const statusDiv = document.getElementById('status-msg');
            
            if (accion === 'limpiar') {
                campo.value = '';
                actualizarEstadisticas();
                statusDiv.className = "status";
                statusDiv.innerText = "Pantalla limpiada con éxito.";
                setTimeout(() => { statusDiv.innerText = ""; }, 3000);
                return;
            }

            if (!texto) {
                statusDiv.className = "status error";
                statusDiv.innerText = "Escribí algo antes de guardar.";
                return;
            }

            statusDiv.className = "status";
            statusDiv.innerText = "Descargando archivo...";

            fetch('/api/ejecutar', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ accion: accion, contenido: texto })
            })
            .then(res => {
                if (res.ok) return res.blob();
                throw new Error("Error en el servidor");
            })
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'archivo_guardado.txt';
                document.body.appendChild(a);
                a.click();
                a.remove();
                statusDiv.className = "status";
                statusDiv.innerText = "¡Archivo descargado con éxito!";
                setTimeout(() => { statusDiv.innerText = ""; }, 4000);
            })
            .catch(err => { 
                statusDiv.className = "status error";
                statusDiv.innerText = "Error al intentar guardar el archivo."; 
            });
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

    if contenido:
        # Creamos un archivo de texto en la memoria del servidor
        buffer_texto = io.BytesIO()
        buffer_texto.write(contenido.encode('utf-8'))
        buffer_texto.seek(0)
        
        return send_file(
            buffer_texto,
            mimetype='text/plain',
            as_attachment=True,
            download_name='archivo_guardado.txt'
        )
            
    return jsonify({"mensaje": "El campo de texto está vacío."}), 400

if __name__ == '__main__':
    app.run(debug=True)

