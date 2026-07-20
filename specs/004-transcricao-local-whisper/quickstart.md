# Quickstart: Transcrição Local Whisper

## Pré-requisitos

- Python 3.11+
- FFmpeg no PATH
- ~100 MB livres para o modelo `tiny`
- Internet **apenas** na primeira execução (download do modelo)

## Instalação

```powershell
cd backend
pip install -r requirements.txt
```

## Variáveis (.env)

```env
WHISPER_MODEL=tiny
WHISPER_LANGUAGE=pt
```

## Verificar

```powershell
python -c "from faster_whisper import WhisperModel; m=WhisperModel('tiny', device='cpu', compute_type='int8'); print('ok', m)"
```

Na primeira chamada o modelo é baixado automaticamente.

## Cache

Modelos ficam em cache Hugging Face / CTranslate2. Se corrompido:

```powershell
# Remover cache do modelo tiny (ajuste o path se necessário)
Remove-Item -Recurse -Force "$env:USERPROFILE\.cache\huggingface\hub\*faster-whisper-tiny*" -ErrorAction SilentlyContinue
```

## Teste manual

1. Subir backend + frontend (`start.bat`)
2. Selecionar um vídeo/áudio curto
3. Formato de saída: texto
4. Converter — deve concluir sem WinError 10060
