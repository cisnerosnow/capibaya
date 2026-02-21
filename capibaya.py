import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import pymysql
from pymysql import Error
import socket
import struct
import ipaddress
from typing import Dict, List, Optional, Tuple, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import os
from PIL import Image, ImageTk


# ==================== DATABASE SCANNER ====================

class DatabaseScanner:
    """Scanner de bases de datos que detecta servicios en puertos comunes"""

    # Puertos comunes de bases de datos
    DB_PORTS = {
        3306: "MySQL/MariaDB",
        5432: "PostgreSQL",
        1433: "Microsoft SQL Server",
        1521: "Oracle",
        27017: "MongoDB",
        6379: "Redis",
        5984: "CouchDB",
        9042: "Cassandra",
        8529: "ArangoDB",
        7000: "Cassandra (cluster)",
        7001: "Cassandra (SSL)",
        28015: "RethinkDB",
        3050: "Firebird",
        50000: "DB2",
        1583: "Informix",
        8086: "InfluxDB",
        9200: "Elasticsearch",
        5433: "PostgreSQL (alternativo)",
        33060: "MySQL X Protocol",
    }

    def __init__(self, timeout: float = 2.0):
        self.timeout = timeout

    def scan_port(self, host: str, port: int) -> Tuple[int, bool, Optional[str]]:
        """
        Escanea un puerto específico y trata de identificar el servicio
        Returns: Tuple de (puerto, está_abierto, banner/info)
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((host, port))

            if result == 0:
                banner = self._get_banner(sock, port)
                sock.close()
                return (port, True, banner)
            else:
                sock.close()
                return (port, False, None)

        except socket.gaierror:
            return (port, False, "Error: No se pudo resolver el host")
        except socket.timeout:
            return (port, False, "Timeout")
        except Exception as e:
            return (port, False, f"Error: {str(e)}")

    def _get_banner(self, sock: socket.socket, port: int) -> Optional[str]:
        """Intenta capturar el banner o identificar el servicio en el puerto"""
        try:
            if port == 3306:  # MySQL
                return self._detect_mysql(sock)
            elif port == 5432:  # PostgreSQL
                return self._detect_postgres(sock)
            elif port == 27017:  # MongoDB
                return self._detect_mongodb(sock)
            elif port == 6379:  # Redis
                return self._detect_redis(sock)
            elif port == 1433:  # SQL Server
                return self._detect_sqlserver(sock)
            else:
                sock.settimeout(1.0)
                try:
                    banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                    if banner:
                        return banner[:200]
                except:
                    pass
                return "Puerto abierto (servicio no identificado)"

        except Exception as e:
            return f"Puerto abierto (error al identificar: {str(e)[:50]})"

    def _detect_mysql(self, sock: socket.socket) -> str:
        """Detecta servidor MySQL/MariaDB"""
        try:
            sock.settimeout(2.0)
            data = sock.recv(1024)
            if len(data) > 5:
                protocol_version = data[4]
                version_end = data.find(b'\x00', 5)
                if version_end > 5:
                    version = data[5:version_end].decode('utf-8', errors='ignore')
                    if 'MariaDB' in version:
                        return f"MariaDB {version}"
                    else:
                        return f"MySQL {version}"
            return "MySQL/MariaDB detectado"
        except:
            return "MySQL/MariaDB (probablemente)"

    def _detect_postgres(self, sock: socket.socket) -> str:
        """Detecta servidor PostgreSQL"""
        try:
            sock.settimeout(2.0)
            ssl_request = struct.pack('>I', 8) + struct.pack('>I', 80877103)
            sock.send(ssl_request)
            response = sock.recv(1)
            if response == b'S':
                return "PostgreSQL (SSL soportado)"
            elif response == b'N':
                return "PostgreSQL (SSL no soportado)"
            return "PostgreSQL detectado"
        except:
            return "PostgreSQL (probablemente)"

    def _detect_mongodb(self, sock: socket.socket) -> str:
        """Detecta servidor MongoDB"""
        return "MongoDB detectado"

    def _detect_redis(self, sock: socket.socket) -> str:
        """Detecta servidor Redis"""
        try:
            sock.settimeout(2.0)
            sock.send(b"PING\r\n")
            response = sock.recv(1024).decode('utf-8', errors='ignore')
            if 'PONG' in response or '+PONG' in response:
                sock.send(b"INFO server\r\n")
                info = sock.recv(4096).decode('utf-8', errors='ignore')
                for line in info.split('\n'):
                    if 'redis_version' in line:
                        version = line.split(':')[1].strip()
                        return f"Redis {version}"
                return "Redis detectado"
            return "Redis (probablemente)"
        except:
            return "Redis (probablemente)"

    def _detect_sqlserver(self, sock: socket.socket) -> str:
        """Detecta Microsoft SQL Server"""
        return "Microsoft SQL Server detectado"

    def scan_host(self, host: str, ports: Optional[List[int]] = None,
                  max_workers: int = 10) -> Dict[int, Tuple[bool, str, str]]:
        """
        Escanea todos los puertos especificados (o todos los conocidos) en un host
        Returns: Dict con puerto como key y (abierto, servicio_esperado, info_detectada) como value
        """
        if ports is None:
            ports = list(self.DB_PORTS.keys())

        results = {}

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_port = {
                executor.submit(self.scan_port, host, port): port
                for port in ports
            }

            for future in as_completed(future_to_port):
                port = future_to_port[future]
                try:
                    port_num, is_open, banner = future.result()
                    expected_service = self.DB_PORTS.get(port_num, "Desconocido")
                    results[port_num] = (is_open, expected_service, banner)
                except Exception as e:
                    results[port] = (False, self.DB_PORTS.get(port, "Desconocido"),
                                   f"Error: {str(e)}")

        return results

    def quick_scan(self, host: str) -> Dict[int, Tuple[bool, str, str]]:
        """Escaneo rápido de los puertos más comunes"""
        common_ports = [3306, 5432, 1433, 27017, 6379]
        return self.scan_host(host, common_ports, max_workers=5)

    def full_scan(self, host: str) -> Dict[int, Tuple[bool, str, str]]:
        """Escaneo completo de todos los puertos de bases de datos conocidos"""
        return self.scan_host(host, None, max_workers=20)


# ==================== NETWORK SCANNER ====================

class NetworkScanner:
    """Scanner de red local para detectar hosts con bases de datos"""

    # Rangos de IP privadas según RFC 1918
    PRIVATE_RANGES = [
        ipaddress.ip_network('10.0.0.0/8'),
        ipaddress.ip_network('172.16.0.0/12'),
        ipaddress.ip_network('192.168.0.0/16'),
        ipaddress.ip_network('127.0.0.0/8'),  # Localhost
    ]

    def __init__(self, timeout: float = 0.5):
        self.timeout = timeout
        self.db_scanner = DatabaseScanner(timeout=1.0)

    def is_private_ip(self, ip: str) -> bool:
        """Verifica si una IP es privada (local)"""
        try:
            ip_obj = ipaddress.ip_address(ip)
            return any(ip_obj in network for network in self.PRIVATE_RANGES)
        except ValueError:
            return False

    def get_local_network(self) -> Optional[str]:
        """Detecta la red local del sistema"""
        try:
            # Obtener IP local conectándose a un servidor externo (sin enviar datos)
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1)
            # Usar Google DNS solo para obtener la IP local, no se envía nada
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            # Convertir a red /24
            ip_parts = local_ip.split('.')
            network = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"

            # Verificar que sea privada
            if self.is_private_ip(local_ip):
                return network
            return None
        except:
            return None

    def is_host_alive(self, ip: str) -> bool:
        """Verifica si un host está activo (ping básico usando socket)"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            # Intentar conectar a puerto común (puede estar cerrado pero host activo)
            result = sock.connect_ex((ip, 445))  # Puerto SMB común
            sock.close()
            # Si el host responde (aunque sea con rechazo), está activo
            return result != socket.error
        except:
            return False

    def scan_network(self, network: str, ports: Optional[List[int]] = None,
                    max_workers: int = 50, progress_callback=None) -> Dict[str, Dict]:
        """
        Escanea una red local buscando hosts con bases de datos

        Args:
            network: Red en formato CIDR (ej: "192.168.1.0/24")
            ports: Puertos a escanear, por defecto los más comunes
            max_workers: Número de threads paralelos
            progress_callback: Función para reportar progreso

        Returns:
            Dict con IPs como keys y resultados del escaneo como values
        """
        # Validar que sea red privada
        try:
            net = ipaddress.ip_network(network)
            if not any(net.overlaps(private) for private in self.PRIVATE_RANGES):
                raise ValueError("Solo se permiten redes privadas (192.168.x.x, 10.x.x.x, 172.16-31.x.x)")
        except Exception as e:
            raise ValueError(f"Red inválida: {str(e)}")

        if ports is None:
            ports = [3306, 5432, 1433, 27017, 6379]  # Puertos más comunes

        results = {}
        hosts = list(net.hosts())
        total_hosts = len(hosts)

        # Escanear hosts activos primero
        active_hosts = []

        def check_host(ip_obj):
            ip = str(ip_obj)
            if progress_callback:
                progress_callback(f"Verificando host {ip}...")

            # Verificar si el host está activo probando un puerto común
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.timeout)
                result = sock.connect_ex((ip, 445))  # SMB
                sock.close()
                if result == 0 or result == 10061:  # Conexión exitosa o rechazada (host activo)
                    return ip
            except:
                pass

            # Probar también puerto 80 (HTTP)
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.timeout)
                result = sock.connect_ex((ip, 80))
                sock.close()
                if result == 0 or result == 10061:
                    return ip
            except:
                pass

            return None

        # Buscar hosts activos en paralelo
        if progress_callback:
            progress_callback(f"Buscando hosts activos en {network}...")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_ip = {executor.submit(check_host, ip): ip for ip in hosts}

            for future in as_completed(future_to_ip):
                result = future.result()
                if result:
                    active_hosts.append(result)

        if progress_callback:
            progress_callback(f"Encontrados {len(active_hosts)} hosts activos. Escaneando bases de datos...")

        # Escanear puertos de bases de datos en hosts activos
        for ip in active_hosts:
            if progress_callback:
                progress_callback(f"Escaneando bases de datos en {ip}...")

            db_results = self.db_scanner.scan_host(ip, ports, max_workers=5)
            open_ports = {port: info for port, info in db_results.items() if info[0]}

            if open_ports:
                results[ip] = {
                    'active': True,
                    'databases': open_ports
                }

        return results

    def quick_scan_local_network(self, progress_callback=None) -> Dict[str, Dict]:
        """Escaneo rápido de la red local detectada automáticamente"""
        network = self.get_local_network()
        if not network:
            raise ValueError("No se pudo detectar la red local")

        return self.scan_network(network, ports=[3306, 5432, 1433, 27017, 6379],
                                max_workers=30, progress_callback=progress_callback)


# ==================== GUI TABS ====================

class ScannerTab:
    """Pestaña del Scanner de Bases de Datos"""

    def __init__(self, parent):
        self.parent = parent
        self.scanning = False

        # Frame principal
        main_frame = ttk.Frame(parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = tk.Label(main_frame, text="🔍 Database Scanner",
                              font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))

        # Frame de input
        input_frame = ttk.LabelFrame(main_frame, text="Configuración de Escaneo", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        # Host/IP
        host_frame = ttk.Frame(input_frame)
        host_frame.pack(fill=tk.X, pady=5)
        ttk.Label(host_frame, text="Host/IP:", font=('Arial', 10), width=15).pack(side=tk.LEFT)
        self.host_entry = ttk.Entry(host_frame, width=40)
        self.host_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.host_entry.insert(0, "localhost")

        # Tipo de escaneo
        scan_type_frame = ttk.Frame(input_frame)
        scan_type_frame.pack(fill=tk.X, pady=5)
        ttk.Label(scan_type_frame, text="Tipo de escaneo:", font=('Arial', 10), width=15).pack(side=tk.LEFT)

        self.scan_type = tk.StringVar(value="quick")
        ttk.Radiobutton(scan_type_frame, text="Rápido (5 puertos comunes)",
                       variable=self.scan_type, value="quick").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(scan_type_frame, text="Completo (20+ puertos)",
                       variable=self.scan_type, value="full").pack(side=tk.LEFT)

        # Timeout
        timeout_frame = ttk.Frame(input_frame)
        timeout_frame.pack(fill=tk.X, pady=5)
        ttk.Label(timeout_frame, text="Timeout (seg):", font=('Arial', 10), width=15).pack(side=tk.LEFT)
        self.timeout_entry = ttk.Entry(timeout_frame, width=10)
        self.timeout_entry.pack(side=tk.LEFT, padx=5)
        self.timeout_entry.insert(0, "2.0")

        # Botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)

        self.scan_button = tk.Button(
            button_frame,
            text="🔍 Iniciar Escaneo",
            command=self.start_scan,
            bg="#4CAF50",
            fg="white",
            font=('Arial', 11, 'bold'),
            cursor="hand2",
            padx=20,
            pady=10
        )
        self.scan_button.pack(side=tk.LEFT, padx=5)

        self.clear_button = tk.Button(
            button_frame,
            text="🗑 Limpiar",
            command=self.clear_results,
            bg="#f44336",
            fg="white",
            font=('Arial', 11, 'bold'),
            cursor="hand2",
            padx=20,
            pady=10
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)

        # Barra de progreso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)

        # Área de resultados
        result_frame = ttk.LabelFrame(main_frame, text="Resultados del Escaneo", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=15,
            font=('Courier', 9),
            wrap=tk.WORD
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # Tags para colores
        self.result_text.tag_config('header', foreground='blue', font=('Courier', 10, 'bold'))
        self.result_text.tag_config('success', foreground='green', font=('Courier', 9, 'bold'))
        self.result_text.tag_config('error', foreground='red')
        self.result_text.tag_config('warning', foreground='orange')
        self.result_text.tag_config('info', foreground='navy')

    def append_text(self, text, tag=None):
        """Añade texto al área de resultados"""
        self.result_text.insert(tk.END, text, tag)
        self.result_text.see(tk.END)
        self.result_text.update()

    def clear_results(self):
        """Limpia el área de resultados"""
        self.result_text.delete(1.0, tk.END)

    def start_scan(self):
        """Inicia el escaneo en un thread separado"""
        if self.scanning:
            messagebox.showwarning("Escaneo en progreso", "Ya hay un escaneo en progreso")
            return

        host = self.host_entry.get().strip()
        if not host:
            messagebox.showerror("Error", "Por favor ingresa un host o IP")
            return

        try:
            timeout = float(self.timeout_entry.get())
            if timeout <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El timeout debe ser un número mayor a 0")
            return

        self.scanning = True
        self.scan_button.config(state='disabled')
        self.clear_results()
        self.progress.start(10)

        thread = threading.Thread(target=self.run_scan, args=(host, timeout))
        thread.daemon = True
        thread.start()

    def run_scan(self, host: str, timeout: float):
        """Ejecuta el escaneo (se ejecuta en thread separado)"""
        try:
            self.append_text("="*70 + "\n", 'header')
            self.append_text("🦫 CAPIBAYA DATABASE SCANNER\n", 'header')
            self.append_text("="*70 + "\n\n", 'header')

            self.append_text(f"📡 Escaneando host: {host}\n", 'info')
            self.append_text(f"⏱  Timeout: {timeout} segundos\n", 'info')
            self.append_text(f"🔍 Tipo: {self.scan_type.get()}\n\n", 'info')

            scanner = DatabaseScanner(timeout=timeout)

            if self.scan_type.get() == "full":
                self.append_text("Escaneando todos los puertos conocidos...\n\n")
                results = scanner.full_scan(host)
            else:
                self.append_text("Escaneando puertos más comunes (3306, 5432, 1433, 27017, 6379)...\n\n")
                results = scanner.quick_scan(host)

            open_ports = {port: info for port, info in results.items() if info[0]}
            closed_ports = {port: info for port, info in results.items() if not info[0]}

            if open_ports:
                self.append_text("="*70 + "\n", 'header')
                self.append_text(f"✅ PUERTOS ABIERTOS ENCONTRADOS: {len(open_ports)}\n", 'success')
                self.append_text("="*70 + "\n\n", 'header')

                for port, (is_open, expected, detected) in sorted(open_ports.items()):
                    self.append_text(f"🔓 Puerto {port}\n", 'success')
                    self.append_text(f"   📋 Servicio esperado: {expected}\n")
                    self.append_text(f"   🔍 Detectado: {detected}\n\n")

                self.append_text("="*70 + "\n", 'header')
                self.append_text("📊 RESUMEN Y RECOMENDACIÓN\n", 'header')
                self.append_text("="*70 + "\n\n", 'header')

                db_found = None
                for port, (_, expected, detected) in sorted(open_ports.items()):
                    if "MySQL" in detected or "MariaDB" in detected:
                        db_found = "MySQL/MariaDB"
                        break
                    elif "PostgreSQL" in detected:
                        db_found = "PostgreSQL"
                        break
                    elif "MongoDB" in detected:
                        db_found = "MongoDB"
                        break
                    elif "SQL Server" in detected:
                        db_found = "Microsoft SQL Server"
                        break
                    elif "Redis" in detected:
                        db_found = "Redis"
                        break

                if db_found:
                    self.append_text(f"💡 Base de datos detectada: {db_found}\n\n", 'success')
                    self.append_text("📝 Próximos pasos sugeridos:\n")
                    self.append_text("   1. Verifica las credenciales con el administrador\n")
                    if db_found == "MySQL/MariaDB":
                        self.append_text("   2. Usa la pestaña 'Connection Tester' para probar la conexión\n")
                    else:
                        self.append_text("   2. Usa un cliente apropiado para este tipo de DB\n")
                    self.append_text("   3. Haz un backup antes de hacer cambios\n")
                else:
                    self.append_text("⚠️  No se pudo identificar el tipo específico\n", 'warning')
                    self.append_text("   Puede requerir credenciales para identificación completa\n\n")

            else:
                self.append_text("="*70 + "\n", 'header')
                self.append_text("❌ NO SE ENCONTRARON BASES DE DATOS\n", 'error')
                self.append_text("="*70 + "\n\n", 'header')
                self.append_text("Posibles razones:\n", 'warning')
                self.append_text("   • La base de datos usa un puerto no estándar\n")
                self.append_text("   • El firewall está bloqueando las conexiones\n")
                self.append_text("   • La base de datos no está corriendo\n")
                self.append_text("   • El host/IP es incorrecto\n\n")

            if closed_ports and self.scan_type.get() == "full":
                self.append_text("\n" + "-"*70 + "\n")
                self.append_text(f"❌ Puertos cerrados ({len(closed_ports)}):\n", 'error')
                self.append_text("-"*70 + "\n")
                for port, (_, expected, _) in sorted(closed_ports.items()):
                    self.append_text(f"   {port} ({expected})\n")

            self.append_text("\n" + "="*70 + "\n", 'header')
            self.append_text("✅ Escaneo completado\n", 'success')
            self.append_text("="*70 + "\n", 'header')

        except Exception as e:
            self.append_text(f"\n❌ ERROR: {str(e)}\n", 'error')
            messagebox.showerror("Error", f"Error durante el escaneo:\n{str(e)}")

        finally:
            self.scanning = False
            self.progress.stop()
            self.scan_button.config(state='normal')


class ConnectionTesterTab:
    """Pestaña del Connection Tester de MySQL"""

    def __init__(self, parent):
        self.parent = parent

        # Frame principal
        main_frame = ttk.Frame(parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = tk.Label(main_frame, text="🔌 MySQL Connection Tester",
                              font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))

        # Frame de inputs
        input_frame = ttk.LabelFrame(main_frame, text="Datos de Conexión", padding="15")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        # Campo Host/IP
        host_frame = ttk.Frame(input_frame)
        host_frame.pack(fill=tk.X, pady=5)
        ttk.Label(host_frame, text="Host/IP:", font=('Arial', 10), width=18).pack(side=tk.LEFT)
        self.host_entry = ttk.Entry(host_frame, width=35)
        self.host_entry.pack(side=tk.LEFT, padx=5)

        # Campo Puerto
        port_frame = ttk.Frame(input_frame)
        port_frame.pack(fill=tk.X, pady=5)
        ttk.Label(port_frame, text="Puerto:", font=('Arial', 10), width=18).pack(side=tk.LEFT)
        self.port_entry = ttk.Entry(port_frame, width=35)
        self.port_entry.insert(0, "3306")
        self.port_entry.pack(side=tk.LEFT, padx=5)

        # Campo Usuario
        user_frame = ttk.Frame(input_frame)
        user_frame.pack(fill=tk.X, pady=5)
        ttk.Label(user_frame, text="Usuario:", font=('Arial', 10), width=18).pack(side=tk.LEFT)
        self.user_entry = ttk.Entry(user_frame, width=35)
        self.user_entry.pack(side=tk.LEFT, padx=5)

        # Campo Contraseña
        pass_frame = ttk.Frame(input_frame)
        pass_frame.pack(fill=tk.X, pady=5)
        ttk.Label(pass_frame, text="Contraseña:", font=('Arial', 10), width=18).pack(side=tk.LEFT)
        self.password_entry = ttk.Entry(pass_frame, width=35, show="*")
        self.password_entry.pack(side=tk.LEFT, padx=5)

        # Campo Base de Datos (opcional)
        db_frame = ttk.Frame(input_frame)
        db_frame.pack(fill=tk.X, pady=5)
        ttk.Label(db_frame, text="Database (opcional):", font=('Arial', 10), width=18).pack(side=tk.LEFT)
        self.database_entry = ttk.Entry(db_frame, width=35)
        self.database_entry.pack(side=tk.LEFT, padx=5)

        # Botón de conexión
        self.connect_button = tk.Button(
            main_frame,
            text="🔌 Probar Conexión",
            command=self.test_connection,
            bg="#4CAF50",
            fg="white",
            font=('Arial', 11, 'bold'),
            cursor="hand2",
            padx=20,
            pady=10
        )
        self.connect_button.pack(pady=20)

        # Área de resultado
        result_frame = ttk.LabelFrame(main_frame, text="Resultado", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=12,
            font=('Courier', 9),
            wrap=tk.WORD
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # Tags para colores
        self.result_text.tag_config('success', foreground='green', font=('Courier', 9, 'bold'))
        self.result_text.tag_config('error', foreground='red', font=('Courier', 9, 'bold'))

    def test_connection(self):
        """Prueba la conexión a la base de datos MySQL"""
        host = self.host_entry.get().strip()
        port = self.port_entry.get().strip()
        user = self.user_entry.get().strip()
        password = self.password_entry.get()
        database = self.database_entry.get().strip()

        # Validar campos requeridos
        if not host or not user or not password:
            messagebox.showerror("Error", "Por favor completa Host, Usuario y Contraseña")
            return

        # Validar puerto
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror("Error", "El puerto debe ser un número")
            return

        # Limpiar resultado anterior
        self.result_text.delete(1.0, tk.END)

        # Deshabilitar botón durante la conexión
        self.connect_button.config(state='disabled', text="Conectando...")
        self.parent.update()

        connection = None
        try:
            # Intentar conexión
            connection_params = {
                'host': host,
                'port': port,
                'user': user,
                'password': password,
                'connect_timeout': 5
            }

            if database:
                connection_params['database'] = database

            connection = pymysql.connect(**connection_params)

            # Obtener información del servidor
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            cursor.close()

            # Mostrar resultado exitoso
            success_message = "✅ CONEXIÓN EXITOSA\n\n"
            success_message += f"Host: {host}:{port}\n"
            success_message += f"Usuario: {user}\n"
            if database:
                success_message += f"Database: {database}\n"
            success_message += f"MySQL Version: {version}\n"

            self.result_text.insert(1.0, success_message, 'success')
            messagebox.showinfo("Éxito", "Conexión establecida correctamente!")

        except Error as e:
            # Mostrar error
            error_message = "❌ CONEXIÓN FALLIDA\n\n"
            error_message += f"Error: {str(e)}\n"
            self.result_text.insert(1.0, error_message, 'error')
            messagebox.showerror("Error de Conexión", f"No se pudo conectar:\n{str(e)}")

        except Exception as e:
            # Error inesperado
            error_message = "❌ ERROR INESPERADO\n\n"
            error_message += f"Error: {str(e)}\n"
            self.result_text.insert(1.0, error_message, 'error')
            messagebox.showerror("Error", f"Error inesperado:\n{str(e)}")

        finally:
            # Cerrar conexión si existe
            if connection and connection.open:
                connection.close()

            # Reactivar botón
            self.connect_button.config(state='normal', text="🔌 Probar Conexión")


class NetworkScannerTab:
    """Pestaña del Scanner de Red Local"""

    def __init__(self, parent):
        self.parent = parent
        self.scanning = False

        # Frame principal
        main_frame = ttk.Frame(parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = tk.Label(main_frame, text="🌐 Network Scanner",
                              font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))

        # Advertencia de seguridad
        warning_frame = tk.Frame(main_frame, bg='#fff3cd', relief=tk.RIDGE, borderwidth=2)
        warning_frame.pack(fill=tk.X, pady=(0, 15))

        warning_label = tk.Label(
            warning_frame,
            text="⚠️  Solo redes privadas: 192.168.x.x, 10.x.x.x, 172.16-31.x.x",
            font=('Arial', 9, 'bold'),
            bg='#fff3cd',
            fg='#856404'
        )
        warning_label.pack(pady=8)

        # Frame de configuración
        config_frame = ttk.LabelFrame(main_frame, text="Configuración de Escaneo", padding="15")
        config_frame.pack(fill=tk.X, pady=(0, 10))

        # Detectar red automáticamente
        detect_frame = ttk.Frame(config_frame)
        detect_frame.pack(fill=tk.X, pady=5)

        self.auto_detect_btn = tk.Button(
            detect_frame,
            text="🔍 Detectar Red Local Automáticamente",
            command=self.detect_network,
            bg="#3498db",
            fg="white",
            font=('Arial', 10, 'bold'),
            cursor="hand2",
            padx=15,
            pady=8
        )
        self.auto_detect_btn.pack(side=tk.LEFT)

        # Red a escanear
        network_frame = ttk.Frame(config_frame)
        network_frame.pack(fill=tk.X, pady=10)
        ttk.Label(network_frame, text="Red (CIDR):", font=('Arial', 10), width=15).pack(side=tk.LEFT)
        self.network_entry = ttk.Entry(network_frame, width=30)
        self.network_entry.pack(side=tk.LEFT, padx=5)
        self.network_entry.insert(0, "192.168.1.0/24")

        ttk.Label(network_frame, text="Ej: 192.168.1.0/24", font=('Arial', 8), foreground='gray').pack(side=tk.LEFT, padx=5)

        # Botones de acción
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=15)

        self.scan_button = tk.Button(
            button_frame,
            text="🌐 Escanear Red",
            command=self.start_scan,
            bg="#27ae60",
            fg="white",
            font=('Arial', 11, 'bold'),
            cursor="hand2",
            padx=25,
            pady=12
        )
        self.scan_button.pack(side=tk.LEFT, padx=5)

        self.clear_button = tk.Button(
            button_frame,
            text="🗑 Limpiar",
            command=self.clear_results,
            bg="#f44336",
            fg="white",
            font=('Arial', 11, 'bold'),
            cursor="hand2",
            padx=25,
            pady=12
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)

        # Barra de progreso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)

        # Label de estado
        self.status_label = tk.Label(
            main_frame,
            text="Esperando...",
            font=('Arial', 9),
            fg='#7f8c8d'
        )
        self.status_label.pack(pady=5)

        # Área de resultados
        result_frame = ttk.LabelFrame(main_frame, text="Resultados del Escaneo", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=15,
            font=('Courier', 9),
            wrap=tk.WORD
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # Tags para colores
        self.result_text.tag_config('header', foreground='blue', font=('Courier', 10, 'bold'))
        self.result_text.tag_config('success', foreground='green', font=('Courier', 9, 'bold'))
        self.result_text.tag_config('error', foreground='red')
        self.result_text.tag_config('warning', foreground='orange')
        self.result_text.tag_config('info', foreground='navy')
        self.result_text.tag_config('highlight', foreground='purple', font=('Courier', 9, 'bold'))

    def detect_network(self):
        """Detecta automáticamente la red local"""
        try:
            scanner = NetworkScanner()
            network = scanner.get_local_network()

            if network:
                self.network_entry.delete(0, tk.END)
                self.network_entry.insert(0, network)
                self.status_label.config(text=f"✅ Red detectada: {network}", fg='green')
                messagebox.showinfo("Red Detectada", f"Red local detectada:\n{network}")
            else:
                messagebox.showerror("Error", "No se pudo detectar la red local automáticamente")
                self.status_label.config(text="❌ No se pudo detectar la red", fg='red')

        except Exception as e:
            messagebox.showerror("Error", f"Error al detectar red:\n{str(e)}")
            self.status_label.config(text="❌ Error en detección", fg='red')

    def update_status(self, message):
        """Actualiza el mensaje de estado"""
        self.status_label.config(text=message, fg='#2980b9')
        self.status_label.update()

    def append_text(self, text, tag=None):
        """Añade texto al área de resultados"""
        self.result_text.insert(tk.END, text, tag)
        self.result_text.see(tk.END)
        self.result_text.update()

    def clear_results(self):
        """Limpia el área de resultados"""
        self.result_text.delete(1.0, tk.END)
        self.status_label.config(text="Esperando...", fg='#7f8c8d')

    def start_scan(self):
        """Inicia el escaneo de red"""
        if self.scanning:
            messagebox.showwarning("Escaneo en progreso", "Ya hay un escaneo en progreso")
            return

        network = self.network_entry.get().strip()
        if not network:
            messagebox.showerror("Error", "Por favor ingresa una red en formato CIDR")
            return

        # Validar que sea una red privada
        try:
            scanner = NetworkScanner()
            net = ipaddress.ip_network(network)
            if not any(net.overlaps(private) for private in scanner.PRIVATE_RANGES):
                messagebox.showerror(
                    "Red Pública Bloqueada",
                    "⛔ Solo se permiten redes privadas:\n\n"
                    "• 192.168.0.0/16 (192.168.x.x)\n"
                    "• 10.0.0.0/8 (10.x.x.x)\n"
                    "• 172.16.0.0/12 (172.16-31.x.x)\n\n"
                    "Por seguridad, no se permite escanear redes públicas."
                )
                return
        except ValueError as e:
            messagebox.showerror("Error", f"Red inválida:\n{str(e)}")
            return

        self.scanning = True
        self.scan_button.config(state='disabled')
        self.auto_detect_btn.config(state='disabled')
        self.clear_results()
        self.progress.start(10)
        self.update_status("Iniciando escaneo...")

        thread = threading.Thread(target=self.run_scan, args=(network,))
        thread.daemon = True
        thread.start()

    def run_scan(self, network: str):
        """Ejecuta el escaneo de red (en thread separado)"""
        try:
            self.append_text("="*70 + "\n", 'header')
            self.append_text("🦫 CAPIBAYA NETWORK SCANNER\n", 'header')
            self.append_text("="*70 + "\n\n", 'header')

            self.append_text(f"🌐 Escaneando red: {network}\n", 'info')
            self.append_text(f"🔒 Solo redes privadas permitidas\n", 'info')
            self.append_text(f"🔍 Buscando hosts con bases de datos...\n\n", 'info')

            scanner = NetworkScanner(timeout=0.5)

            # Callback para actualizar progreso
            def progress_callback(message):
                self.update_status(message)

            results = scanner.scan_network(network, progress_callback=progress_callback)

            # Mostrar resultados
            if results:
                self.append_text("="*70 + "\n", 'header')
                self.append_text(f"✅ BASES DE DATOS ENCONTRADAS: {len(results)} hosts\n", 'success')
                self.append_text("="*70 + "\n\n", 'header')

                for ip, data in sorted(results.items()):
                    self.append_text(f"📍 Host: {ip}\n", 'highlight')

                    databases = data.get('databases', {})
                    for port, (is_open, expected, detected) in sorted(databases.items()):
                        self.append_text(f"   🔓 Puerto {port} - {expected}\n", 'success')
                        self.append_text(f"      Detectado: {detected}\n")

                    self.append_text("\n")

                # Resumen
                self.append_text("="*70 + "\n", 'header')
                self.append_text("📊 RESUMEN\n", 'header')
                self.append_text("="*70 + "\n\n", 'header')

                total_dbs = sum(len(data.get('databases', {})) for data in results.values())
                self.append_text(f"Hosts con bases de datos: {len(results)}\n")
                self.append_text(f"Total de servicios encontrados: {total_dbs}\n\n")

                self.append_text("💡 Próximos pasos:\n")
                self.append_text("   1. Usa la pestaña 'Database Scanner' para analizar un host específico\n")
                self.append_text("   2. Usa la pestaña 'Connection Tester' para probar conexiones MySQL\n")
                self.append_text("   3. Documenta las IPs encontradas para tu inventario\n")

            else:
                self.append_text("="*70 + "\n", 'header')
                self.append_text("❌ NO SE ENCONTRARON BASES DE DATOS\n", 'error')
                self.append_text("="*70 + "\n\n", 'header')
                self.append_text("Posibles razones:\n", 'warning')
                self.append_text("   • No hay bases de datos en esta red\n")
                self.append_text("   • Los hosts usan puertos no estándar\n")
                self.append_text("   • El firewall está bloqueando las conexiones\n")
                self.append_text("   • No hay hosts activos en esta red\n")

            self.append_text("\n" + "="*70 + "\n", 'header')
            self.append_text("✅ Escaneo completado\n", 'success')
            self.append_text("="*70 + "\n", 'header')

            self.update_status("✅ Escaneo completado")

        except ValueError as e:
            self.append_text(f"\n⛔ ERROR: {str(e)}\n", 'error')
            messagebox.showerror("Error", str(e))
            self.update_status("❌ Error en escaneo")

        except Exception as e:
            self.append_text(f"\n❌ ERROR: {str(e)}\n", 'error')
            messagebox.showerror("Error", f"Error durante el escaneo:\n{str(e)}")
            self.update_status("❌ Error en escaneo")

        finally:
            self.scanning = False
            self.progress.stop()
            self.scan_button.config(state='normal')
            self.auto_detect_btn.config(state='normal')


# ==================== APLICACIÓN PRINCIPAL ====================

class CapibayaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🦫 Capibaya - Database Tools Suite")
        self.root.geometry("800x700")

        # Cargar logo
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
        pil_img = Image.open(logo_path)

        # Icono de ventana y barra de tareas (incluye minimizado)
        icon_img = ImageTk.PhotoImage(pil_img.resize((32, 32), Image.LANCZOS))
        self.root.iconphoto(True, icon_img)
        self._icon_img = icon_img  # mantener referencia

        # Logo para el header
        header_logo_img = ImageTk.PhotoImage(pil_img.resize((54, 54), Image.LANCZOS))
        self._header_logo_img = header_logo_img  # mantener referencia

        # Configurar estilo
        style = ttk.Style()
        style.theme_use('clam')

        # Header
        header_frame = tk.Frame(root, bg='#2c3e50', height=90)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        # Contenedor centrado del header
        header_inner = tk.Frame(header_frame, bg='#2c3e50')
        header_inner.pack(expand=True)

        logo_label = tk.Label(
            header_inner,
            image=header_logo_img,
            bg='#2c3e50'
        )
        logo_label.pack(side=tk.LEFT, padx=(0, 12), pady=10)

        header_text_frame = tk.Frame(header_inner, bg='#2c3e50')
        header_text_frame.pack(side=tk.LEFT)

        title = tk.Label(
            header_text_frame,
            text="Capibaya",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title.pack(anchor=tk.W)

        subtitle = tk.Label(
            header_text_frame,
            text="Database Tools Suite - DB Scanner, Network Scanner & Connection Tester",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        subtitle.pack(anchor=tk.W)

        # Notebook (pestañas)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Crear pestañas
        scanner_tab = ttk.Frame(self.notebook)
        network_tab = ttk.Frame(self.notebook)
        tester_tab = ttk.Frame(self.notebook)

        self.notebook.add(scanner_tab, text="  🔍 Database Scanner  ")
        self.notebook.add(network_tab, text="  🌐 Network Scanner  ")
        self.notebook.add(tester_tab, text="  🔌 Connection Tester  ")

        # Inicializar las pestañas
        self.scanner = ScannerTab(scanner_tab)
        self.network_scanner = NetworkScannerTab(network_tab)
        self.tester = ConnectionTesterTab(tester_tab)

        # Footer
        footer_frame = tk.Frame(root)
        footer_frame.pack(fill=tk.X, pady=(0, 5))

        footer_left = tk.Label(
            footer_frame,
            text="v3.0 - Herramientas para diagnóstico de bases de datos | Scanner de Red Local Seguro",
            font=('Arial', 8),
            fg='#95a5a6'
        )
        footer_left.pack(side=tk.LEFT, padx=10)

        footer_right = tk.Label(
            footer_frame,
            text="Made by @cisnerosnow",
            font=('Arial', 8),
            fg='#95a5a6'
        )
        footer_right.pack(side=tk.RIGHT, padx=10)


def main():
    root = tk.Tk()
    app = CapibayaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
