# Conexión MCP — Math Video Generator & Super-Suite de 60 Motores

Este servidor MCP expone herramientas deterministas de matemáticas, auditoría de dominios e inyección de widgets para ser consumidas por **Antigravity**, **Claude Code** y **ChatGPT**.

---

## 1. Conexión Local en Antigravity / Claude Code (STDIO)

Agrega la siguiente configuración a tu archivo de configuración de MCP (`~/.gemini/antigravity/mcp_config.json` o `.mcp.json`):

```json
{
  "mcpServers": {
    "math-video-generator": {
      "command": "node",
      "args": [
        "c:\\Users\\cabel\\Videos\\Math Video Generator\\backend\\dist\\mcp\\stdio.js"
      ],
      "env": {
        "NODE_ENV": "production"
      }
    }
  }
}
```

O si estás en modo desarrollo con TypeScript:

```json
{
  "mcpServers": {
    "math-video-generator-dev": {
      "command": "npx",
      "args": [
        "tsx",
        "c:\\Users\\cabel\\Videos\\Math Video Generator\\backend\\src\\mcp\\stdio.ts"
      ]
    }
  }
}
```

---

## 2. Herramientas MCP Disponibles

| Nombre | Descripción | Parámetros Principales |
| :--- | :--- | :--- |
| `crawl_and_audit_domain` | Rastrea de forma autónoma cualquier dominio o sitio web de matemáticas, localiza vacíos interactivos y genera el mapa completo de fórmulas y motores (#01 al #60). | `domainOrUrl` (ej. `sistemazenit.com`), `maxPages` (1-20) |
| `audit_webpage_math_opportunities` | Evalúa el HTML o Markdown de una página web específica y detecta qué herramientas interactivas hacen falta. | `htmlOrMarkdown`, `url` |
| `recommend_engine_for_topic` | Recomienda cuál de los 60 motores open-source incrustar según el tema y expresiones matemáticas. | `topic`, `sampleEquations` |
| `generate_widget_embed_code` | Genera la URL embebible y el código HTML `<iframe>` o `<MathSuiteEmbed />` listo para copiar. | `toolId`, `expression`, `height` |
| `list_math_engines_catalog` | Devuelve el catálogo completo de los 60 motores matemáticos organizados en las 12 macro-categorías. | `categoryId` (opcional) |
| `validate_math` | Valida determinísticamente un ejercicio matemático (AST, raíces, discriminante) sin alucinar soluciones. | `problem` |
| `preview_quadratic_storyboard` | Genera las escenas pedagógicas y la narración sincronizada para video Manim 2.2. | `problem` |
| `list_neural_voices` | Lista las voces neuronales en español compatibles con la narración de video. | Ninguno |
| `get_chatgpt_video_brief` | Devuelve el formato JSON y los criterios para redactar un video educativo en ChatGPT. | Ninguno |
| `validate_chatgpt_video_draft` | Valida el JSON antes del render local y devuelve los campos que requieren corrección. | `draft` |

### Videos locales con ChatGPT

1. Pídele a ChatGPT que use `get_chatgpt_video_brief`, redacte un guion a partir de tu ejercicio y lo revise con `validate_chatgpt_video_draft`. Guarda el JSON como `guion.json`. Para trabajar con un modelo sin acceso al MCP, obtén el ejemplo con `npm run --silent video:chatgpt -- --example`.
2. Si generas imágenes en ChatGPT, guarda los PNG o JPG junto al guion. Usa el nombre del archivo en `image`. Para una gráfica polinómica usa `graph.coefficients` en orden ascendente (por ejemplo, `[-4, 0, 1]` para (x^2-4)). Activa `graph.absolute` para graficar su valor absoluto. Los intervalos `xRange` e `yRange` incluyen cero.
3. Ejecuta desde la raíz del proyecto:

```bash
npm run video:chatgpt -- guion.json --validate
npm run video:chatgpt -- guion.json
```

El comando usa Manim, LaTeX, FFmpeg con libass y Edge TTS. Instala las dependencias de `backend/python/requirements.txt` en `.venv` o configura `MVG_PYTHON` con la ruta al intérprete. La síntesis de voz necesita conexión a Internet. El flujo usa el guion y las imágenes que entregues desde ChatGPT, por lo que no requiere una clave de la API de OpenAI.

Cada ejecución crea una carpeta en `output/chatgpt-video/` con el MP4 vertical 1080 × 1920, subtítulos incrustados y un SRT editable, un JPG para portada, el guion validado y los metadatos para TikTok y YouTube. La exportación verifica que cada subtítulo tenga voz en el MP4. El comando local se encarga del render. Las herramientas MCP preparan y validan el guion.

---

## 3. Conexión Remota en ChatGPT (HTTP POST / SSE)

Para conectar ChatGPT a través de una Action o conector MCP remoto:

1. Inicia el backend con `npm start` en el puerto configurado (ej: `3001`).
2. Configura una variable de entorno `MCP_BEARER_TOKEN` de al menos 32 caracteres en tu archivo `.env`.
3. Expón el endpoint HTTPS (a través de tu proxy inverso o túnel):
   - **URL**: `https://<tu-dominio>/mcp`
   - **Protocolo**: MCP JSON-RPC 2.0
   - **Cabecera**: `Authorization: Bearer <MCP_BEARER_TOKEN>`
