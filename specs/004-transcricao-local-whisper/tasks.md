# Tasks: Transcrição Local Whisper

**Input**: Design documents from `/specs/004-transcricao-local-whisper/`
**Prerequisites**: plan.md, spec.md, research.md, quickstart.md

## Phase 1: Setup

- [x] T001 Add `faster-whisper` to `backend/requirements.txt`
- [x] T002 Set default `WHISPER_MODEL=tiny` in `.env.example`

## Phase 2: Implementation (US1)

- [x] T003 [US1] Rewrite `backend/src/converters/audio.py` to use local Whisper (`faster-whisper`), language `pt`, model from env (default `tiny`)
- [x] T004 [US1] Map download/runtime errors to clear Portuguese `ConversionError` messages (FR-005)
- [x] T005 [US1] Keep video→text chain working via existing `VideoConverter._convert_to_text` (FR-006)

## Phase 3: Tests

- [x] T006 [P] Update `backend/tests/unit/test_audio_converter.py` to mock Whisper instead of `recognize_google`
- [x] T007 Run unit tests for audio converter

## Phase 4: Verify

- [x] T008 Install deps and ensure `tiny` model downloads / loads
- [x] T009 Smoke: convert short audio/video to text without WinError 10060
