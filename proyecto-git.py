"""
Hola, soy ALEJANDRO RENGIFO PEREZ DEL GRUPO G CODIGO DE FICHA: 2977444 Les presento un Sistema de Gestión de Biblioteca.
Un proyecto básico y completo en Python que demuestra los siguientes pasos:
- Programación Orientada a Objetos (POO)
- Manejo de archivos
- Estructuras de datos
- Manejo de excepciones
- Funciones y métodos
"""

import json
import os
from datetime import datetime, timedelta

#  CLASES 

class Libro:
    """Clase que representa un libro en la biblioteca"""
    
    def __init__(self, isbn, titulo, autor, año, disponible=True):
        self.isbn = isbn
        self.titulo = titulo
        self.autor = autor
        self.año = año
        self.disponible = disponible
    
    def __str__(self):
        estado = "Disponible" if self.disponible else "Prestado"
        return f"[{self.isbn}] {self.titulo} - {self.autor} ({self.año}) - {estado}"
    
    def to_dict(self):
        """Convierte el libro a diccionario para guardar en JSON"""
        return {
            'isbn': self.isbn,
            'titulo': self.titulo,
            'autor': self.autor,
            'año': self.año,
            'disponible': self.disponible
        }
    
    @classmethod
    def from_dict(cls, data):
        """Crea un libro desde un diccionario"""
        return cls(
            data['isbn'],
            data['titulo'],
            data['autor'],
            data['año'],
            data['disponible']
        )


class Usuario:
    """Clase que representa un usuario de la biblioteca"""
    
    def __init__(self, id_usuario, nombre, email):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.email = email
        self.libros_prestados = []
    
    def __str__(self):
        return f"[{self.id_usuario}] {self.nombre} - {self.email}"
    
    def to_dict(self):
        return {
            'id_usuario': self.id_usuario,
            'nombre': self.nombre,
            'email': self.email,
            'libros_prestados': self.libros_prestados
        }
    
    @classmethod
    def from_dict(cls, data):
        usuario = cls(data['id_usuario'], data['nombre'], data['email'])
        usuario.libros_prestados = data.get('libros_prestados', [])
        return usuario


class Prestamo:
    """Clase que representa un préstamo de libro"""
    
    def __init__(self, isbn, id_usuario, fecha_prestamo, fecha_devolucion=None):
        self.isbn = isbn
        self.id_usuario = id_usuario
        self.fecha_prestamo = fecha_prestamo
        self.fecha_devolucion = fecha_devolucion
    
    def to_dict(self):
        return {
            'isbn': self.isbn,
            'id_usuario': self.id_usuario,
            'fecha_prestamo': self.fecha_prestamo,
            'fecha_devolucion': self.fecha_devolucion
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            data['isbn'],
            data['id_usuario'],
            data['fecha_prestamo'],
            data.get('fecha_devolucion')
        )


class Biblioteca:
    """Clase principal que gestiona la biblioteca"""
    
    def __init__(self, nombre="Mi Biblioteca"):
        self.nombre = nombre
        self.libros = {}
        self.usuarios = {}
        self.prestamos = []
        self.archivo_datos = 'biblioteca_data.json'
    
    #  MÉTODOS DE LIBROS 
    
    def agregar_libro(self, libro):
        """Agrega un libro a la biblioteca"""
        if libro.isbn in self.libros:
            raise ValueError(f"El libro con ISBN {libro.isbn} ya existe")
        self.libros[libro.isbn] = libro
        print(f"✓ Libro agregado: {libro.titulo}")
    
    def buscar_libro(self, criterio, valor):
        """Busca libros por ISBN, título o autor"""
        resultados = []
        for libro in self.libros.values():
            if criterio == 'isbn' and libro.isbn == valor:
                resultados.append(libro)
            elif criterio == 'titulo' and valor.lower() in libro.titulo.lower():
                resultados.append(libro)
            elif criterio == 'autor' and valor.lower() in libro.autor.lower():
                resultados.append(libro)
        return resultados
    
    def listar_libros(self):
        """Lista todos los libros de la biblioteca"""
        if not self.libros:
            print("No hay libros en la biblioteca")
            return
        
        print(f"\n{'='*60}")
        print(f"LIBROS EN {self.nombre.upper()}")
        print(f"{'='*60}")
        for libro in self.libros.values():
            print(libro)
    
    # MÉTODOS DE USUARIOS 
    
    def registrar_usuario(self, usuario):
        """Registra un nuevo usuario"""
        if usuario.id_usuario in self.usuarios:
            raise ValueError(f"El usuario con ID {usuario.id_usuario} ya existe")
        self.usuarios[usuario.id_usuario] = usuario
        print(f"✓ Usuario registrado: {usuario.nombre}")
    
    def buscar_usuario(self, id_usuario):
        """Busca un usuario por ID"""
        return self.usuarios.get(id_usuario)
    
    def listar_usuarios(self):
        """Lista todos los usuarios"""
        if not self.usuarios:
            print("No hay usuarios registrados")
            return
        
        print(f"\n{'='*60}")
        print("USUARIOS REGISTRADOS")
        print(f"{'='*60}")
        for usuario in self.usuarios.values():
            print(usuario)
            if usuario.libros_prestados:
                print(f"  → Libros prestados: {len(usuario.libros_prestados)}")
    
    #  MÉTODOS DE PRÉSTAMOS 
    
    def prestar_libro(self, isbn, id_usuario):
        """Presta un libro a un usuario"""
        # Validar libro
        libro = self.libros.get(isbn)
        if not libro:
            raise ValueError("El libro no existe")
        if not libro.disponible:
            raise ValueError("El libro no está disponible")
        
        # Validar usuario
        usuario = self.usuarios.get(id_usuario)
        if not usuario:
            raise ValueError("El usuario no existe")
        
        # Realizar préstamo
        fecha_prestamo = datetime.now().strftime("%Y-%m-%d")
        prestamo = Prestamo(isbn, id_usuario, fecha_prestamo)
        
        libro.disponible = False
        usuario.libros_prestados.append(isbn)
        self.prestamos.append(prestamo)
        
        print(f"✓ Préstamo realizado: '{libro.titulo}' a {usuario.nombre}")
        print(f"  Fecha: {fecha_prestamo}")
    
    def devolver_libro(self, isbn, id_usuario):
        """Registra la devolución de un libro"""
        libro = self.libros.get(isbn)
        usuario = self.usuarios.get(id_usuario)
        
        if not libro or not usuario:
            raise ValueError("Libro o usuario no encontrado")
        
        if isbn not in usuario.libros_prestados:
            raise ValueError("Este usuario no tiene prestado ese libro")
        
        # Registrar devolución
        fecha_devolucion = datetime.now().strftime("%Y-%m-%d")
        for prestamo in self.prestamos:
            if prestamo.isbn == isbn and prestamo.id_usuario == id_usuario and not prestamo.fecha_devolucion:
                prestamo.fecha_devolucion = fecha_devolucion
                break
        
        libro.disponible = True
        usuario.libros_prestados.remove(isbn)
        
        print(f"✓ Devolución registrada: '{libro.titulo}' por {usuario.nombre}")
    
    def listar_prestamos_activos(self):
        """Lista todos los préstamos activos"""
        activos = [p for p in self.prestamos if not p.fecha_devolucion]
        
        if not activos:
            print("No hay préstamos activos")
            return
        
        print(f"\n{'='*60}")
        print("PRÉSTAMOS ACTIVOS")
        print(f"{'='*60}")
        for prestamo in activos:
            libro = self.libros[prestamo.isbn]
            usuario = self.usuarios[prestamo.id_usuario]
            print(f"'{libro.titulo}' → {usuario.nombre}")
            print(f"  Fecha préstamo: {prestamo.fecha_prestamo}")
            print()
    
    #  PERSISTENCIA DE DATOS 
    
    def guardar_datos(self):
        """Guarda todos los datos en un archivo JSON"""
        datos = {
            'libros': [libro.to_dict() for libro in self.libros.values()],
            'usuarios': [usuario.to_dict() for usuario in self.usuarios.values()],
            'prestamos': [prestamo.to_dict() for prestamo in self.prestamos]
        }
        
        try:
            with open(self.archivo_datos, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=4, ensure_ascii=False)
            print(f"✓ Datos guardados en {self.archivo_datos}")
        except Exception as e:
            print(f"✗ Error al guardar datos: {e}")
    
    def cargar_datos(self):
        """Carga los datos desde el archivo JSON"""
        if not os.path.exists(self.archivo_datos):
            print("No hay datos guardados previamente")
            return
        
        try:
            with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            # Cargar libros
            for libro_data in datos.get('libros', []):
                libro = Libro.from_dict(libro_data)
                self.libros[libro.isbn] = libro
            
            # Cargar usuarios
            for usuario_data in datos.get('usuarios', []):
                usuario = Usuario.from_dict(usuario_data)
                self.usuarios[usuario.id_usuario] = usuario
            
            # Cargar préstamos
            for prestamo_data in datos.get('prestamos', []):
                prestamo = Prestamo.from_dict(prestamo_data)
                self.prestamos.append(prestamo)
            
            print(f"✓ Datos cargados desde {self.archivo_datos}")
        except Exception as e:
            print(f"✗ Error al cargar datos: {e}")


# MENÚ INTERACTIVO 

def mostrar_menu():
    """Muestra el menú principal"""
    print(f"\n{'='*60}")
    print("SISTEMA DE GESTIÓN DE BIBLIOTECA")
    print(f"{'='*60}")
    print("1. Agregar libro")
    print("2. Buscar libro")
    print("3. Listar todos los libros")
    print("4. Registrar usuario")
    print("5. Listar usuarios")
    print("6. Prestar libro")
    print("7. Devolver libro")
    print("8. Ver préstamos activos")
    print("9. Guardar datos")
    print("10. Cargar datos")
    print("0. Salir")
    print(f"{'='*60}")


def main():
    """Función principal del programa"""
    biblioteca = Biblioteca("Biblioteca Central")
    
    print("\n¡Bienvenido al Sistema de Gestión de Biblioteca!")
    
    # Cargar datos existentes
    biblioteca.cargar_datos()
    
    while True:
        mostrar_menu()
        opcion = input("\nSeleccione una opción: ").strip()
        
        try:
            if opcion == '1':
                # Agregar libro
                print("\n--- AGREGAR LIBRO ---")
                isbn = input("ISBN: ").strip()
                titulo = input("Título: ").strip()
                autor = input("Autor: ").strip()
                año = input("Año: ").strip()
                
                libro = Libro(isbn, titulo, autor, año)
                biblioteca.agregar_libro(libro)
            
            elif opcion == '2':
                # Buscar libro
                print("\n--- BUSCAR LIBRO ---")
                print("1. Por ISBN")
                print("2. Por título")
                print("3. Por autor")
                criterio_opcion = input("Criterio de búsqueda: ").strip()
                
                criterios = {'1': 'isbn', '2': 'titulo', '3': 'autor'}
                criterio = criterios.get(criterio_opcion)
                
                if criterio:
                    valor = input(f"Ingrese {criterio}: ").strip()
                    resultados = biblioteca.buscar_libro(criterio, valor)
                    
                    if resultados:
                        print(f"\nResultados encontrados: {len(resultados)}")
                        for libro in resultados:
                            print(libro)
                    else:
                        print("No se encontraron resultados")
            
            elif opcion == '3':
                # Listar libros
                biblioteca.listar_libros()
            
            elif opcion == '4':
                # Registrar usuario
                print("\n--- REGISTRAR USUARIO ---")
                id_usuario = input("ID de usuario: ").strip()
                nombre = input("Nombre: ").strip()
                email = input("Email: ").strip()
                
                usuario = Usuario(id_usuario, nombre, email)
                biblioteca.registrar_usuario(usuario)
            
            elif opcion == '5':
                # Listar usuarios
                biblioteca.listar_usuarios()
            
            elif opcion == '6':
                # Prestar libro
                print("\n--- PRESTAR LIBRO ---")
                isbn = input("ISBN del libro: ").strip()
                id_usuario = input("ID del usuario: ").strip()
                
                biblioteca.prestar_libro(isbn, id_usuario)
            
            elif opcion == '7':
                # Devolver libro
                print("\n--- DEVOLVER LIBRO ---")
                isbn = input("ISBN del libro: ").strip()
                id_usuario = input("ID del usuario: ").strip()
                
                biblioteca.devolver_libro(isbn, id_usuario)
            
            elif opcion == '8':
                # Ver préstamos activos
                biblioteca.listar_prestamos_activos()
            
            elif opcion == '9':
                # Guardar datos
                biblioteca.guardar_datos()
            
            elif opcion == '10':
                # Cargar datos
                biblioteca.cargar_datos()
            
            elif opcion == '0':
                # Salir
                print("\n¿Desea guardar los datos antes de salir? (s/n): ", end="")
                if input().lower() == 's':
                    biblioteca.guardar_datos()
                print("\n¡Hasta pronto!")
                break
            
            else:
                print("Opción inválida. Intente nuevamente.")
        
        except ValueError as e:
            print(f"✗ Error: {e}")
        except Exception as e:
            print(f"✗ Error inesperado: {e}")


# PUNTO DE ENTRADA 

if __name__ == "__main__":
    main()