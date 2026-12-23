"""
test_agent.py - Suite de pruebas unitarias y de integración para AlertasEmpleo.
"""

import os
import sys
import unittest
import sqlite3
import json

# Añadir src al path
SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC_DIR)

from job_agent import DatabaseManager, ProfileMatcher, TelegramDispatcher, generar_hash, limpiar_html, formatear_salario


class TestProfileMatcher(unittest.TestCase):
    def setUp(self):
        self.matcher = ProfileMatcher()

    def test_remoto_atencion_cliente_chat_email_tarde_clase_a(self):
        oferta = {
            "puesto": "Agente de Atención al Cliente (Chat y Email)",
            "descripcion": "Empresa de servicios digitales busca agente para soporte a usuarios y resolución de incidencias vía chat, ticketing y correo electrónico. Requisitos: manejo de Zendesk o similar y buena redacción. Modalidad 100% teletrabajo en horario de tarde de 16:00 a 20:00.",
            "ubicacion": "Remoto España",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Atención al cliente" in c or "soporte" in c.lower() for c in res["requisitos_cumple"]))
        self.assertEqual(len(res["requisitos_verificar"]), 0)

    def test_remoto_data_entry_grabacion_datos_tarde_clase_a(self):
        oferta = {
            "puesto": "Grabador / Grabadora de Datos (Data Entry)",
            "descripcion": "Empresa busca profesional para grabación de datos, digitalización, transcripción y verificación de información en hojas de cálculo Excel y Google Sheets. 100% trabajo desde casa. Turno de tarde.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Grabación de datos" in c or "data entry" in c.lower() for c in res["requisitos_cumple"]))

    def test_remoto_auxiliar_administrativo_gestion_documental_tarde_clase_a(self):
        oferta = {
            "puesto": "Auxiliar Administrativa y Gestión Documental",
            "descripcion": "Gestión de facturación, albaranes, pedidos y archivo con Excel y herramientas ofimáticas. Horario vespertino de tardes. Puesto 100% teletrabajo.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Administración" in c or "administrativ" in c.lower() for c in res["requisitos_cumple"]))

    def test_remoto_ecommerce_pedidos_tarde_clase_a(self):
        oferta = {
            "puesto": "Atención al Cliente Ecommerce y Gestión de Pedidos",
            "descripcion": "Tienda online busca persona para resolución de incidencias en pedidos, seguimiento de envíos y atención postventa por chat y email. 100% teletrabajo. Horario parcial tardes.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Tiempo parcial tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Ecommerce" in c or "pedidos" in c.lower() for c in res["requisitos_cumple"]))

    def test_remoto_moderacion_contenidos_tarde_clase_a(self):
        oferta = {
            "puesto": "Moderador / Moderadora de Contenidos Online",
            "descripcion": "Plataforma digital selecciona personas para moderación de contenidos, control de calidad y revisión de textos e imágenes según directrices. 100% teletrabajo en turno de tarde.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Moderación" in c or "moderador" in c.lower() for c in res["requisitos_cumple"]))

    def test_descarte_jornada_completa(self):
        oferta = {
            "puesto": "Auxiliar Administrativo y Grabación de Datos",
            "descripcion": "Puesto 100% remoto en España. Jornada completa de 40 horas semanales de lunes a viernes.",
            "ubicacion": "Remoto España",
            "modalidad": "REMOTO",
            "horario": "Jornada completa"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertIn("tiempo completo", res["motivo"].lower())

    def test_descarte_presencial(self):
        oferta = {
            "puesto": "Auxiliar de Atención al Cliente y Facturación",
            "descripcion": "Puesto presencial obligatorio en nuestras oficinas de Albacete.",
            "ubicacion": "Albacete",
            "modalidad": "PRESENCIAL",
            "horario": "Media jornada tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertTrue("teletrabajo" in res["motivo"].lower() or "remoto" in res["motivo"].lower() or "ubicación" in res["motivo"].lower())

    def test_descarte_turno_manana(self):
        oferta = {
            "puesto": "Grabador de Datos y Atención al Cliente",
            "descripcion": "Soporte y gestión de datos en teletrabajo. Horario: Turno de mañana de 08:00 a 14:00.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Turno de mañana"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertIn("turno de mañana", res["motivo"].lower())

    def test_descarte_ventas_comision_llamada_fria(self):
        oferta = {
            "puesto": "Teleoperador Comercial / Venta Telefónica",
            "descripcion": "Captación activa de clientes, concertación de visitas y venta a puerta fría por emisión de llamadas. Salario base + altas comisiones por ventas. Teletrabajo tarde.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertTrue("comercial" in res["motivo"].lower() or "comisi" in res["motivo"].lower() or "ventas" in res["motivo"].lower())

    def test_descarte_autonomo_freelance(self):
        oferta = {
            "puesto": "Agente de Soporte y Tramitación Remota",
            "descripcion": "Buscamos profesional independiente bajo contrato mercantil. Imprescindible estar dado de alta como autónomo / freelance en RETA. Teletrabajo tardes.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Media jornada tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertTrue("autónomo" in res["motivo"].lower() or "autonom" in res["motivo"].lower() or "mercantil" in res["motivo"].lower() or "freelance" in res["motivo"].lower())

    def test_descarte_titulacion_universitaria(self):
        oferta = {
            "puesto": "Coordinador/a de Operaciones y Calidad",
            "descripcion": "Supervisión de procesos de atención. Imprescindible carrera universitaria, licenciatura o grado universitario finalizado.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Media jornada tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertTrue("universitaria" in res["motivo"].lower() or "bachiller" in res["motivo"].lower() or "grado" in res["motivo"].lower())

    def test_compatibilidad_bachillerato(self):
        oferta = {
            "puesto": "Agente de Soporte al Usuario (Chat y Tickets)",
            "descripcion": "Atención a usuarios y resolución de incidencias en plataforma web. Requisitos: Bachillerato o Educación Secundaria Obligatoria, manejo de ofimática. Teletrabajo tardes.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")
        self.assertTrue(any("Atención al cliente" in c or "soporte" in c.lower() for c in res["requisitos_cumple"]))

    def test_remoto_fin_de_semana_clase_a(self):
        oferta = {
            "puesto": "Operador / Operadora de Atención al Cliente Online",
            "descripcion": "Resolución de incidencias y soporte por chat a clientes los fines de semana (sábados y domingos). 100% teletrabajo.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Fin de semana"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "A")

    def test_descarte_horario_no_especificado_sin_parcial_clase_c(self):
        oferta = {
            "puesto": "Auxiliar Administrativo de Facturación",
            "descripcion": "Gestión de albaranes y facturas con Excel. Modalidad teletrabajo desde casa.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "No especificado"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertIn("No especifica turno de tarde", res["motivo"])

    def test_remoto_tiempo_parcial_flexible_clase_b(self):
        oferta = {
            "puesto": "Grabador de Datos y Soporte Administrativo",
            "descripcion": "Entrada de datos en hojas de cálculo y soporte por email. Modalidad teletrabajo 20 horas semanales.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Tiempo parcial"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "B")
        self.assertTrue(any("tiempo parcial" in v.lower() or "horario" in v.lower() for v in res["requisitos_verificar"]))

    def test_remoto_soporte_con_ingles_clase_b(self):
        oferta = {
            "puesto": "Atención al Cliente por Chat y Correo",
            "descripcion": "Soporte técnico básico y consultas de clientes vía chat y correo. Se requiere inglés nivel B2 para comunicaciones escritas puntuales. Teletrabajo en turno de tarde.",
            "ubicacion": "España",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "B")
        self.assertTrue(any("inglés" in v.lower() or "b2" in v.lower() for v in res["requisitos_verificar"]))

    def test_descarte_idioma_ingles_completo(self):
        oferta = {
            "puesto": "Remote Customer Support Specialist",
            "descripcion": "We are looking for a customer support representative to handle incoming chats and emails. Requirements: Fluent English, experience in Zendesk. Fully remote from Spain.",
            "ubicacion": "Remote (Spain)",
            "modalidad": "REMOTO",
            "horario": "Part-time afternoon"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")
        self.assertIn("solo ofertas en español", res["motivo"])

    def test_descarte_profesion_no_afin(self):
        oferta = {
            "puesto": "Ortodoncista Clínicas Dentales",
            "descripcion": "Seleccionamos odontólogo especialista en ortodoncia para atención a pacientes.",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Turno de tarde"
        }
        res = self.matcher.evaluar_oferta(oferta)
        self.assertEqual(res["clasificacion"], "C")


class TestDatabaseAndDeduplication(unittest.TestCase):
    def setUp(self):
        self.test_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_empleo.db")
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.db = DatabaseManager(self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_hash_generation(self):
        h1 = generar_hash("Inetum", "Administrador Linux", "https://example.com/job1")
        h2 = generar_hash("inetum", "ADMINISTRADOR LINUX", "https://example.com/job1")
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 12)

    def test_guardar_y_recuperar(self):
        h = generar_hash("EmpresaTest", "PuestoTest", "https://test.com/1")
        oferta = {
            "id": h,
            "puesto": "DevOps & Sysadmin",
            "empresa": "EmpresaTest",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "FLEXIBLE",
            "salario": "35.000€",
            "url": "https://test.com/1",
            "fuente": "Test Source",
            "clasificacion": "A",
            "requisitos_cumple": ["Linux", "Python"],
            "requisitos_verificar": [],
            "motivo": "Buen encaje",
            "fecha_publicacion": "2026-09-16"
        }
        self.assertFalse(self.db.existe_oferta(h))
        self.db.guardar_oferta(oferta)
        self.assertTrue(self.db.existe_oferta(h))

        recientes = self.db.obtener_nuevas_relevantes(horas=24)
        self.assertEqual(len(recientes), 1)
        self.assertEqual(recientes[0]["id"], h)
        self.assertEqual(recientes[0]["clasificacion"], "A")
        self.assertEqual(recientes[0]["requisitos_cumple"], ["Linux", "Python"])

    def test_purgar_base_datos(self):
        h = generar_hash("EmpresaPurga", "PuestoPurga", "https://test.com/purga")
        oferta = {
            "id": h,
            "puesto": "Puesto Purga",
            "empresa": "EmpresaPurga",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "FLEXIBLE",
            "salario": "25.000€",
            "url": "https://test.com/purga",
            "fuente": "Test Source",
            "clasificacion": "A",
            "requisitos_cumple": [],
            "requisitos_verificar": [],
            "motivo": "Test",
            "fecha_publicacion": "2026-09-16"
        }
        self.db.guardar_oferta(oferta)
        self.assertTrue(self.db.existe_oferta(h))

        borradas = self.db.purgar()
        self.assertEqual(borradas, 1)
        self.assertFalse(self.db.existe_oferta(h))

    def test_purgar_semanal_si_procede(self):
        from datetime import datetime, timezone, timedelta
        # Cuando se inicializa por primera vez, no purga inmediatamente
        purgado = self.db.purgar_semanal_si_procede(dias=7)
        self.assertFalse(purgado)

        # Si simulamos que la última purga fue hace 8 días
        hace_8_dias = (datetime.now(timezone.utc) - timedelta(days=8)).isoformat()
        with self.db._get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO metadata (clave, valor) VALUES ('ultima_purga', ?)", (hace_8_dias,))
            conn.commit()

        # Guardamos una oferta de prueba muy antigua (> 60 días)
        from datetime import datetime, timezone, timedelta
        antigua = (datetime.now(timezone.utc) - timedelta(days=65)).isoformat()
        h = generar_hash("EmpresaVieja", "PuestoViejo", "https://test.com/vieja")
        self.db.guardar_oferta({
            "id": h, "puesto": "Viejo", "empresa": "EmpresaVieja", "url": "https://test.com/vieja",
            "clasificacion": "A", "fecha_procesada": antigua
        })
        self.assertTrue(self.db.existe_oferta(h))

        # Al llamar de nuevo, debe detectar que han pasado > 7 días y purgar ofertas > 60 días
        purgado = self.db.purgar_semanal_si_procede(dias=7)
        self.assertTrue(purgado)
        self.assertFalse(self.db.existe_oferta(h))

    def test_purgar_ofertas_anteriores_conserva_interesantes(self):
        from datetime import datetime, timezone, timedelta
        antigua = (datetime.now(timezone.utc) - timedelta(days=65)).isoformat()
        ayer = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        hoy = datetime.now(timezone.utc).isoformat()

        # 1. Oferta de más de 60 días no interesante (debe ser purgada)
        h_antigua = generar_hash("EmpresaAntigua", "PuestoAntiguo", "https://test.com/antigua")
        self.db.guardar_oferta({
            "id": h_antigua, "puesto": "Puesto Antiguo", "empresa": "EmpresaAntigua", "url": "https://test.com/antigua",
            "clasificacion": "A", "estado": "NUEVA", "fecha_procesada": antigua
        })

        # 2. Oferta de ayer (DEBE CONSERVARSE PARA EVITAR DUPLICADOS AL DÍA SIGUIENTE)
        h_ayer = generar_hash("EmpresaAyer", "PuestoAyer", "https://test.com/ayer")
        self.db.guardar_oferta({
            "id": h_ayer, "puesto": "Puesto Ayer", "empresa": "EmpresaAyer", "url": "https://test.com/ayer",
            "clasificacion": "A", "estado": "NUEVA", "fecha_procesada": ayer
        })

        # 3. Oferta de hace 65 días marcada como INTERESANTE (DEBE CONSERVARSE SIEMPRE)
        h_interesante = generar_hash("EmpresaFav", "PuestoFav", "https://test.com/fav")
        self.db.guardar_oferta({
            "id": h_interesante, "puesto": "Puesto Favorito", "empresa": "EmpresaFav", "url": "https://test.com/fav",
            "clasificacion": "A", "estado": "INTERESANTE", "fecha_procesada": antigua
        })

        # 4. Oferta de hoy (DEBE CONSERVARSE)
        h_hoy = generar_hash("EmpresaHoy", "PuestoHoy", "https://test.com/hoy")
        self.db.guardar_oferta({
            "id": h_hoy, "puesto": "Puesto Hoy", "empresa": "EmpresaHoy", "url": "https://test.com/hoy",
            "clasificacion": "A", "estado": "NUEVA", "fecha_procesada": hoy
        })

        # Ejecutar purga de ofertas antiguas
        eliminadas = self.db.purgar_ofertas_antiguas(dias=60, conservar_interesantes=True)
        self.assertEqual(eliminadas, 1)

        # Verificar estados: la de ayer se conserva en BD para no repetirse
        self.assertFalse(self.db.existe_oferta(h_antigua))
        self.assertTrue(self.db.existe_oferta(h_ayer))
        self.assertTrue(self.db.existe_oferta(h_interesante))
        self.assertTrue(self.db.existe_oferta(h_hoy))


class TestJobAgentConnectors(unittest.TestCase):
    def test_cinco_portales_configurados(self):
        from job_agent import (
            JobAgent,
            TecnoempleoConnector,
            InfoJobsConnector,
            LinkedInConnector,
            IndeedConnector,
            JobTodayConnector
        )
        agent = JobAgent()
        clases_conectores = [c.__class__.__name__ for c in agent.connectors]
        
        # Verificar que exactamente los 5 portales solicitados están presentes
        self.assertIn("TecnoempleoConnector", clases_conectores)
        self.assertIn("InfoJobsConnector", clases_conectores)
        self.assertIn("LinkedInConnector", clases_conectores)
        self.assertIn("IndeedConnector", clases_conectores)
        self.assertIn("JobTodayConnector", clases_conectores)
        self.assertEqual(len(agent.connectors), 5)


class TestTelegramFormatting(unittest.TestCase):
    def test_formatear_oferta(self):
        dispatcher = TelegramDispatcher()
        oferta = {
            "id": "abc123def456",
            "puesto": "Agente de Atención al Cliente y Soporte Online",
            "empresa": "Servicios Digitales SL",
            "clasificacion": "A",
            "ubicacion": "Remoto España",
            "modalidad": "100% Teletrabajo",
            "horario": "Turno de tarde",
            "salario": "15.000€ - 18.000€",
            "requisitos_cumple": ["Atención al cliente y ticketing", "Manejo de ofimática y chat"],
            "requisitos_verificar": [],
            "motivo": "Excelente adecuación al perfil de Rosa para teletrabajo por las tardes.",
            "url": "https://ofertas.example.com/soporte",
            "fuente": "InfoJobs"
        }
        html = dispatcher.formatear_oferta_html(oferta)
        self.assertIn("Agente de Atención al Cliente y Soporte Online", html)
        self.assertIn("CLASE A", html)
        self.assertIn("Jornada/Turno", html)
        self.assertIn("Turno de tarde", html)
        self.assertIn("Requisitos que cumplo", html)
        self.assertIn("Hash: abc123def456", html)

    def test_formatear_salario_dict_y_string(self):
        sal_dict = {'from': 18000, 'to': 22000, 'currencyCode': 'EUR', 'period': 'YEARLY', 'extraOptions': 'Kilometraje', 'isValid': True}
        res_dict = formatear_salario(sal_dict)
        self.assertIn("18.000 - 22.000 € / año", res_dict)
        self.assertIn("Kilometraje", res_dict)

        sal_str = "{'from': 400, 'currencyCode': 'EUR', 'period': 'MONTHLY', 'extraOptions': '15% comisiones'}"
        res_str = formatear_salario(sal_str)
        self.assertIn("400 € / mes", res_str)
        self.assertIn("15% comisiones", res_str)

    def test_tarjeta_interactiva_y_teclado(self):
        dispatcher = TelegramDispatcher()
        oferta = {
            "id": "07683d50eac0",
            "puesto": "Técnico Informático",
            "empresa": "TecnoEmpresa",
            "clasificacion": "A",
            "ubicacion": "Remoto",
            "modalidad": "REMOTO",
            "horario": "Tiempo parcial tardes",
            "salario": "15.000 € / año",
            "url": "https://ejemplo.com/of1",
            "fuente": "Job Today"
        }
        tarjeta = dispatcher.formatear_oferta_tarjeta(oferta, 0, 5)
        self.assertIn("OFERTA (1 de 5)", tarjeta)
        self.assertIn("Jornada/Turno", tarjeta)
        self.assertIn("Tiempo parcial tardes", tarjeta)

        teclado = dispatcher.construir_teclado_oferta(oferta, 0, 5)
        self.assertEqual(len(teclado), 2)
        # Fila 1: [Inicio, 1 / 5, Siguiente]
        self.assertEqual(teclado[0][1]["text"], "📄 1 / 5")
        self.assertEqual(teclado[0][2]["callback_data"], "of_1")
        # Fila 2: [Ver Oferta, Interesante]
        self.assertEqual(teclado[1][0]["url"], "https://ejemplo.com/of1")
        self.assertEqual(teclado[1][1]["callback_data"], "fav_07683d50")


if __name__ == "__main__":
    unittest.main()
