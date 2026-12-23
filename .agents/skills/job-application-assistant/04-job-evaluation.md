# 04. Matriz de Evaluación de Ofertas y Reglas de Veto (Perfil Rosa)

El sistema evalúa el encaje de una vacante aplicando reglas de veto terminantes y clasificando las ofertas en Clase A, B o C.

---

## 🚫 Reglas de Veto Innegociables (Dealbreakers - Clase C)

Cualquiera de estas condiciones descarta la oferta inmediatamente sin notificar:

1. **Ubicación / Modalidad No Remota:**
   - Ofertas que requieran presencialidad o modalidad híbrida obligatoria (filtro estricto: 100% teletrabajo / desde casa en España).
2. **Horario Incompatible:**
   - Ofertas a jornada completa (40 horas semanales).
   - Turnos exclusivos de mañana (ej. 08:00 a 15:00) o turnos partidos.
   - Puestos donde no se especifique turno de tarde, fin de semana o tiempo parcial.
3. **Condiciones Laborales Excluidas:**
   - Ofertas comerciales agresivas: ventas a comisión pura, captación comercial, emisión de llamadas a puerta fría o concertación de visitas.
   - Contratos mercantiles, freelance o exigencia de alta como autónomo (RETA).
4. **Titulación Superior Obligatoria:**
   - Ofertas que exijan estrictamente titulación universitaria (grado, licenciatura o ingeniería) y no contemplen Bachillerato o equivalente.
5. **Idioma Extranjero:**
   - Ofertas redactadas en inglés u otro idioma sin texto en español.

---

## 📊 Dimensiones de Evaluación y Clasificación

Para vacantes que superan las reglas de veto:

1. **Afinidad con las Áreas Objetivo:**
   - **Atención al Cliente / Soporte:** Chat, email, ticketing (Zendesk, Freshdesk), resolución de incidencias.
   - **Grabación de Datos (Data Entry):** Digitalización, transcripción, entrada de datos en Excel / Google Sheets.
   - **Auxiliar Administrativa:** Facturación básica, albaranes, archivo documental, tramitación y ofimática.
   - **Ecommerce / Pedidos:** Atención postventa, gestión de envíos e incidencias de pedidos.
   - **Moderación de Contenidos:** Revisión, control de calidad y validación de contenidos digitales.
2. **Clasificación Tipada:**
   - **Clase A (Encaje Directo):** Puesto 100% remoto, horario confirmado de tarde o fin de semana, compatible con Bachillerato y sin requisitos pendientes. Se notifica a Telegram.
   - **Clase B (Encaje a Validar):** Puesto que encaja en tareas y teletrabajo pero requiere verificar horario vespertino (tiempo parcial genérico) o verificar nivel de inglés / software específico. Se notifica indicando qué verificar.
   - **Clase C (Descarte):** Incumple alguna regla de veto o no presenta afinidad con las áreas objetivo. Se almacena en la base de datos pero está terminantemente prohibido notificar.
