import pytest
import json
from app import app, limpiar_notas


@pytest.fixture
def client():
    """
    Fixture que configura el cliente de prueba de Flask.
    Se ejecuta antes de cada prueba y limpia las notas.
    """
    app.config['TESTING'] = True
    limpiar_notas()  # Limpiar notas antes de cada prueba
    
    with app.test_client() as client:
        yield client
    
    limpiar_notas()  # Limpiar notas después de cada prueba


class TestListarNotas:
    """Pruebas para el endpoint GET /api/notas"""
    
    def test_listar_notas_vacio(self, client):
        """
        Arrange: No hay notas en el sistema
        Act: Solicitar la lista de notas
        Assert: Debe retornar una lista vacía
        """
        # Act
        response = client.get('/api/notas')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 200
        assert data == []
        assert isinstance(data, list)
    
    def test_listar_notas_con_datos(self, client):
        """
        Arrange: Agregar una nota al sistema
        Act: Solicitar la lista de notas
        Assert: Debe retornar la lista con la nota agregada
        """
        # Arrange
        nota_test = {
            'titulo': 'Nota de Prueba',
            'contenido': 'Este es el contenido de prueba'
        }
        client.post('/api/notas', 
                   data=json.dumps(nota_test),
                   content_type='application/json')
        
        # Act
        response = client.get('/api/notas')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 200
        assert len(data) == 1
        assert data[0]['titulo'] == 'Nota de Prueba'
        assert data[0]['contenido'] == 'Este es el contenido de prueba'


class TestAgregarNota:
    """Pruebas para el endpoint POST /api/notas"""
    
    def test_agregar_nota_exitoso(self, client):
        """
        Arrange: Preparar datos de una nota válida
        Act: Enviar solicitud POST para agregar la nota
        Assert: La nota se agrega correctamente y retorna código 201
        """
        # Arrange
        nueva_nota = {
            'titulo': 'Comprar víveres',
            'contenido': 'Leche, pan, huevos y frutas'
        }
        
        # Act
        response = client.post('/api/notas',
                              data=json.dumps(nueva_nota),
                              content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 201
        assert data['titulo'] == 'Comprar víveres'
        assert data['contenido'] == 'Leche, pan, huevos y frutas'
        assert 'id' in data
        assert data['id'] == 1
    
    def test_agregar_nota_sin_titulo(self, client):
        """
        Arrange: Preparar nota sin título
        Act: Intentar agregar la nota
        Assert: Debe retornar error 400
        """
        # Arrange
        nota_invalida = {
            'titulo': '',
            'contenido': 'Contenido sin título'
        }
        
        # Act
        response = client.post('/api/notas',
                              data=json.dumps(nota_invalida),
                              content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_agregar_nota_sin_contenido(self, client):
        """
        Arrange: Preparar nota sin contenido
        Act: Intentar agregar la nota
        Assert: Debe retornar error 400
        """
        # Arrange
        nota_invalida = {
            'titulo': 'Título sin contenido',
            'contenido': ''
        }
        
        # Act
        response = client.post('/api/notas',
                              data=json.dumps(nota_invalida),
                              content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_agregar_multiples_notas(self, client):
        """
        Arrange: Preparar varias notas
        Act: Agregar múltiples notas
        Assert: Cada nota debe tener un ID único incremental
        """
        # Arrange
        notas = [
            {'titulo': 'Nota 1', 'contenido': 'Contenido 1'},
            {'titulo': 'Nota 2', 'contenido': 'Contenido 2'},
            {'titulo': 'Nota 3', 'contenido': 'Contenido 3'}
        ]
        
        ids = []
        
        # Act
        for nota in notas:
            response = client.post('/api/notas',
                                  data=json.dumps(nota),
                                  content_type='application/json')
            data = json.loads(response.data)
            ids.append(data['id'])
        
        # Assert
        assert ids == [1, 2, 3]


class TestEditarNota:
    """Pruebas para el endpoint PUT /api/notas/<id>"""
    
    def test_editar_nota_exitoso(self, client):
        """
        Arrange: Agregar una nota
        Act: Editar la nota con nuevos datos
        Assert: La nota se actualiza correctamente
        """
        # Arrange - Crear nota inicial
        nota_original = {
            'titulo': 'Título Original',
            'contenido': 'Contenido Original'
        }
        response_post = client.post('/api/notas',
                                   data=json.dumps(nota_original),
                                   content_type='application/json')
        nota_creada = json.loads(response_post.data)
        nota_id = nota_creada['id']
        
        # Act - Editar la nota
        nota_editada = {
            'titulo': 'Título Actualizado',
            'contenido': 'Contenido Actualizado'
        }
        response = client.put(f'/api/notas/{nota_id}',
                             data=json.dumps(nota_editada),
                             content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 200
        assert data['titulo'] == 'Título Actualizado'
        assert data['contenido'] == 'Contenido Actualizado'
        assert data['id'] == nota_id
    
    def test_editar_nota_inexistente(self, client):
        """
        Arrange: No agregar ninguna nota
        Act: Intentar editar una nota que no existe
        Assert: Debe retornar error 404
        """
        # Arrange
        nota_editada = {
            'titulo': 'Título Nuevo',
            'contenido': 'Contenido Nuevo'
        }
        
        # Act
        response = client.put('/api/notas/999',
                             data=json.dumps(nota_editada),
                             content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data
    
    def test_editar_nota_sin_titulo(self, client):
        """
        Arrange: Agregar una nota
        Act: Intentar editarla sin título
        Assert: Debe retornar error 400
        """
        # Arrange
        nota_original = {
            'titulo': 'Título Original',
            'contenido': 'Contenido Original'
        }
        response_post = client.post('/api/notas',
                                   data=json.dumps(nota_original),
                                   content_type='application/json')
        nota_creada = json.loads(response_post.data)
        nota_id = nota_creada['id']
        
        # Act
        nota_invalida = {
            'titulo': '',
            'contenido': 'Contenido válido'
        }
        response = client.put(f'/api/notas/{nota_id}',
                             data=json.dumps(nota_invalida),
                             content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_editar_nota_sin_contenido(self, client):
        """
        Arrange: Agregar una nota
        Act: Intentar editarla sin contenido
        Assert: Debe retornar error 400
        """
        # Arrange
        nota_original = {
            'titulo': 'Título Original',
            'contenido': 'Contenido Original'
        }
        response_post = client.post('/api/notas',
                                   data=json.dumps(nota_original),
                                   content_type='application/json')
        nota_creada = json.loads(response_post.data)
        nota_id = nota_creada['id']
        
        # Act
        nota_invalida = {
            'titulo': 'Título válido',
            'contenido': ''
        }
        response = client.put(f'/api/notas/{nota_id}',
                             data=json.dumps(nota_invalida),
                             content_type='application/json')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_editar_nota_mantiene_id(self, client):
        """
        Arrange: Agregar una nota
        Act: Editar la nota
        Assert: El ID debe permanecer igual después de editar
        """
        # Arrange
        nota_original = {
            'titulo': 'Nota 1',
            'contenido': 'Contenido 1'
        }
        response_post = client.post('/api/notas',
                                   data=json.dumps(nota_original),
                                   content_type='application/json')
        nota_creada = json.loads(response_post.data)
        id_original = nota_creada['id']
        
        # Act
        nota_editada = {
            'titulo': 'Nota Editada',
            'contenido': 'Contenido Editado'
        }
        client.put(f'/api/notas/{id_original}',
                  data=json.dumps(nota_editada),
                  content_type='application/json')
        
        # Verificar listando las notas
        response = client.get('/api/notas')
        notas = json.loads(response.data)
        
        # Assert
        assert len(notas) == 1
        assert notas[0]['id'] == id_original
        assert notas[0]['titulo'] == 'Nota Editada'


class TestEliminarNota:
    """Pruebas para el endpoint DELETE /api/notas/<id>"""
    
    def test_eliminar_nota_existente(self, client):
        """
        Arrange: Agregar una nota
        Act: Eliminar la nota por su ID
        Assert: La nota se elimina correctamente y retorna código 200
        """
        # Arrange
        nota = {
            'titulo': 'Nota a eliminar',
            'contenido': 'Esta nota será eliminada'
        }
        response_post = client.post('/api/notas',
                                   data=json.dumps(nota),
                                   content_type='application/json')
        nota_creada = json.loads(response_post.data)
        nota_id = nota_creada['id']
        
        # Act
        response = client.delete(f'/api/notas/{nota_id}')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 200
        assert 'mensaje' in data
        
        # Verificar que la nota ya no existe
        response_lista = client.get('/api/notas')
        notas = json.loads(response_lista.data)
        assert len(notas) == 0
    
    def test_eliminar_nota_inexistente(self, client):
        """
        Arrange: No agregar ninguna nota
        Act: Intentar eliminar una nota con ID que no existe
        Assert: Debe retornar error 404
        """
        # Act
        response = client.delete('/api/notas/999')
        data = json.loads(response.data)
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data
    
    def test_eliminar_nota_y_verificar_lista(self, client):
        """
        Arrange: Agregar 3 notas
        Act: Eliminar la nota del medio
        Assert: Quedan solo 2 notas en la lista
        """
        # Arrange
        notas = [
            {'titulo': 'Nota 1', 'contenido': 'Contenido 1'},
            {'titulo': 'Nota 2', 'contenido': 'Contenido 2'},
            {'titulo': 'Nota 3', 'contenido': 'Contenido 3'}
        ]
        
        for nota in notas:
            client.post('/api/notas',
                       data=json.dumps(nota),
                       content_type='application/json')
        
        # Act - Eliminar la nota con ID 2
        client.delete('/api/notas/2')
        
        # Assert
        response = client.get('/api/notas')
        notas_restantes = json.loads(response.data)
        
        assert len(notas_restantes) == 2
        assert notas_restantes[0]['id'] == 1
        assert notas_restantes[1]['id'] == 3
        assert notas_restantes[0]['titulo'] == 'Nota 1'
        assert notas_restantes[1]['titulo'] == 'Nota 3'