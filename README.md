# Capibaya - Database Tools Suite 🦫

<p align="center">
  <img src="logo.png" alt="Capibaya Logo" width="160"/>
</p>

[![Python Version](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com)

Suite de herramientas para diagnóstico y testing de bases de datos, con interfaz gráfica intuitiva. Ideal para descubrir, identificar y probar conexiones a bases de datos en tu infraestructura local.

## Herramientas Incluidas

### 1. 🔍 Database Scanner
Escanea servidores específicos para detectar automáticamente qué tipo de base de datos está corriendo.

**Características:**
- Escaneo automático de puertos comunes de bases de datos
- Detección inteligente de MySQL/MariaDB, PostgreSQL, MongoDB, Redis, SQL Server y más
- Modo rápido (5 puertos más comunes) o completo (20+ puertos)
- Captura de banners y versiones de servicios
- Recomendaciones basadas en los resultados

### 2. 🌐 Network Scanner (NUEVO!)
Escanea toda tu red local automáticamente para encontrar hosts con bases de datos.

**Características:**
- **Protección contra redes públicas**: Solo permite escanear redes privadas (RFC 1918)
- Detección automática de tu red local
- Escaneo paralelo de hasta 254 hosts
- Detecta hosts activos antes de escanear puertos
- Muestra qué IPs tienen bases de datos corriendo
- Genera inventario completo de tu red

**Redes permitidas (solo privadas):**
- 192.168.0.0/16 (192.168.x.x)
- 10.0.0.0/8 (10.x.x.x)
- 172.16.0.0/12 (172.16-31.x.x)

### 3. 🔌 MySQL Connection Tester
Prueba conexiones a servidores MySQL/MariaDB con credenciales específicas.

**Características:**
- Interfaz gráfica intuitiva
- Prueba de conexión a servidores MySQL remotos
- Validación de credenciales
- Mensajes claros de éxito o error
- Muestra información del servidor MySQL y versión

## Requisitos

- Python 3.7 o superior
- pip (gestor de paquetes de Python)

## Instalación

### Opción 1: Instalación estándar

1. Clona el repositorio:
```bash
git clone https://github.com/TU_USUARIO/capibaya.git
cd capibaya
```

2. (Recomendado) Crea un entorno virtual:
```bash
python -m venv .venv

# En Windows:
.venv\Scripts\activate

# En Linux/macOS:
source .venv/bin/activate
```

3. Instala las dependencias:
```bash
pip install -r requirements.txt
```

### Opción 2: Instalación rápida (sin entorno virtual)

```bash
git clone https://github.com/TU_USUARIO/capibaya.git
cd capibaya
pip install -r requirements.txt
python capibaya.py
```

## Uso

Ejecuta la aplicación principal:
```bash
python capibaya.py
```

La aplicación se abrirá con tres pestañas:
- **🔍 Database Scanner**: Para detectar bases de datos en un host específico
- **🌐 Network Scanner**: Para escanear toda tu red local automáticamente
- **🔌 Connection Tester**: Para probar conexiones MySQL

## Guía de Uso

### 🔍 Database Scanner

1. Ingresa la IP o hostname del servidor
2. Selecciona el tipo de escaneo:
   - **Rápido**: Escanea los 5 puertos más comunes (MySQL, PostgreSQL, SQL Server, MongoDB, Redis)
   - **Completo**: Escanea 20+ puertos de diferentes bases de datos
3. Ajusta el timeout si es necesario (2 segundos por defecto)
4. Presiona "Iniciar Escaneo"

El scanner te mostrará:
- Qué puertos están abiertos
- Qué tipo de base de datos está corriendo
- Versión detectada del servicio
- Recomendaciones de próximos pasos

**Caso de uso típico:**
Tu amigo tiene un servidor con una base de datos pero no sabe qué tipo es. Usa el scanner en modo rápido para identificarla en segundos.

### 🌐 Network Scanner

1. Click en "🔍 Detectar Red Local Automáticamente" (detecta tu red: 192.168.1.0/24, 10.0.1.0/24, etc.)
   - O ingresa manualmente una red en formato CIDR (ej: 192.168.1.0/24)
2. Presiona "🌐 Escanear Red"
3. El scanner:
   - Verifica que la red sea privada (bloquea redes públicas por seguridad)
   - Busca hosts activos en la red (hasta 254 IPs)
   - Escanea puertos de bases de datos en hosts activos
   - Muestra un inventario de todos los hosts con bases de datos

**Salida del scanner:**
- Lista de IPs con bases de datos
- Tipo de base de datos en cada IP
- Puerto y versión detectada
- Resumen total de hosts y servicios

**Caso de uso típico:**
Tienes una red de oficina y quieres saber dónde están todas las bases de datos. El Network Scanner te da un inventario completo en minutos.

**Seguridad:**
- ⛔ **Bloqueado**: Redes públicas de Internet
- ✅ **Permitido**: Solo redes locales privadas (192.168.x.x, 10.x.x.x, 172.16-31.x.x)

### 🔌 MySQL Connection Tester

**Campos de la aplicación:**
- **Host/IP**: Dirección IP o hostname del servidor MySQL
- **Puerto**: Puerto del servidor MySQL (por defecto: 3306)
- **Usuario**: Nombre de usuario de MySQL
- **Contraseña**: Contraseña del usuario
- **Database**: (Opcional) Nombre de la base de datos específica

Haz clic en "Probar Conexión" para verificar la conectividad.

## Ejemplo de uso

1. Ingresa la IP del servidor: `192.168.1.100`
2. Puerto por defecto: `3306`
3. Usuario: `mi_usuario`
4. Contraseña: `mi_contraseña`
5. Database: `mi_base_datos` (opcional)
6. Presiona "Probar Conexión"

## Mensajes

- ✓ **Conexión exitosa**: Muestra la versión de MySQL y detalles de conexión
- ✗ **Conexión fallida**: Muestra el error específico (credenciales incorrectas, servidor no accesible, etc.)

## Dependencias

- `pymysql`: Librería para conectarse a MySQL desde Python
- `tkinter`: Incluido con Python para interfaces gráficas

## Bases de Datos Soportadas (Scanner)

El scanner puede detectar:
- MySQL/MariaDB (puerto 3306)
- PostgreSQL (puertos 5432, 5433)
- Microsoft SQL Server (puerto 1433)
- MongoDB (puerto 27017)
- Redis (puerto 6379)
- Oracle (puerto 1521)
- CouchDB (puerto 5984)
- Cassandra (puertos 9042, 7000, 7001)
- ArangoDB (puerto 8529)
- RethinkDB (puerto 28015)
- Firebird (puerto 3050)
- IBM DB2 (puerto 50000)
- InfluxDB (puerto 8086)
- Elasticsearch (puerto 9200)
- Y más...

## Flujos de Trabajo Típicos

### Escenario 1: Servidor con base de datos desconocida

**Tu amigo tiene un servidor pero no sabe qué base de datos tiene**

1. **Identificar el tipo de base de datos:**
   - Ejecuta `python capibaya.py`
   - En la pestaña "🔍 Database Scanner":
     - Ingresa la IP del servidor (ej: 192.168.1.50)
     - Selecciona "Escaneo Rápido"
     - Presiona "Iniciar Escaneo"
   - El scanner te dirá qué base de datos está corriendo (ej: MySQL 8.0.32)

2. **Probar conexión con credenciales:**
   - Si detectó MySQL/MariaDB, cambia a la pestaña "🔌 Connection Tester"
   - Ingresa la IP, puerto (3306), usuario y contraseña
   - Prueba la conexión

3. **Conectar con cliente apropiado:**
   - Una vez identificado el tipo y probada la conexión, usa el cliente apropiado:
     - MySQL/MariaDB: MySQL Workbench, phpMyAdmin, DBeaver
     - PostgreSQL: pgAdmin, DBeaver
     - MongoDB: MongoDB Compass
     - etc.

### Escenario 2: Inventario de bases de datos en red local

**Quieres saber qué bases de datos hay en tu red de oficina**

1. **Escanear la red completa:**
   - Ejecuta `python capibaya.py`
   - Ve a la pestaña "🌐 Network Scanner"
   - Click en "🔍 Detectar Red Local Automáticamente"
   - Presiona "🌐 Escanear Red"

2. **Revisar resultados:**
   - El scanner te mostrará todas las IPs con bases de datos
   - Ejemplo de salida:
     ```
     📍 Host: 192.168.1.10
        🔓 Puerto 3306 - MySQL 8.0.28

     📍 Host: 192.168.1.25
        🔓 Puerto 5432 - PostgreSQL 14.2

     📍 Host: 192.168.1.50
        🔓 Puerto 27017 - MongoDB 5.0
     ```

3. **Documentar y analizar:**
   - Crea un inventario de las IPs encontradas
   - Usa Database Scanner o Connection Tester para análisis detallado de cada host
   - Actualiza tu documentación de infraestructura

## Solución de problemas

### Error: No module named 'pymysql'
```bash
pip install pymysql
```

### El scanner no encuentra nada
- Verifica que la IP del servidor sea correcta
- Asegúrate de que los puertos no estén bloqueados por firewall
- Intenta con el escaneo "Completo" si el rápido no encuentra nada
- La base de datos podría estar usando un puerto no estándar
- Prueba hacer ping al servidor primero: `ping <ip>`

### Error: Connection timeout (Connection Tester)
- Verifica que la IP del servidor sea correcta
- Asegúrate de que el puerto esté abierto
- Revisa el firewall del servidor
- Usa el scanner primero para confirmar que el puerto está abierto

### Error: Access denied (Connection Tester)
- Verifica las credenciales (usuario y contraseña)
- Confirma que el usuario tenga permisos de acceso remoto
- En MySQL, verifica que el usuario pueda conectarse desde tu IP:
  ```sql
  GRANT ALL PRIVILEGES ON *.* TO 'usuario'@'%' IDENTIFIED BY 'contraseña';
  FLUSH PRIVILEGES;
  ```

### El scanner tarda mucho (Database Scanner)
- Reduce el timeout en la configuración
- Usa el modo "Rápido" en lugar de "Completo"
- Verifica la conectividad de red con el servidor

### El Network Scanner no encuentra mi red
- Asegúrate de estar conectado a la red (WiFi o Ethernet)
- Intenta ingresar la red manualmente en formato CIDR (ej: 192.168.1.0/24)
- Verifica que tu red sea privada (192.168.x.x, 10.x.x.x, 172.16-31.x.x)

### "Red Pública Bloqueada" en Network Scanner
- Esto es una protección de seguridad
- Solo puedes escanear redes privadas locales
- Verifica que ingresaste la red correctamente (debe ser 192.168.x.x, 10.x.x.x o 172.16-31.x.x)

### Network Scanner encuentra pocos hosts
- Algunos hosts pueden tener firewall activo
- Reduce el timeout para escaneos más rápidos (pero menos precisos)
- Las bases de datos pueden estar en puertos no estándar

## Características de Seguridad

- Las credenciales no se almacenan en ningún lugar
- Las conexiones usan timeout para evitar bloqueos
- Los scanners solo leen información, no modifican nada
- **Network Scanner**: Protección estricta contra escaneo de redes públicas
  - Solo permite redes privadas RFC 1918
  - Bloquea automáticamente IPs públicas de Internet
  - Validación de rangos antes de escanear
- Ideal para diagnóstico de infraestructura propia

## Casos de Uso

1. **Diagnóstico de servidor heredado**: Identificar qué base de datos dejó instalada el administrador anterior
2. **Inventario automático de red**: Descubrir todas las bases de datos en tu red local en minutos
3. **Auditoría de seguridad**: Identificar servicios expuestos en tu red interna
4. **Migración de sistemas**: Identificar versiones exactas antes de migrar
5. **Troubleshooting**: Verificar que los servicios estén corriendo en los puertos esperados
6. **Documentación de infraestructura**: Generar inventario completo de bases de datos
7. **Onboarding de nuevos empleados**: Mostrar dónde están los recursos de datos
8. **Disaster recovery planning**: Mapear todos los puntos de datos críticos

## Contribuciones

¡Las contribuciones son bienvenidas! Si tienes ideas, encuentras bugs o quieres agregar nuevas funcionalidades:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/NuevaCaracteristica`)
3. Commit tus cambios (`git commit -m 'Agregar nueva característica'`)
4. Push a la rama (`git push origin feature/NuevaCaracteristica`)
5. Abre un Pull Request

## Seguridad

Este software está diseñado para uso en redes privadas locales. Por favor úsalo de manera responsable:

- ✅ En tu propia infraestructura
- ✅ En redes privadas con autorización
- ✅ Para diagnóstico y auditoría de seguridad autorizada
- ❌ NO escanear redes públicas sin autorización
- ❌ NO usar para acceso no autorizado a sistemas

## Roadmap

- [ ] Soporte para más tipos de bases de datos (Oracle, DB2, etc.)
- [ ] Exportar resultados a JSON/CSV
- [ ] Modo de escaneo silencioso (sin GUI)
- [ ] Detección de versiones vulnerables
- [ ] Integración con herramientas de monitoreo

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

## Autor

Desarrollado con ❤️ para la comunidad de administradores de bases de datos y DevOps.

## Soporte

Si encuentras útil este proyecto, considera:
- ⭐ Darle una estrella en GitHub
- 🐛 Reportar bugs en la sección de Issues
- 💡 Sugerir nuevas características
- 🤝 Contribuir al código
