# Product Requirements Document (PRD)

## Product Name
**Catalog Ingestion AI**

## Vision
To eliminate manual data entry in retail inventory management by creating an intelligent system that can "see" and understand complex vendor catalogs just like a human expert, but at machine speed and scale.

## Description
A web-based tool that allows inventory managers to upload PDF vendor catalogs. The system uses advanced computer vision (Google Gemini) to identify products, extract structured data (SKU, Name, Price), and save it directly to a database, replacing hours of manual typing with minutes of automated processing.

## Team
*   **Product Manager**: [User]
*   **Lead Developer**: Antigravity (AI Assistant)
*   **QA/Tester**: [User]

## Timing
*   **MVP Release**: Immediate (Current Status)
*   **V2 (Batch Processing)**: Q2 2026
*   **V3 (ERP Integration)**: Q3 2026

## Status
**On Track** - MVP is functionally complete. The system currently handles PDF uploads, performs high-fidelity vision-based extraction, handles API rate limits, and persists data to SQLite.

## Background
Retailers and distributors receive hundreds of PDF catalogs from vendors. These documents have inconsistent layouts, complex tables, and visual cues (like images associated with SKUs) that traditional text scrapers fail to handle. Current manual entry is a bottleneck for listing new products.

## Strategic Imperatives
*   **Operational Efficiency**: Reduce time-to-web for new inventory by 90%.
*   **Data Accuracy**: Eliminate human error in SKU and price entry.
*   **Scalability**: Enable the business to onboard more vendors without adding headcount.

## Metrics
*   **Extraction Accuracy**: % of fields correctly identified without human edit (Target: >95%).
*   **Processing Time**: Average time to process a single page (Target: <15 seconds).
*   **User Correction Rate**: Average number of edits required per page.

## Personas
*   **Alex, the Inventory Manager**: Detail-oriented, overwhelmed by paperwork. Wants to get products online quickly to start selling. Hates data entry.
*   **Sam, the Store Owner**: Cares about accuracy. Incorrect prices mean lost revenue. Needs a reliable system.

## Use Cases
1.  **Single Page Upload**: Alex uploads a 1-page PDF flyer. The system extracts 10 items. Alex verifies them and clicks save.
2.  **Complex Layout**: Sam uploads a catalog with "2-way" and "3-way" diverters listed under one image. The system correctly creates separate entries for each SKU.
3.  **Error Recovery**: The API hits a rate limit during a large upload. The system automatically retries and eventually succeeds without crashing.

## Assumptions
*   **Visual Consistency**: Vendors use consistent visual patterns (e.g., bold SKUs) to denote products.
*   **API Availability**: Google Gemini API will remain accessible and cost-effective.
*   **Human-in-the-Loop**: A human verification step is currently necessary and acceptable for the MVP.

## Investment Required
*   **Development**: 1 Developer (AI Agent).
*   **Infastructure**: Local machine for hosting (MVP), Google Cloud API costs (variable based on usage).
*   **Tools**: Python, FastAPI, SQLite, PyMuPDF.

## Product Architecture and Components
*   **Frontend**: HTML/CSS/JS interface for file upload and data review.
*   **Backend API**: FastAPI (Python) server handling HTTP requests.
*   **Image Processor**: PyMuPDF converting PDFs to high-DPI (300 DPI) images.
*   **Intelligence Layer**: LangChain integration with Google Gemini 2.5 Flash Lite (Vision).
*   **Resilience Layer**: Tenacity library handling backoff/retry for API calls.
*   **Storage**: SQLite database (`products.db`).

> [!NOTE]
> See [architecture.md](architecture.md) for detailed Component and Sequence diagrams.

## Core Features
1.  **High-Fidelity Rendering**: Converts PDFs to 300 DPI images to capture fine print.
2.  **Vision-First Extraction**: Uses a "Meticulous Specialist" prompt strategy to identify SKU anchors and group related text.
3.  **Structured Output**: Enforces strict JSON output for SKU, Name, Price, and Description.
4.  **Auto-Retry**: Automatically waits and retries if the AI service is busy (429 errors).
5.  **Database Persistence**: Simple one-click saving of verified data.

## User Experience (UX) and User Interface (UI)
*   **UX Principle**: "Upload and Review." The user should feel like they are just checking the AI's work, not doing the work themselves.
*   **UI Layout**: Clean, single-page application.
    *   Top: File upload zone (drag & drop).
    *   Middle: Loading spinner with status updates.
    *   Bottom: Editable grid of extracted products.
    *   Footer: "Save to Database" button that provides instant feedback.

## Acceptance Criteria
*   [x] System accepts PDF files up to 10MB.
*   [x] SKUs are extracted even if they contain complex alphanumeric characters.
*   [x] Prices are extracted as numbers (0.00 if missing).
*   [x] The system creates a separate entry for every unique SKU found.
*   [x] Data is persisted to `products.db` upon user confirmation.

## Scope
*   **In Scope**: Single-file PDF processing, vision-based extraction, local database storage, retry logic.
*   **Out of Scope (MVP)**: User authentication, multi-user support, batch processing of folders, integration with Shopify/WooCommerce (saved for V3).

## Open Questions
*   How will the system perform with extremely large catalogs (100+ pages)? (Need to test memory usage).
*   Do we need a "custom prompt" feature for different vendors, or will one generic "meticulous" prompt work for all?
*   Should we add an "undo" feature for the database saves?
