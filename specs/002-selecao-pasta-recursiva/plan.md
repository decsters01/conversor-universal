# Implementation Plan: Seleção de Pasta com Busca Recursiva

**Date**: 2026-07-18  
**Feature**: `specs/002-selecao-pasta-recursiva`  
**Status**: Implemented

## Summary

Adicionar botão **Selecionar Pasta** com diálogo nativo do SO e garantir varredura recursiva de subpastas na validação e conversão.

## Technical Approach

| Camada | Mudança |
|--------|---------|
| Backend | `POST /folders/browse` via diálogo nativo (tkinter); `validate_folder_for_conversion` sempre com `recursive=True` |
| Frontend | `FolderSelector` com botão "Selecionar Pasta"; texto de ajuda sobre subpastas |
| Contrato | Atualizar `api-contract.md` |

## Files Touched

- `backend/src/utils/helpers.py` — `open_native_folder_dialog`
- `backend/src/utils/validators.py` — resposta com `path` + `recursive`
- `backend/src/api/routes.py` — endpoint browse
- `frontend/src/components/features/FolderSelector.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/types/index.ts`
- `frontend/src/pages/Home.tsx`
- Specs: `002-selecao-pasta-recursiva/*`, clarificação em `001`

## Testing

1. Abrir app → modo Pasta → **Selecionar Pasta** → escolher pasta com subpastas
2. Confirmar totais incluem arquivos aninhados
3. Cancelar diálogo → estado inalterado
4. Digitar caminho + Validar → mesma busca recursiva
