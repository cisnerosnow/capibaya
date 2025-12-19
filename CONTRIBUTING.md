# Guía de Contribución

¡Gracias por tu interés en contribuir a Capibaya! Este documento te guiará a través del proceso de contribución.

## Código de Conducta

Este proyecto se adhiere a un código de conducta. Al participar, se espera que mantengas este código. Por favor reporta comportamientos inaceptables.

## ¿Cómo puedo contribuir?

### Reportar Bugs

Antes de crear un reporte de bug, por favor verifica que no exista un issue similar. Si no existe, crea uno nuevo incluyendo:

- **Título descriptivo**: Un título claro y conciso
- **Descripción detallada**: Describe el bug con el mayor detalle posible
- **Pasos para reproducir**: Lista los pasos específicos para reproducir el problema
- **Comportamiento esperado**: Qué esperabas que sucediera
- **Comportamiento actual**: Qué sucedió realmente
- **Capturas de pantalla**: Si es aplicable
- **Entorno**: Sistema operativo, versión de Python, etc.

### Sugerir Mejoras

Las sugerencias de mejoras son bienvenidas. Por favor:

1. Verifica que la funcionalidad no exista ya
2. Crea un issue describiendo:
   - La funcionalidad propuesta
   - Por qué sería útil
   - Ejemplos de uso

### Pull Requests

1. **Fork el repositorio** y crea tu rama desde `main`
   ```bash
   git checkout -b feature/mi-nueva-caracteristica
   ```

2. **Configura tu entorno de desarrollo**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # En Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Haz tus cambios**
   - Escribe código limpio y legible
   - Sigue las convenciones de estilo de Python (PEP 8)
   - Añade comentarios donde sea necesario
   - Actualiza la documentación si es necesario

4. **Prueba tus cambios**
   - Verifica que la aplicación funcione correctamente
   - Prueba las funcionalidades existentes para asegurar que no las rompiste
   - Prueba tu nueva funcionalidad en diferentes escenarios

5. **Commit tus cambios**
   ```bash
   git add .
   git commit -m "Descripción clara de los cambios"
   ```

6. **Push a tu fork**
   ```bash
   git push origin feature/mi-nueva-caracteristica
   ```

7. **Abre un Pull Request**
   - Proporciona una descripción clara de los cambios
   - Referencia cualquier issue relacionado
   - Espera feedback y prepárate para hacer ajustes

## Guías de Estilo

### Estilo de Código Python

- Sigue [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Usa nombres descriptivos para variables y funciones
- Máximo 80-100 caracteres por línea
- Usa docstrings para funciones y clases

Ejemplo:
```python
def scan_port(self, host: str, port: int) -> Tuple[int, bool, Optional[str]]:
    """
    Escanea un puerto específico y trata de identificar el servicio

    Args:
        host: IP o hostname a escanear
        port: Número de puerto a verificar

    Returns:
        Tuple de (puerto, está_abierto, banner/info)
    """
    # Implementación...
```

### Mensajes de Commit

- Usa el tiempo presente ("Agregar característica" no "Agregada característica")
- Usa el modo imperativo ("Mover cursor a..." no "Mueve cursor a...")
- Primera línea: resumen de máximo 50 caracteres
- Línea en blanco después del resumen
- Descripción detallada si es necesario

Ejemplo:
```
Agregar detección de Oracle Database

- Implementar método _detect_oracle()
- Añadir puerto 1521 a la lista de escaneo rápido
- Actualizar documentación con nuevo soporte
```

### Estilo de Documentación

- Usa español correcto con buena gramática
- Sé claro y conciso
- Incluye ejemplos cuando sea apropiado
- Actualiza el README.md si añades nuevas características

## Estructura del Proyecto

```
capibaya/
├── capibaya.py          # Aplicación principal con GUI
├── build.py            # Script de compilación a ejecutable
├── requirements.txt     # Dependencias
├── README.md           # Documentación principal
├── LICENSE             # Licencia MIT
└── CONTRIBUTING.md     # Esta guía
```

## Áreas donde necesitamos ayuda

- 🐛 **Corrección de bugs**: Revisa los issues etiquetados como "bug"
- ✨ **Nuevas características**: Issues etiquetados como "enhancement"
- 📝 **Documentación**: Mejorar README, comentarios, ejemplos
- 🧪 **Testing**: Crear tests unitarios
- 🎨 **UI/UX**: Mejorar la interfaz gráfica
- 🌐 **Internacionalización**: Añadir soporte multiidioma
- 🔒 **Seguridad**: Mejorar validaciones y seguridad

## Nuevas Características Sugeridas

Algunas ideas de características que nos encantaría ver:

- Soporte para más bases de datos (Oracle, DB2, Sybase, etc.)
- Exportar resultados a JSON/CSV/Excel
- Modo de línea de comandos mejorado con argumentos
- Tests automáticos con pytest
- Detección de versiones vulnerables de bases de datos
- Scheduler para escaneos automáticos periódicos
- Notificaciones por email/Slack de hallazgos
- Dashboard web para visualizar resultados

## Proceso de Revisión

1. Al menos un maintainer revisará tu PR
2. Pueden solicitar cambios o mejoras
3. Una vez aprobado, será merged a la rama principal
4. Tu contribución será reconocida en el proyecto

## Reconocimientos

Todos los contribuidores serán añadidos a una sección de agradecimientos en el README.

## Preguntas

Si tienes preguntas, no dudes en:
- Abrir un issue con la etiqueta "question"
- Contactar a los maintainers

¡Gracias por contribuir a Capibaya! 🦫
