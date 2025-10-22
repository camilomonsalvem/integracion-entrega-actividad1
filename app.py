from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Almacenamiento en memoria de las notas
notas = []
contador_id = 1


@app.route('/')
def index():
    """Renderiza la página principal"""
    return render_template('index.html')


@app.route('/api/notas', methods=['GET'])
def listar_notas():
    """Retorna todas las notas"""
    return jsonify(notas)


@app.route('/api/notas', methods=['POST'])
def agregar_nota():
    """Agrega una nueva nota"""
    global contador_id
    
    data = request.get_json()
    titulo = data.get('titulo', '').strip()
    contenido = data.get('contenido', '').strip()
    
    if not titulo or not contenido:
        return jsonify({'error': 'Título y contenido son requeridos'}), 400
    
    nueva_nota = {
        'id': contador_id,
        'titulo': titulo,
        'contenido': contenido
    }
    
    notas.append(nueva_nota)
    contador_id += 1
    
    return jsonify(nueva_nota), 201


@app.route('/api/notas/<int:nota_id>', methods=['PUT'])
def editar_nota(nota_id):
    """Edita una nota existente"""
    global notas
    
    data = request.get_json()
    titulo = data.get('titulo', '').strip()
    contenido = data.get('contenido', '').strip()
    
    if not titulo or not contenido:
        return jsonify({'error': 'Título y contenido son requeridos'}), 400
    
    nota_encontrada = None
    for nota in notas:
        if nota['id'] == nota_id:
            nota_encontrada = nota
            break
    
    if nota_encontrada:
        nota_encontrada['titulo'] = titulo
        nota_encontrada['contenido'] = contenido
        return jsonify(nota_encontrada), 200
    else:
        return jsonify({'error': 'Nota no encontrada'}), 404


@app.route('/api/notas/<int:nota_id>', methods=['DELETE'])
def eliminar_nota(nota_id):
    """Elimina una nota por su ID"""
    global notas
    
    nota_encontrada = None
    for nota in notas:
        if nota['id'] == nota_id:
            nota_encontrada = nota
            break
    
    if nota_encontrada:
        notas.remove(nota_encontrada)
        return jsonify({'mensaje': 'Nota eliminada correctamente'}), 200
    else:
        return jsonify({'error': 'Nota no encontrada'}), 404


# Función auxiliar para limpiar notas (útil para pruebas)
def limpiar_notas():
    """Limpia todas las notas y reinicia el contador"""
    global notas, contador_id
    notas = []
    contador_id = 1


if __name__ == '__main__':
    app.run(debug=True, port=5000)