# Smoke checklist — Instalador self-contained (T012)

**Feature**: `007-installer-self-contained`  
**Ambiente**: Windows 10/11 x64 limpo (sem Python/FFmpeg no PATH, se possível)

| # | Passo | Esperado | OK? |
|---|--------|----------|-----|
| 1 | Rodar `Conversor Universal-Setup-*.exe` e escolher pasta | Instalação conclui | [ ] |
| 2 | Abrir atalho do app | Janela com UI React em menos de 30s | [ ] |
| 3 | `http://127.0.0.1:8000/health` | JSON `healthy` | [ ] |
| 4 | Converter áudio curto (menos de 1 min) offline | Transcrição Whisper tiny ok | [ ] |
| 5 | Desconectar FFmpeg do PATH do sistema (se houver) e converter de novo | Continua ok (FFmpeg empacotado) | [ ] |
| 6 | Inspecionar pasta instalada / staging | Sem `.rdp`, `.ex5`, `.env`, vídeos de teste | [ ] |
| 7 | Confirmar bind | Backend não aceita LAN (só 127.0.0.1) | [ ] |

Notas: sem code signing — SmartScreen pode avisar. Dados de usuário em `%APPDATA%\ConversorUniversal\`.
