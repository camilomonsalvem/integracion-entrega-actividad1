"""
Pruebas de Aceptación (End-to-End) usando Selenium con Edge
Simula la interacción de un usuario real con la aplicación
"""

import pytest
import time
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from app import app, limpiar_notas


# Configuración del servidor Flask para pruebas
@pytest.fixture(scope="module")
def flask_server():
    """
    Inicia el servidor Flask en un hilo separado para las pruebas E2E
    """
    limpiar_notas()
    
    # Configurar Flask para pruebas
    app.config['TESTING'] = True
    
    # Iniciar servidor en un hilo separado
    def run_server():
        app.run(port=5001, use_reloader=False, debug=False)
    
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Esperar a que el servidor esté listo
    time.sleep(2)
    
    yield "http://localhost:5001"
    
    # Limpiar después de las pruebas
    limpiar_notas()


@pytest.fixture(scope="function")
def driver():
    """
    Crea una instancia del navegador Edge para cada prueba
    """
    # Configurar opciones de Edge
    options = webdriver.EdgeOptions()
    # options.add_argument('--headless')  # Ejecutar sin abrir ventana (comentar para ver el navegador)
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    
    # Crear driver usando webdriver-manager para Edge
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)
    
    # Configurar tiempo de espera implícito
    driver.implicitly_wait(10)
    
    yield driver
    
    # Cerrar el navegador después de cada prueba
    driver.quit()


class TestAceptacionNotas:
    """Pruebas de aceptación para la aplicación de notas"""
    
    def test_agregar_nota_flujo_completo(self, driver, flask_server):
        """
        Prueba E2E: Usuario agrega una nota
        
        Flujo:
        1. Usuario navega a la página principal
        2. Usuario encuentra el campo de título
        3. Usuario escribe "Comprar pan" en el título
        4. Usuario encuentra el campo de contenido
        5. Usuario escribe el contenido de la nota
        6. Usuario hace clic en "Agregar Nota"
        7. Sistema muestra la nota en la lista
        """
        # Arrange - Navegar a la aplicación
        driver.get(flask_server)
        
        # Verificar que la página cargó correctamente
        assert "Mis Notas" in driver.title
        
        # Act - Encontrar elementos y agregar nota
        titulo_input = driver.find_element(By.ID, "titulo")
        contenido_textarea = driver.find_element(By.ID, "contenido")
        boton_agregar = driver.find_element(By.ID, "btnGuardar")
        
        # Escribir en los campos
        titulo_input.send_keys("Comprar pan")
        contenido_textarea.send_keys("No olvidar comprar 2 barras de pan integral")
        
        # Hacer clic en agregar
        boton_agregar.click()
        
        # Assert - Esperar y verificar que la nota aparece
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "nota-card"))
        )
        
        # Verificar que el texto aparece en la página
        page_source = driver.page_source
        assert "Comprar pan" in page_source
        assert "No olvidar comprar 2 barras de pan integral" in page_source
        
        # Verificar que los campos se limpiaron
        assert titulo_input.get_attribute("value") == ""
        assert contenido_textarea.get_attribute("value") == ""
    
    def test_editar_nota_flujo_completo(self, driver, flask_server):
        """
        Prueba E2E: Usuario edita una nota existente
        """
        # Arrange - Navegar y crear una nota inicial
        driver.get(flask_server)
        
        titulo_input = driver.find_element(By.ID, "titulo")
        contenido_textarea = driver.find_element(By.ID, "contenido")
        boton_agregar = driver.find_element(By.ID, "btnGuardar")
        
        titulo_input.send_keys("Título Original")
        contenido_textarea.send_keys("Contenido Original")
        boton_agregar.click()
        
        # Esperar a que aparezca la nota
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "btn-editar"))
        )
        
        # Act - Hacer clic en editar
        boton_editar = driver.find_element(By.CLASS_NAME, "btn-editar")
        boton_editar.click()
        
        # Esperar a que el formulario se llene
        time.sleep(1)
        
        # Verificar que el formulario cambió a modo edición
        formulario_titulo = driver.find_element(By.ID, "formulario-titulo")
        assert "Editar Nota" in formulario_titulo.text
        
        # Limpiar y escribir nuevos valores
        titulo_input = driver.find_element(By.ID, "titulo")
        contenido_textarea = driver.find_element(By.ID, "contenido")
        
        titulo_input.clear()
        titulo_input.send_keys("Título Editado")
        
        contenido_textarea.clear()
        contenido_textarea.send_keys("Contenido Editado")
        
        # Guardar cambios
        boton_guardar = driver.find_element(By.ID, "btnGuardar")
        boton_guardar.click()
        
        # Assert - Verificar que la nota se actualizó
        WebDriverWait(driver, 10).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, "nota-card"), "Título Editado")
        )
        
        page_source = driver.page_source
        assert "Título Editado" in page_source
        assert "Contenido Editado" in page_source
    
    def test_eliminar_nota_flujo_completo(self, driver, flask_server):
        """
        Prueba E2E: Usuario elimina una nota
        """
        # Arrange - Crear una nota
        driver.get(flask_server)
        
        titulo_input = driver.find_element(By.ID, "titulo")
        contenido_textarea = driver.find_element(By.ID, "contenido")
        boton_agregar = driver.find_element(By.ID, "btnGuardar")
        
        titulo_input.send_keys("Nota a Eliminar")
        contenido_textarea.send_keys("Esta nota será eliminada")
        boton_agregar.click()
        
        # Esperar a que aparezca la nota
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "btn-eliminar"))
        )
        
        # Act - Hacer clic en eliminar
        boton_eliminar = driver.find_element(By.CLASS_NAME, "btn-eliminar")
        boton_eliminar.click()
        
        # Aceptar el diálogo de confirmación
        WebDriverWait(driver, 5).until(EC.alert_is_present())
        alert = driver.switch_to.alert
        alert.accept()
        
        # Assert - Verificar que la nota se eliminó
        WebDriverWait(driver, 10).until(
            EC.text_to_be_present_in_element(
                (By.CLASS_NAME, "mensaje-vacio"), 
                "No hay notas todavía"
            )
        )
        
        page_source = driver.page_source
        assert "No hay notas todavía" in page_source 