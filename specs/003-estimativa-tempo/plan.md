# Implementation Plan: Estimativa de Tempo

**Date**: 2026-07-18  
**Feature**: `specs/003-estimativa-tempo`  
**Status**: Implemented

## Approach

- Backend calcula `estimated_time_remaining` após cada arquivo (média × restantes).
- Frontend faz poll a cada 1,5s e também calcula ETA local como fallback.
- Antes do 1º arquivo: "Calculando estimativa…".
- Mostra também tempo decorrido.
