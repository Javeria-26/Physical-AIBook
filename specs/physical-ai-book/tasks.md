---
description: "Task list for Physical AI & Humanoid Robotics Book with RAG Chatbot - Updated with MDX Compilation Fixes"
---

# Tasks: Physical AI & Humanoid Robotics Book - MDX Compilation Fixes

**Input**: Design documents from `/specs/physical-ai-book/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/website/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure with Docusaurus and backend directories
- [x] T002 Initialize Node.js project for Docusaurus website in website/
- [x] T003 [P] Initialize Python project for backend with FastAPI dependencies in backend/
- [x] T004 [P] Configure linting and formatting tools for both frontend and backend

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Set up Docusaurus configuration with proper site metadata in website/docusaurus.config.ts
- [x] T006 [P] Configure backend API routing and middleware structure in backend/main.py
- [x] T007 [P] Setup OpenAI client integration for embeddings and text generation in backend/utils/openai_client.py
- [x] T008 [P] Implement Qdrant client for vector storage in backend/utils/qdrant_client.py
- [x] T009 Create database models for metadata storage in backend/models/database.py
- [x] T010 Configure error handling and logging infrastructure for backend
- [x] T011 Setup environment configuration management with .env files

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Book Content Creation (Priority: P1) 🎯 MVP

**Goal**: Create comprehensive book content covering all required modules: Quarter Overview, ROS 2, Digital Twins, NVIDIA Isaac, VLA, and Capstone project

**Independent Test**: Verify all book modules are accessible through Docusaurus navigation and contain comprehensive technical content

### Implementation for User Story 1

- [x] T012 [P] [US1] Create introduction and quarter overview content in website/docs/intro.md
- [x] T013 [P] [US1] Create ROS 2 module content in website/docs/module-1-ros2.md
- [x] T014 [P] [US1] Create Digital Twins module content in website/docs/module-2-digital-twins.md
- [x] T015 [P] [US1] Create NVIDIA Isaac module content in website/docs/module-3-nvidia-isaac.md
- [x] T016 [P] [US1] Create VLA module content in website/docs/module-4-vla.md
- [x] T017 [P] [US1] Create Capstone project content in website/docs/capstone-autonomous-humanoid.md
- [x] T018 [US1] Configure sidebar navigation for all book modules in website/sidebars.ts
- [x] T019 [US1] Implement front page design with academic publisher style in website/src/pages/index.tsx
- [x] T020 [US1] Update Docusaurus configuration with book metadata in website/docusaurus.config.ts

**Checkpoint**: At this point, the complete book with all modules should be accessible and readable

---

## Phase 4: User Story 2 - RAG Backend Implementation (Priority: P2)

**Goal**: Implement FastAPI backend with Qdrant vector storage and Neon Postgres for metadata, enabling document ingestion and semantic search

**Independent Test**: Verify backend API endpoints can ingest documents and respond to queries with contextually relevant results

### Implementation for User Story 2

- [x] T021 [P] [US2] Implement database service for Neon Postgres integration in backend/services/database_service.py
- [x] T022 [P] [US2] Create document models and schemas in backend/models/rag_models.py
- [x] T023 [US2] Implement RAG service for query processing in backend/services/rag_service.py
- [x] T024 [US2] Create ingestion pipeline for processing documents in backend/pipelines/document_ingestion.py
- [x] T025 [US2] Implement RAG API endpoints in backend/api/rag_api.py
- [x] T026 [US2] Implement ingestion API endpoints in backend/api/ingestion_api.py
- [x] T027 [US2] Create health check API endpoints in backend/api/health_api.py
- [x] T028 [US2] Implement document processing utilities in backend/utils/document_processor.py

**Checkpoint**: At this point, the backend should be able to ingest documents and respond to queries

---

## Phase 5: User Story 3 - Chatbot UI Integration (Priority: P3)

**Goal**: Create React chatbot component for Docusaurus that integrates with the RAG backend and allows users to ask questions about book content

**Independent Test**: Verify chatbot component can communicate with backend, accept user queries, and display contextually relevant responses with source attribution

### Implementation for User Story 3

- [x] T029 [US3] Create chatbot React component in website/src/components/Chatbot/index.tsx
- [x] T030 [US3] Create chatbot CSS module in website/src/components/Chatbot/Chatbot.module.css
- [x] T031 [US3] Implement text selection integration for contextual queries
- [x] T032 [US3] Add source attribution display for chatbot responses
- [x] T033 [US3] Create chatbot integration documentation in website/docs/chatbot-integration.md
- [x] T034 [US3] Update sidebar with chatbot documentation in website/sidebars.ts

**Checkpoint**: At this point, users should be able to ask questions about the book content through the chatbot interface

---

## Phase 6: User Story 4 - Document Ingestion Pipeline (Priority: P4)

**Goal**: Create automated pipeline to ingest existing book content into the RAG system for querying

**Independent Test**: Verify the ingestion pipeline can process Docusaurus markdown files and store them in the vector database

### Implementation for User Story 4

- [x] T035 [US4] Create document ingestion script in backend/scripts/ingest_documents.py
- [x] T036 [US4] Create database initialization script in backend/scripts/init_db.py
- [x] T037 [US4] Test document ingestion with book content from website/docs/
- [x] T038 [US4] Verify documents are properly chunked and stored in Qdrant

**Checkpoint**: At this point, all book content should be ingested and searchable through the RAG system

---

## Phase 7: User Story 5 - Deployment and Configuration (Priority: P5)

**Goal**: Prepare the complete system for deployment to GitHub Pages (frontend) and cloud hosting (backend)

**Independent Test**: Verify both frontend and backend can be deployed and communicate properly in production environment

### Implementation for User Story 5

- [x] T039 [US5] Create deployment configuration files and documentation
- [x] T040 [US5] Set up GitHub Pages deployment workflow in website/
- [x] T041 [US5] Create Docker configuration for backend deployment in backend/
- [x] T042 [US5] Update environment configuration templates in backend/.env.example
- [x] T043 [US5] Create comprehensive README with setup and deployment instructions
- [x] T044 [US5] Create testing and deployment guides in backend/docs/

**Checkpoint**: At this point, the complete system should be deployable and functional

---

## Phase 8: MDX Compilation Fixes (Cross-cutting concern)

**Goal**: Fix MDX compilation errors caused by invalid syntax in book documentation files, specifically addressing JSX identifiers that start with numeric characters

**Independent Test**: Verify Docusaurus build completes without MDX compilation errors

### Implementation for MDX Compilation Fixes

- [x] T045 [P] Identify MDX compilation errors in docs/responsiveness-summary.md and docs/responsiveness-validation.md
- [x] T046 [P] Fix headers starting with numbers (e.g., `### 1. Main Website Styles` → `### Main Website Styles - 1`) in docs/responsiveness-summary.md
- [x] T047 [P] Fix headers starting with numbers in docs/responsiveness-validation.md
- [x] T048 [P] Fix less-than signs followed by numbers (e.g., `<480px` → `` `<480px` ``) in docs/responsiveness-summary.md
- [x] T049 [P] Fix less-than signs followed by numbers in docs/responsiveness-validation.md
- [x] T050 [P] Run Docusaurus build to verify all MDX compilation errors are resolved

**Checkpoint**: At this point, all documentation files should compile successfully without MDX errors

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T051 [P] Documentation updates in website/docs/
- [x] T052 Code cleanup and refactoring across all components
- [x] T053 Performance optimization for both frontend and backend
- [x] T054 Security hardening for API endpoints and database connections
- [x] T055 Final testing and validation of complete system

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **MDX Fixes (Phase 8)**: Can run in parallel with any phase but must complete before final build
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P3)**: Depends on User Story 2 (backend must be available)
- **User Story 4 (P4)**: Depends on User Story 2 (backend must be available)
- **User Story 5 (P5)**: Depends on all previous stories being complete

### Within Each User Story

- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- User Stories 1 and 2 can be worked on in parallel after foundational phase
- All models within a story marked [P] can run in parallel
- MDX fixes can be applied in parallel with other development

---

## Parallel Example: MDX Compilation Fixes

```bash
# Launch MDX fixes for both files together:
Task: "Fix headers starting with numbers in docs/responsiveness-summary.md"
Task: "Fix headers starting with numbers in docs/responsiveness-validation.md"
Task: "Fix less-than signs followed by numbers in docs/responsiveness-summary.md"
Task: "Fix less-than signs followed by numbers in docs/responsiveness-validation.md"
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2)
1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Book Content)
4. Complete Phase 4: User Story 2 (RAG Backend)
5. Complete Phase 6: User Story 4 (Document Ingestion)
6. **STOP and VALIDATE**: Test book content with RAG system
7. Deploy/demo if ready

### Incremental Delivery
1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test book content independently → Deploy/Demo
3. Add User Story 2 → Test RAG backend independently → Deploy/Demo
4. Add User Story 4 → Test document ingestion → Deploy/Demo
5. Add User Story 3 → Test chatbot integration → Deploy/Demo
6. Add User Story 5 → Test deployment → Deploy/Demo

### Parallel Team Strategy
With multiple developers:
1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Book Content)
   - Developer B: User Story 2 (RAG Backend)
   - Developer C: User Story 3 (Chatbot UI) - waits for User Story 2
3. User Story 4 (Ingestion) can proceed after User Story 2
4. User Story 5 (Deployment) after all other stories
5. MDX fixes can be applied by any developer as needed

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- MDX compilation fixes were applied to address JSX syntax errors in documentation files