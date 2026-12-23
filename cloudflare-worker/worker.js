/**
 * worker.js - Cloudflare Worker Serverless para @UbedaBot
 * Responde 24/7 de forma instantánea a los comandos de Telegram con coste 0€.
 * Soporta navegación interactiva de ofertas con botones Anterior / Siguiente.
 */

const GITHUB_RAW_URL = "https://raw.githubusercontent.com/BeLc3bU/SeartchJobs/main/data/ofertas.json";

export default {
  async fetch(request, env, ctx) {
    if (request.method === "GET") {
      return new Response("🤖 SearchJobs Telegram Webhook está activo en Cloudflare Workers.", {
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }

    if (request.method !== "POST") {
      return new Response("Method not allowed", { status: 405 });
    }

    try {
      const update = await request.json();
      const token = env.TELEGRAM_TOKEN;
      const allowedChatId = String(env.TELEGRAM_CHAT_ID || "6222316");

      // 1. Manejo de pulsaciones de botones (Callback Query)
      if (update.callback_query) {
        const cq = update.callback_query;
        const chatId = String(cq.message?.chat?.id || "");
        const messageId = cq.message?.message_id;
        const data = cq.data || "";
        const queryId = cq.id;

        if (chatId !== allowedChatId) {
          return new Response("Unauthorized", { status: 403 });
        }

        await handleCallbackQuery(queryId, chatId, messageId, data, token, env);
        return new Response("OK");
      }

      // 2. Manejo de mensajes de texto normales
      const message = update.message || update.edited_message;
      if (!message || !message.text) {
        return new Response("OK");
      }

      const chatId = String(message.chat.id);
      const text = message.text.trim();

      if (chatId !== allowedChatId) {
        return new Response("Unauthorized", { status: 403 });
      }

      await handleCommand(text, chatId, token, env);
      return new Response("OK");
    } catch (err) {
      console.error("Error procesando webhook:", err);
      return new Response("Error", { status: 500 });
    }
  },
};

/**
 * Envía un mensaje nuevo a Telegram
 */
async function sendTelegramMessage(token, chatId, textHtml, replyMarkup = null) {
  const url = `https://api.telegram.org/bot${token}/sendMessage`;
  const payload = {
    chat_id: chatId,
    text: textHtml,
    parse_mode: "HTML",
    disable_web_page_preview: false,
  };
  if (replyMarkup) {
    payload.reply_markup = replyMarkup;
  }
  return await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

/**
 * Edita un mensaje existente en Telegram de forma interactiva
 */
async function editTelegramMessage(token, chatId, messageId, textHtml, replyMarkup = null) {
  const url = `https://api.telegram.org/bot${token}/editMessageText`;
  const payload = {
    chat_id: chatId,
    message_id: messageId,
    text: textHtml,
    parse_mode: "HTML",
    disable_web_page_preview: false,
  };
  if (replyMarkup) {
    payload.reply_markup = replyMarkup;
  }
  return await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

/**
 * Confirma a Telegram la pulsación de un botón (elimina el reloj de carga)
 */
async function answerCallbackQuery(token, queryId, text = null, showAlert = false) {
  const url = `https://api.telegram.org/bot${token}/answerCallbackQuery`;
  const payload = { callback_query_id: queryId };
  if (text) {
    payload.text = text;
    payload.show_alert = showAlert;
  }
  return await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

/**
 * Carga las ofertas activas sincronizadas desde GitHub Raw
 */
async function fetchOfertas() {
  try {
    const res = await fetch(`${GITHUB_RAW_URL}?t=${Date.now()}`);
    if (res.ok) {
      return await res.json();
    }
  } catch (e) {
    console.error("Error al cargar ofertas.json:", e);
  }
  return [];
}

/**
 * Formatea el salario si viene como objeto, JSON o cadena cruda
 */
function formatSalary(sal) {
  if (!sal || sal === "No especificado") return "No especificado";
  if (typeof sal === "string" && sal.trim().startsWith("{") && sal.trim().endsWith("}")) {
    try {
      const jsonStr = sal.replace(/'/g, '"')
        .replace(/True/g, 'true')
        .replace(/False/g, 'false')
        .replace(/None/g, 'null');
      sal = JSON.parse(jsonStr);
    } catch (e) {}
  }
  if (typeof sal === "object" && sal !== null) {
    const from = sal.from;
    const to = sal.to;
    const curr = sal.currencyCode === "EUR" ? "€" : (sal.currencyCode || "€");
    const pMap = { YEARLY: "año", MONTHLY: "mes", HOURLY: "hora", WEEKLY: "semana", DAILY: "día" };
    const period = pMap[sal.period] || (sal.period ? sal.period.toLowerCase() : "");
    const extra = sal.extraOptions;
    let text = "";
    if (from !== undefined && to !== undefined) {
      text = `${Number(from).toLocaleString('es-ES')} - ${Number(to).toLocaleString('es-ES')} ${curr}`;
    } else if (from !== undefined) {
      text = `${Number(from).toLocaleString('es-ES')} ${curr}`;
    } else if (to !== undefined) {
      text = `Hasta ${Number(to).toLocaleString('es-ES')} ${curr}`;
    }
    if (text) {
      if (period) text += ` / ${period}`;
      if (extra) text += ` (${extra})`;
      return text;
    }
    if (extra) return String(extra);
  }
  return String(sal);
}

/**
 * Construye el contenido formateado de una oferta individual
 */
function formatOfferCard(of, index, total) {
  const badge = of.clasificacion === "A" ? "🟢 <b>CLASE A (Encaje Directo)</b>" : "🟡 <b>CLASE B (Encaje Potencial)</b>";
  const cumpleList = (of.requisitos_cumple || []).slice(0, 3).map(c => `  • ${c}`).join("\n");
  const cumpleHtml = cumpleList ? `\n<b>✅ Requisitos que cumplo:</b>\n${cumpleList}\n` : "";
  const h = of.id ? of.id.substring(0, 8) : "";
  const fuente = of.fuente || "Portal";
  const motivo = of.motivo ? `\n<b>💡 Por qué merece atención:</b>\n<i>${of.motivo}</i>\n` : "";
  const horario = of.horario || "Tiempo parcial / tarde / fin de semana";
  const salario = formatSalary(of.salario);

  return (
    `🎯 <b>OFERTA (${index + 1} de ${total})</b> | ${badge}\n` +
    `💼 <b>${of.puesto}</b>\n` +
    `🏢 <b>Empresa:</b> ${of.empresa}\n` +
    `📍 <b>Ubicación:</b> ${of.ubicacion} (${of.modalidad || 'No especificada'})\n` +
    `⏰ <b>Jornada/Turno:</b> ${horario}\n` +
    `💰 <b>Salario:</b> ${salario}\n` +
    cumpleHtml +
    motivo +
    `🔗 <b>Fuente:</b> ${fuente}\n` +
    `🆔 <code>${h}</code>`
  );
}

/**
 * Construye los botones de paginación interactiva
 */
function buildOfferKeyboard(of, index, total) {
  const navRow = [];

  // Botón Anterior
  if (index > 0) {
    navRow.push({ text: "⬅️ Anterior", callback_data: `of_${index - 1}` });
  } else {
    navRow.push({ text: "⏮️ Inicio", callback_data: `of_noop` });
  }

  // Indicador de página
  navRow.push({ text: `📄 ${index + 1} / ${total}`, callback_data: `of_noop` });

  // Botón Siguiente
  if (index < total - 1) {
    navRow.push({ text: "Siguiente ➡️", callback_data: `of_${index + 1}` });
  } else {
    navRow.push({ text: "Fin ⏭️", callback_data: `of_noop` });
  }

  const h = of.id ? of.id.substring(0, 8) : "";
  const actionsRow = [];
  if (of.url) {
    actionsRow.push({ text: "🔗 Ver Oferta", url: of.url });
  }
  actionsRow.push({ text: "⭐ Interesante", callback_data: `fav_${h}` });

  return {
    inline_keyboard: [navRow, actionsRow],
  };
}

/**
 * Gestiona eventos de pulsación de botones interactivos
 */
async function handleCallbackQuery(queryId, chatId, messageId, data, token, env) {
  if (data === "of_noop") {
    await answerCallbackQuery(token, queryId);
    return;
  }

  if (data.startsWith("of_")) {
    const targetIdx = parseInt(data.replace("of_", ""), 10);
    const ofertas = await fetchOfertas();

    if (isNaN(targetIdx) || targetIdx < 0 || targetIdx >= ofertas.length) {
      await answerCallbackQuery(token, queryId, "No hay más ofertas en esta dirección.");
      return;
    }

    const of = ofertas[targetIdx];
    const textHtml = formatOfferCard(of, targetIdx, ofertas.length);
    const keyboard = buildOfferKeyboard(of, targetIdx, ofertas.length);

    await editTelegramMessage(token, chatId, messageId, textHtml, keyboard);
    await answerCallbackQuery(token, queryId);
    return;
  }

  if (data.startsWith("fav_")) {
    const h = data.replace("fav_", "");
    const ofertas = await fetchOfertas();
    const of = ofertas.find(o => (o.id || "").startsWith(h)) || { 
      id: h, 
      puesto: "Oferta seleccionada", 
      empresa: "Empresa", 
      url: "#", 
      fuente: "Portal", 
      horario: "Tiempo parcial / tarde / fin de semana", 
      salario: "No especificado" 
    };

    // 1. Guardar en memoria global del worker
    globalThis.FAVORITES = globalThis.FAVORITES || new Map();
    globalThis.FAVORITES.set(h, of);

    // 2. Guardar en KV si está configurado
    const kv = env.FAVORITES || env.KV_STORE;
    if (kv && typeof kv.put === "function") {
      try { await kv.put(`fav_${h}`, JSON.stringify(of)); } catch (e) { console.error("Error guardando en KV:", e); }
    }

    // 3. Confirmación emergente de Telegram
    await answerCallbackQuery(token, queryId, "⭐ ¡Guardada en Interesantes!", false);

    // 4. Enviar tarjeta de marcador directo al chat
    const confirmMsg = 
      `⭐ <b>¡VACANTE GUARDADA EN INTERESANTES!</b>\n\n` +
      `💼 <b>${of.puesto}</b>\n` +
      `🏢 <b>Empresa:</b> ${of.empresa}\n` +
      `📍 <b>Ubicación:</b> ${of.ubicacion || 'España'} (${of.modalidad || 'Remoto'})\n` +
      `⏰ <b>Jornada/Turno:</b> ${of.horario || 'Tiempo parcial / tarde / fin de semana'}\n` +
      `💰 <b>Salario:</b> ${formatSalary(of.salario)}\n` +
      `🔗 <a href="${of.url}">Ver Oferta Original en ${of.fuente || 'Portal'}</a>\n` +
      `🆔 <code>${h}</code>\n\n` +
      `⚡ <i>Acciones:</i> /solicitada_${h} | /descartar_${h}`;

    await sendTelegramMessage(token, chatId, confirmMsg);
    return;
  }

  await answerCallbackQuery(token, queryId);
}

/**
 * Gestiona comandos de texto de Telegram
 */
async function handleCommand(text, chatId, token, env) {
  const t = text.toLowerCase();

  if (t === "/start" || t === "/ayuda" || t === "ayuda" || t === "hola") {
    const msg = 
      `👋 <b>¡Hola Rosa! Asistente de Empleo Remoto activo 24/7.</b>\n\n` +
      `Comandos disponibles en tiempo real:\n` +
      `• /ofertas — 📋 Explorar todas las ofertas con botones ⬅️ Anterior / Siguiente ➡️\n` +
      `• /resumen — 📊 Estadísticas de la base de datos\n` +
      `• /interesantes — ⭐ Ver tus vacantes guardadas\n` +
      `• /buscar — 🚀 Lanzar rastreo en vivo en GitHub Actions\n` +
      `• /interesante_&lt;hash&gt; — Guardar vacante\n` +
      `• /solicitada_&lt;hash&gt; — Marcar como enviada\n` +
      `• /descartar_&lt;hash&gt; — Descartar vacante`;
    await sendTelegramMessage(token, chatId, msg);
    return;
  }

  const ofertas = await fetchOfertas();

  if (t.startsWith("/resumen")) {
    const total = ofertas.length;
    const claseA = ofertas.filter(o => o.clasificacion === "A").length;
    const claseB = ofertas.filter(o => o.clasificacion === "B").length;
    const interesantes = ofertas.filter(o => o.estado === "INTERESANTE").length;
    const nuevas = ofertas.filter(o => o.estado === "NUEVA").length;

    const msg = 
      `📊 <b>ESTADO DE LA BASE DE DATOS</b>\n\n` +
      `• <b>Total ofertas activas (100% Remoto / Tardes):</b> ${total}\n` +
      `  - 🟢 Clase A (Encaje directo): ${claseA}\n` +
      `  - 🟡 Clase B (Encaje potencial): ${claseB}\n\n` +
      `• <b>Por Estado:</b>\n` +
      `  - 🆕 Nuevas: ${nuevas}\n` +
      `  - ⭐ Interesantes: ${interesantes}\n\n` +
      `👉 <i>Toca /ofertas para navegar interactivamente entre todas ellas.</i>`;
    await sendTelegramMessage(token, chatId, msg);
    return;
  }

  if (t.startsWith("/ofertas") || t.startsWith("/ultimas")) {
    if (ofertas.length === 0) {
      await sendTelegramMessage(token, chatId, "⚠️ <b>No hay nuevos anuncios detectados en las últimas 24-48h.</b>\n\nLos anuncios de días anteriores ya fueron procesados para evitar repeticiones. Puedes consultar tus vacantes guardadas con /interesantes o lanzar una búsqueda en vivo con /buscar.");
      return;
    }

    let startIndex = 0;
    const partes = t.split(" ");
    if (partes.length > 1) {
      const num = parseInt(partes[1], 10);
      if (!isNaN(num) && num >= 1 && num <= ofertas.length) {
        startIndex = num - 1;
      }
    }

    const of = ofertas[startIndex];
    const textHtml = formatOfferCard(of, startIndex, ofertas.length);
    const keyboard = buildOfferKeyboard(of, startIndex, ofertas.length);

    await sendTelegramMessage(token, chatId, textHtml, keyboard);
    return;
  }

  if (t.startsWith("/interesantes")) {
    const favsMap = new Map();

    // A) Desde ofertas.json (si estado === INTERESANTE)
    for (const of of ofertas) {
      if (of.estado === "INTERESANTE") {
        const h = of.id ? of.id.substring(0, 8) : "";
        favsMap.set(h, of);
      }
    }

    // B) Desde memoria global del worker
    if (globalThis.FAVORITES) {
      for (const [h, of] of globalThis.FAVORITES.entries()) {
        favsMap.set(h, of);
      }
    }

    // C) Desde Cloudflare KV si está configurado
    const kv = env.FAVORITES || env.KV_STORE;
    if (kv && typeof kv.list === "function") {
      try {
        const list = await kv.list({ prefix: "fav_" });
        for (const key of list.keys) {
          const val = await kv.get(key.name);
          if (val) {
            const of = JSON.parse(val);
            const h = of.id ? of.id.substring(0, 8) : key.name.replace("fav_", "");
            favsMap.set(h, of);
          }
        }
      } catch (e) {
        console.error("Error leyendo KV:", e);
      }
    }

    const favs = Array.from(favsMap.values());
    if (favs.length === 0) {
      await sendTelegramMessage(
        token, 
        chatId, 
        "⭐ No tienes ninguna vacante guardada como <b>INTERESANTE</b> actualmente.\n\n" +
        "👉 Navega con <b>/ofertas</b> y pulsa el botón <b>⭐ Interesante</b> en cualquiera de ellas para guardarla en tus favoritos."
      );
      return;
    }

    let msg = `⭐ <b>TUS VACANTES FAVORITAS GUARDADAS (${favs.length}):</b>\n\n`;
    for (const of of favs.slice(0, 8)) {
      const h = of.id ? of.id.substring(0, 8) : "";
      const sal = formatSalary(of.salario);
      const hor = of.horario || "Tiempo parcial / tardes";
      msg += `💼 <b>${of.puesto}</b> (${of.empresa})\n` +
             `📍 ${of.ubicacion || 'España'} | ⏰ ${hor} | 💰 ${sal}\n` +
             `🔗 <a href="${of.url}">Ver Oferta Original</a>\n` +
             `⚡ /solicitada_${h} | /descartar_${h}\n\n`;
    }
    await sendTelegramMessage(token, chatId, msg);
    return;
  }

  if (t.startsWith("/solicitada_") || t.startsWith("/descartar_")) {
    const accion = t.startsWith("/solicitada_") ? "SOLICITADA" : "DESCARTADA";
    const h = t.replace("/solicitada_", "").replace("/descartar_", "").trim();
    
    if (globalThis.FAVORITES && globalThis.FAVORITES.has(h) && accion === "DESCARTADA") {
      globalThis.FAVORITES.delete(h);
    }
    const kv = env.FAVORITES || env.KV_STORE;
    if (kv && typeof kv.delete === "function" && accion === "DESCARTADA") {
      try { await kv.delete(`fav_${h}`); } catch(e){}
    }

    const icono = accion === "SOLICITADA" ? "📝" : "🗑️";
    await sendTelegramMessage(
      token, 
      chatId, 
      `${icono} Vacante <code>${h}</code> marcada como <b>${accion}</b>.`
    );
    return;
  }

  if (t.startsWith("/buscar")) {
    const ghToken = env.GITHUB_TOKEN;
    if (ghToken) {
      try {
        const ghUrl = "https://api.github.com/repos/BeLc3bU/SeartchJobs/actions/workflows/empleo.yml/dispatches";
        const ghResp = await fetch(ghUrl, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${ghToken.trim()}`,
            "Accept": "application/vnd.github+json",
            "User-Agent": "Cloudflare-Worker-SearchJobs",
          },
          body: JSON.stringify({ ref: "main" }),
        });
        if (ghResp.status === 204) {
          const msgOk = 
            `🚀 <b>¡BÚSQUEDA EN TIEMPO REAL INICIADA!</b>\n\n` +
            `El agente autónomo está rastreando en este momento los 5 portales de empleo en la nube (Tecnoempleo, InfoJobs, LinkedIn, Indeed y Job Today).\n\n` +
            `⏱️ <i>En 1-2 minutos recibirás aquí mismo el reporte detallado con las nuevas vacantes detectadas.</i>`;
          await sendTelegramMessage(token, chatId, msgOk);
          return;
        } else {
          const errText = await ghResp.text().catch(() => "");
          console.error("Error disparando GitHub Actions:", ghResp.status, errText);
          const msgErr = 
            `⚠️ <b>No se pudo iniciar la búsqueda en GitHub Actions (HTTP ${ghResp.status}).</b>\n\n` +
            `Verifica que el secreto <code>GITHUB_TOKEN</code> en Cloudflare tenga asignado el permiso <b>workflow</b>.`;
          await sendTelegramMessage(token, chatId, msgErr);
          return;
        }
      } catch (e) {
        console.error("Error disparando GitHub Actions:", e);
        await sendTelegramMessage(token, chatId, `❌ Error conectando con GitHub Actions: ${e.message}`);
        return;
      }
    }
    
    const msgConfig = 
      `⚡ <b>COMANDO /buscar (Búsqueda en vivo 24/7 sin PC)</b>\n\n` +
      `Para que Cloudflare pueda ordenar a GitHub que ejecute la búsqueda bajo demanda cuando tocas <b>/buscar</b>, añade tu token de GitHub en Cloudflare:\n\n` +
      `1️⃣ Entra en tu panel de <b>Cloudflare ➔ Workers ➔ searchjobs-bot</b>.\n` +
      `2️⃣ Ve a la pestaña <b>Settings ➔ Variables and Secrets</b>.\n` +
      `3️⃣ Pulsa <b>Add</b> (Secret) con:\n` +
      `   • Nombre: <code>GITHUB_TOKEN</code>\n` +
      `   • Valor: <i>(Tu GitHub Personal Access Token con permiso 'workflow')</i>\n` +
      `4️⃣ Pulsa <b>Deploy</b>.\n\n` +
      `💡 <i>Una vez añadido este secreto, cada vez que envíes <b>/buscar</b> se lanzará la búsqueda completa en la nube al instante.</i>`;
    await sendTelegramMessage(token, chatId, msgConfig);
    return;
  }

  // Si no coincide con ningún comando
  await sendTelegramMessage(token, chatId, `❓ Comando no reconocido: <code>${text}</code>\nEscribe /ayuda para ver los comandos disponibles.`);
}
