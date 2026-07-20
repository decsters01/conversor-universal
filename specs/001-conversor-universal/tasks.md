# Tasks: Conversor Universal

**Input**: Design documents from `/specs/001-conversor-universal/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: INCLUÍDOS - Constituição exige TDD (Test-Driven Development) com cobertura mínima de 80%

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project root structure with backend/ and frontend/ directories
- [x] T002 [P] Initialize Python project with requirements.txt (FastAPI, Pydantic, FFmpeg, Whisper, EasyOCR, PyPDF2, pdfplumber, pytest)
- [x] T003 [P] Initialize React+TypeScript project with package.json (React 18, Tailwind CSS, Axios, React Router, Jest)
- [x] T004 [P] Create backend/src/ directory structure (api/, converters/, pipeline/, models/, services/, utils/)
- [x] T005 [P] Create frontend/src/ directory structure (components/, pages/, services/, hooks/, types/)
- [x] T006 [P] Create backend/tests/ directory structure (unit/, integration/)
- [x] T007 [P] Create frontend/tests/ directory structure (components/, integration/)
- [ ] T008 [P] Configure Python virtual environment and install dependencies in backend/
- [ ] T009 [P] Configure ESLint and Prettier in frontend/
- [ ] T010 [P] Configure pytest with conftest.py in backend/tests/
- [x] T011 [P] Create .env.example with all required environment variables
- [x] T012 [P] Create README.md with project overview and setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Foundation

- [x] T013 [P] Create FileType enum in backend/src/models/enums.py
- [x] T014 [P] Create FileStatus enum in backend/src/models/enums.py
- [x] T015 [P] Create OutputFormat enum in backend/src/models/enums.py
- [x] T016 [P] Create ConversionStatus enum in backend/src/models/enums.py
- [x] T017 [P] Create File Pydantic model in backend/src/models/file.py
- [x] T018 [P] Create Conversion Pydantic model in backend/src/models/conversion.py
- [x] T019 [P] Create Result Pydantic model in backend/src/models/result.py
- [x] T020 [P] Create Pipeline Pydantic model in backend/src/models/pipeline.py
- [x] T021 Create base converter interface in backend/src/converters/base.py
- [x] T022 [P] Create file validation utilities in backend/src/utils/validators.py
- [x] T023 [P] Create helper utilities in backend/src/utils/helpers.py
- [x] T024 Setup FastAPI application with CORS in backend/src/main.py
- [x] T025 [P] Create API router structure in backend/src/api/routes.py
- [x] T026 [P] Create dependency injection in backend/src/api/dependencies.py
- [x] T027 [P] Create error handling middleware in backend/src/api/middleware.py
- [x] T028 [P] Create Pydantic schemas for API requests/responses in backend/src/schemas/

### Frontend Foundation

- [x] T029 [P] Create TypeScript type definitions in frontend/src/types/index.ts
- [x] T030 [P] Create API client service in frontend/src/services/api.ts
- [x] T031 [P] Create WebSocket service in frontend/src/services/websocket.ts
- [x] T032 [P] Configure Tailwind CSS in frontend/tailwind.config.js
- [x] T033 [P] Create global styles in frontend/src/styles/globals.css
- [x] T034 [P] Create App.tsx with React Router in frontend/src/App.tsx
- [x] T035 [P] Create index.tsx entry point in frontend/src/index.tsx
- [x] T036 [P] Create Header component in frontend/src/components/layout/Header.tsx
- [x] T037 [P] Create Footer component in frontend/src/components/layout/Footer.tsx
- [x] T038 [P] Create Button component in frontend/src/components/common/Button.tsx
- [x] T039 [P] Create ProgressBar component in frontend/src/components/common/ProgressBar.tsx
- [x] T040 [P] Create FileList component in frontend/src/components/common/FileList.tsx

### Test Infrastructure

- [x] T041 [P] Create pytest fixtures in backend/tests/conftest.py
- [x] T042 [P] Create test factories for File, Conversion, Result in backend/tests/factories.py
- [x] T043 [P] Configure Jest in frontend/jest.config.js
- [x] T044 [P] Create test utilities in frontend/tests/utils/

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Converter Arquivos para Texto (Priority: P1) 🎯 MVP

**Goal**: Permitir ao usuário adicionar arquivos via pasta "input" ou seleção individual e converter todos para texto

**Independent Test**: Adicionar arquivos via pasta ou seleção individual, converter e verificar se todos são convertidos para texto corretamente

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation (TDD)**

- [x] T045 [P] [US1] Contract test for GET /formats in backend/tests/contract/test_formats.py
- [x] T046 [P] [US1] Contract test for POST /folders/validate in backend/tests/contract/test_folders.py
- [x] T047 [P] [US1] Contract test for POST /conversions in backend/tests/contract/test_conversions.py
- [x] T048 [P] [US1] Unit test for VideoConverter in backend/tests/unit/test_video_converter.py
- [x] T049 [P] [US1] Unit test for AudioConverter in backend/tests/unit/test_audio_converter.py
- [x] T050 [P] [US1] Unit test for ImageConverter in backend/tests/unit/test_image_converter.py
- [x] T051 [P] [US1] Unit test for PdfConverter in backend/tests/unit/test_pdf_converter.py
- [x] T052 [P] [US1] Unit test for PipelineEngine in backend/tests/unit/test_pipeline.py
- [x] T053 [P] [US1] Unit test for FileService in backend/tests/unit/test_file_service.py
- [x] T054 [P] [US1] Unit test for ConversionService in backend/tests/unit/test_conversion_service.py
- [x] T055 [P] [US1] Integration test for folder validation flow in backend/tests/integration/test_folder_validation.py
- [x] T056 [P] [US1] Integration test for conversion flow in backend/tests/integration/test_conversion_flow.py

### Backend Implementation for User Story 1

- [x] T057 [P] [US1] Implement VideoConverter in backend/src/converters/video.py
- [x] T058 [P] [US1] Implement AudioConverter (Whisper, pt-BR) in backend/src/converters/audio.py
- [x] T059 [P] [US1] Implement ImageConverter (EasyOCR) in backend/src/converters/image.py
- [x] T060 [P] [US1] Implement PdfConverter (pdfplumber) in backend/src/converters/pdf.py
- [x] T061 [US1] Implement PipelineEngine in backend/src/pipeline/engine.py
- [x] T062 [US1] Implement PipelineSteps in backend/src/pipeline/steps.py
- [x] T063 [US1] Implement FileService in backend/src/services/file_service.py
- [x] T064 [US1] Implement ConversionService in backend/src/services/conversion_service.py
- [x] T065 [US1] Implement GET /formats endpoint in backend/src/api/routes.py
- [x] T066 [US1] Implement POST /folders/validate endpoint in backend/src/api/routes.py
- [x] T067 [US1] Implement POST /conversions endpoint in backend/src/api/routes.py
- [x] T068 [US1] Implement GET /conversions/{id} endpoint in backend/src/api/routes.py
- [x] T069 [US1] Implement GET /conversions endpoint in backend/src/api/routes.py

### Frontend Implementation for User Story 1

- [x] T070 [P] [US1] Create FolderSelector component in frontend/src/components/features/FolderSelector.tsx
- [x] T071 [P] [US1] Create FileSelector component in frontend/src/components/features/FileSelector.tsx
- [x] T072 [P] [US1] Create OutputFormatSelector component in frontend/src/components/features/OutputFormatSelector.tsx
- [x] T073 [US1] Create Home page in frontend/src/pages/Home.tsx
- [x] T074 [US1] Create useConversion hook in frontend/src/hooks/useConversion.ts
- [x] T075 [US1] Integrate folder validation API in FolderSelector
- [x] T076 [US1] Integrate conversion API in Home page

**Checkpoint**: User Story 1 complete - MVP ready for testing

---

## Phase 4: User Story 2 - Selecionar Formato de Saída (Priority: P2)

**Goal**: Permitir ao usuário escolher o formato de saída (texto completo, apenas áudio, apenas OCR, etc.)

**Independent Test**: Selecionar diferentes formatos de saída e verificar se a conversão segue o formato escolhido

### Tests for User Story 2 ⚠️

- [x] T077 [P] [US2] Unit test for output format selection logic in backend/tests/unit/test_output_formats.py
- [x] T078 [P] [US2] Integration test for audio-only conversion in backend/tests/integration/test_audio_only.py
- [x] T079 [P] [US2] Integration test for OCR-only conversion in backend/tests/integration/test_ocr_only.py
- [x] T080 [P] [US2] Frontend component test for OutputFormatSelector in frontend/tests/components/OutputFormatSelector.test.tsx

### Backend Implementation for User Story 2

- [x] T081 [US2] Update PipelineEngine to handle different output formats in backend/src/pipeline/engine.py
- [x] T082 [US2] Update ConversionService with format-specific logic in backend/src/services/conversion_service.py
- [x] T083 [US2] Update POST /conversions to validate output_format in backend/src/api/routes.py

### Frontend Implementation for User Story 2

- [x] T084 [US2] Update OutputFormatSelector with all format options in frontend/src/components/features/OutputFormatSelector.tsx
- [x] T085 [US2] Update Home page to pass format to conversion in frontend/src/pages/Home.tsx

**Checkpoint**: User Stories 1 AND 2 both work independently

---

## Phase 5: User Story 3 - Visualizar Progresso em Tempo Real (Priority: P3)

**Goal**: Permitir ao usuário ver o progresso da conversão em tempo real com atualizações de cada arquivo

**Independent Test**: Iniciar conversão e verificar se a barra de progresso é atualizada corretamente via WebSocket

### Tests for User Story 3 ⚠️

- [x] T086 [P] [US3] Unit test for ProgressService in backend/tests/unit/test_progress_service.py
- [x] T087 [P] [US3] Integration test for WebSocket progress in backend/tests/integration/test_websocket.py
- [x] T088 [P] [US3] Frontend component test for ConversionProgress in frontend/tests/components/ConversionProgress.test.tsx

### Backend Implementation for User Story 3

- [x] T089 [US3] Implement ProgressService with WebSocket in backend/src/services/progress_service.py
- [x] T090 [US3] Implement WebSocket endpoint in backend/src/api/routes.py
- [x] T091 [US3] Update ConversionService to emit progress events in backend/src/services/conversion_service.py
- [x] T092 [US3] Implement POST /conversions/{id}/pause endpoint in backend/src/api/routes.py
- [x] T093 [US3] Implement POST /conversions/{id}/resume endpoint in backend/src/api/routes.py
- [x] T094 [US3] Implement POST /conversions/{id}/cancel endpoint in backend/src/api/routes.py

### Frontend Implementation for User Story 3

- [x] T095 [US3] Create ConversionProgress component in frontend/src/components/features/ConversionProgress.tsx
- [x] T096 [US3] Create useProgress hook in frontend/src/hooks/useProgress.ts
- [x] T097 [US3] Integrate WebSocket for real-time updates in ConversionProgress
- [x] T098 [US3] Add pause/resume/cancel buttons to ConversionProgress

**Checkpoint**: User Stories 1, 2, AND 3 all work independently

---

## Phase 6: User Story 4 - Baixar Resultados (Priority: P4)

**Goal**: Permitir ao usuário selecionar onde salvar e baixar resultados (individual ou ZIP)

**Independent Test**: Após conversão concluída, verificar se download funciona e arquivos estão corretos

### Tests for User Story 4 ⚠️

- [x] T099 [P] [US4] Contract test for GET /results/{id}/download in backend/tests/contract/test_downloads.py
- [x] T100 [P] [US4] Contract test for GET /conversions/{id}/download in backend/tests/contract/test_downloads.py
- [x] T101 [P] [US4] Integration test for download flow in backend/tests/integration/test_download.py
- [x] T102 [P] [US4] Frontend component test for ResultsList in frontend/tests/components/ResultsList.test.tsx

### Backend Implementation for User Story 4

- [x] T103 [P] [US4] Implement PackagingService in backend/src/services/packaging_service.py
- [x] T104 [US4] Implement GET /conversions/{id}/results endpoint in backend/src/api/routes.py
- [x] T105 [US4] Implement GET /results/{id}/download endpoint in backend/src/api/routes.py
- [x] T106 [US4] Implement GET /conversions/{id}/download endpoint in backend/src/api/routes.py
- [x] T107 [US4] Implement output directory creation in FileService

### Frontend Implementation for User Story 4

- [x] T108 [P] [US4] Create OutputFolderSelector component in frontend/src/components/features/OutputFolderSelector.tsx
- [x] T109 [P] [US4] Create ResultsList component in frontend/src/components/features/ResultsList.tsx
- [x] T110 [US4] Create Results page in frontend/src/pages/Results.tsx
- [x] T111 [US4] Implement individual file download in ResultsList
- [x] T112 [US4] Implement ZIP download in ResultsList

**Checkpoint**: All 4 user stories complete and independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T113 [P] Create Dockerfile for backend in backend/Dockerfile
- [x] T114 [P] Create Dockerfile for frontend in frontend/Dockerfile
- [x] T115 [P] Create docker-compose.yml in root
- [x] T116 [P] Add API documentation with Swagger in backend/src/main.py
- [x] T117 [P] Add comprehensive error messages in Portuguese
- [x] T118 Implement retry logic for failed conversions in backend/src/services/conversion_service.py
- [x] T119 Add file size validation (max 1GB) in backend/src/utils/validators.py
- [x] T120 Add input sanitization for file paths in backend/src/utils/validators.py
- [ ] T121 [P] Run quickstart.md validation scenarios
- [ ] T122 [P] Verify test coverage >= 80% for backend
- [ ] T123 [P] Verify test coverage >= 80% for frontend

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - MVP
- **User Story 2 (Phase 4)**: Depends on Foundational - Can run in parallel with US1
- **User Story 3 (Phase 5)**: Depends on Foundational - Can run in parallel with US1/US2
- **User Story 4 (Phase 6)**: Depends on US1 (needs conversion results)
- **Polish (Phase 7)**: Depends on all user stories complete

### User Story Dependencies

- **US1 (P1)**: Can start after Foundational - No dependencies on other stories
- **US2 (P2)**: Can start after Foundational - May integrate with US1 but independently testable
- **US3 (P3)**: Can start after Foundational - Enhances US1/US2 but independently testable
- **US4 (P4)**: Depends on US1 - Needs conversion results to download

### Within Each User Story

- Tests MUST be written and FAIL before implementation (TDD)
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational completes, US1/US2/US3 can start in parallel
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (TDD - RED phase):
Task: "Contract test for GET /formats in backend/tests/contract/test_formats.py"
Task: "Contract test for POST /folders/validate in backend/tests/contract/test_folders.py"
Task: "Contract test for POST /conversions in backend/tests/contract/test_conversions.py"
Task: "Unit test for VideoConverter in backend/tests/unit/test_video_converter.py"
Task: "Unit test for AudioConverter in backend/tests/unit/test_audio_converter.py"
Task: "Unit test for ImageConverter in backend/tests/unit/test_image_converter.py"
Task: "Unit test for PdfConverter in backend/tests/unit/test_pdf_converter.py"
Task: "Unit test for PipelineEngine in backend/tests/unit/test_pipeline.py"

# Launch all converters together (GREEN phase):
Task: "Implement VideoConverter in backend/src/converters/video.py"
Task: "Implement AudioConverter (Whisper, pt-BR) in backend/src/converters/audio.py"
Task: "Implement ImageConverter (EasyOCR) in backend/src/converters/image.py"
Task: "Implement PdfConverter (pdfplumber) in backend/src/converters/pdf.py"

# Launch frontend components together:
Task: "Create FolderSelector component in frontend/src/components/features/FolderSelector.tsx"
Task: "Create FileSelector component in frontend/src/components/features/FileSelector.tsx"
Task: "Create OutputFormatSelector component in frontend/src/components/features/OutputFormatSelector.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (MVP - Core conversion)
   - Developer B: User Story 2 (Format selection)
   - Developer C: User Story 3 (Progress visualization)
3. Developer A continues with User Story 4 (Downloads)
4. Stories complete and integrate independently

---

## Summary

- **Total Tasks**: 123
- **Phase 1 Setup**: 12 tasks
- **Phase 2 Foundational**: 32 tasks
- **User Story 1 (P1 - MVP)**: 32 tasks
- **User Story 2 (P2)**: 9 tasks
- **User Story 3 (P3)**: 13 tasks
- **User Story 4 (P4)**: 14 tasks
- **Phase 7 Polish**: 11 tasks

**Parallel Opportunities**: High - Most tasks within each phase can run in parallel

**Independent Test Criteria**:
- **US1**: Convert folder/files with mixed types → all files converted to text (pt-BR)
- **US2**: Select output format → conversion follows selected format
- **US3**: Start conversion → real-time progress updates visible via WebSocket
- **US4**: Complete conversion → download results as individual files or ZIP to selected folder

**Suggested MVP Scope**: User Story 1 only (T045-T076)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (TDD - RED phase)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Transcrição de áudio SEMPRE em português brasileiro (conforme clarificação)
- Entrada de arquivos: pasta "input" OU seleção individual (conforme clarificação)
- Saída: usuário seleciona onde salvar (conforme clarificação)