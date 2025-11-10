README.md — Arkhé Project

Arkhé es un sistema de exploración psicológica y simbólica que combina encuestas personalizadas con desbloqueo de arquetipos visuales. 

Cada encuesta evalúa al usuario mediante un conjunto de preguntas puntuadas, y al finalizar, se desbloquea un arquetipo asociado a una galería visual. El sistema está diseñado para ser modular, extensible y visualmente impactante.

Funcionalidades principales
- Creación y edición de encuestas con preguntas y respuestas puntuadas
- Asignación de galerías visuales a encuestas
- Desbloqueo automático de arquetipos según el puntaje total
- Visualización de resultados con arquetipo desbloqueado
- Gestión de usuarios, roles y permisos
- Sistema de respuestas persistentes para análisis posterior

Estructura de modelos
- Gallery: colección visual de arquetipos
- Archetype: entidad simbólica con valor numérico y atributos visuales
- Survey: encuesta tomada por un usuario, asociada a una galería
- Question / Answer: componentes de la encuesta con puntajes
- SurveyResponse: registro de respuestas individuales por usuario

Instalación

1. Clonar el repositorio

- git clone https://github.com/tu_usuario/arkhe_project.git
- cd arkhe_project

2. Crear entorno virtual

- python -m venv venv
- source venv/bin/activate      # Linux/Mac
- venv\Scripts\activate         # Windows

3. Instalar dependencias

- pip install -r requirements.txt
- python manage.py migrate
- python manage.py makemigrations

4. Ejecutar el proyecto

- python manage.py runserver

Créditos y autoría:
Este proyecto fue desarrollado por Manuel J Palavecino, como parte de la materia Metodología de Diseño de Sistemas de la Universidad del CEMA. Podés usarlo, modificarlo y compartirlo libremente para fines educativos.
