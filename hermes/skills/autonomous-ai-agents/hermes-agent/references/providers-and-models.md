# Providers & Model Aliases

Set via `hermes model` (picker) or `hermes setup`. 35+ provider profiles ship as
plugins under `plugins/model-providers/`; user plugins of the same name override.
Full docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

### Providers

| Provider | Auth | Key env var(s) |
|----------|------|----------------|
| openrouter | API key | `OPENROUTER_API_KEY` |
| anthropic | API key | `ANTHROPIC_API_KEY` (also `CLAUDE_CODE_OAUTH_TOKEN`) |
| nous | OAuth device code | `hermes auth add nous` (or `NOUS_API_KEY`) |
| openai-codex | OAuth | `hermes auth add openai-codex` |
| qwen-oauth | OAuth | `hermes auth add qwen-oauth` |
| minimax-oauth | OAuth | `hermes auth add minimax-oauth` |
| copilot | Token | `COPILOT_GITHUB_TOKEN` / `GH_TOKEN` (Copilot device flow — `gh auth login` tokens do NOT work) |
| copilot-acp | External CLI | Copilot CLI on PATH or `COPILOT_CLI_PATH` |
| gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| xai | API key | `XAI_API_KEY` (SuperGrok OAuth also supported) |
| deepseek | API key | `DEEPSEEK_API_KEY` |
| zai (GLM) | API key | `GLM_API_KEY` / `ZAI_API_KEY` |
| minimax / minimax-cn | API key | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| kimi-coding / -cn | API key | `KIMI_API_KEY` / `KIMI_CN_API_KEY` |
| alibaba (+coding-plan) | API key | `DASHSCOPE_API_KEY` / `ALIBABA_CODING_PLAN_API_KEY` |
| xiaomi | API key | `XIAOMI_API_KEY` |
| huggingface | Token | `HF_TOKEN` |
| fireworks / novita / nvidia / deepinfra / gmi / arcee / stepfun / upstage / kilocode / ai-gateway / opencode-zen / opencode-go / ollama-cloud | API key | `<NAME>_API_KEY` |
| bedrock / vertex / azure-foundry | Cloud SDK / key | AWS SDK creds / Vertex ADC / `AZURE_FOUNDRY_API_KEY` |
| custom | Config | `model.base_url` + `model.api_key` in config.yaml |

Multiple credentials per provider pool and rotate automatically (`hermes auth`).
Fallback chain when the primary fails: `hermes fallback add|remove|list`.

### User-defined model aliases

Work with `/model <name>` in CLI and every gateway platform. Resolved by
`hermes_cli/model_switch.py::resolve_alias()`; user aliases are checked BEFORE
the built-in table, so a user `sonnet`/`grok` shadows the built-in.

```yaml
# Full form
model_aliases:
  fav:
    model: claude-sonnet-4.6
    provider: anthropic
  local-qwen:
    model: qwen3.5:397b
    provider: custom
    base_url: "https://ollama.com/v1"
  theta:
    model: theta-1
    provider: custom
    base_url: "https://theta.example.com/v1"
    key_env: THETA_API_KEY        # or: api_key: "${THETA_API_KEY}"

# Short form ("provider/model"), also via CLI:
#   hermes config set model.aliases.fav openrouter/anthropic/claude-sonnet-4.6
model:
  aliases:
    fav: openrouter/anthropic/claude-sonnet-4.6
```

`/model fav` — session-scoped; add `--global` to persist as default.

An alias with its own `base_url` authenticates with its own credential
(`api_key`, which also accepts a `"${VAR}"` reference, or `key_env`). With
neither set the key is resolved from the alias HOST, never carried over from
the provider that was active before the switch.

Built-in aliases (catalog-resolved against the active provider): `sonnet`,
`opus`, `haiku`, `claude`, `gpt5`, `gpt`, `codex`, `o3`, `o4`, `gemini`,
`deepseek`, `grok`, `llama`, `qwen`, `minimax`, `nemotron`, `kimi`, `glm`,
`step`, `mimo`, `trinity`.

### Bajar el coste con modelos gratis (OpenRouter)

Cuando el usuario pide «gastar menos» o «usar los gratis», el orden es: descubrir qué
gratis sirve de verdad, probarlo con una llamada de herramienta, y solo entonces cambiar
el modelo por defecto —no al revés—.

1. **Inventario real, no el que suena.** `curl -s https://openrouter.ai/api/v1/models`
y filtrar por `id` terminado en `:free` y `supported_parameters` con `tools`: sin *tool
calling* el agente no funciona por bueno que sea el modelo. El contexto también importa
(el agente reenvía mucho historial).
2. **Probar antes de adoptar.** Una petición a `/api/v1/chat/completions` con un `tools`
mínimo y un prompt que obligue a usarla; se acepta el modelo solo si devuelve `tool_calls`
con argumentos válidos. Después, una prueba de extremo a extremo con
`hermes chat -q "ejecuta date y dime la hora"`: dos llamadas a herramientas y una respuesta
correcta es el aprobado.
3. **Los gratis se saturan por modelo, no por cuenta.** Un `:free` puede devolver 429 del
proveedor mientras otro responde en 1-2 s; el que falla se deja como alias secundario, no
como principal.
4. **Cupo diario**: 50 peticiones/día en la cuenta gratuita, 1.000/día si alguna vez se
compraron 10 $. `curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $OPENROUTER_API_KEY"`
devuelve `limit_usd`, `spend_usd` y el estado. Se dice al usuario con el número delante:
una sesión de trabajo larga agota el cupo y el respaldo empieza a costar.
5. **Cambio de proveedor**: `hermes config set model.provider openrouter` **borra
`model.base_url`** («that route belonged to deepseek») y deja el endpoint del proveedor
nuevo; es normal, no un error. `model.default` acepta el id completo
(`nvidia/nemotron-3-ultra-550b-a55b:free`), no el alias.
6. **Cadena de respaldo sin asistente interactivo**: `hermes fallback add` abre un selector,
así que en automático se escribe la lista entera con
`hermes config set fallback_providers '[{"provider":"deepseek","model":"deepseek-flash"}]'`
y se comprueba con `hermes fallback list`.
7. **Los trabajos que heredan el modelo también bajan de precio**: los cron sin `model`
fijado usan el principal; al cambiarlo pasan a gratis sin tocar cada job. Los que tienen
modelo fijado y la delegación (`delegation.model`) no se mueven solos: se avisa de cuáles
siguen de pago en vez de prometer un ahorro que no existe.

### Visión con un modelo de chat que no ve

Si el modelo principal es solo texto, `vision_analyze` falla con
`No LLM provider configured for task=vision`, porque la tarea auxiliar resuelve «auto»
contra el principal. Se arregla fijando el par auxiliar, y el modelo tiene que ser
multimodal de verdad:

```bash
hermes config set auxiliary.vision.provider openrouter
hermes config set auxiliary.vision.model "<modelo-con-visión>"
```

Un `:free` multimodal vale, pero entra en el mismo cupo de 50/día; si la cuenta no tiene
saldo, un modelo de pago barato de imagen sigue devolviendo 402 aunque el tope de la clave
sea alto —el tope no es saldo—. Y para leer una imagen sin gastar cupo: `ollama pull moondream`
(1,7 GB) y `/api/generate` con la imagen en base64, ojo, suficiente para comprobar que un
dibujo se percibe, no para leer texto pequeño.
