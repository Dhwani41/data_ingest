# Solution Architecture

## Component Diagram

```mermaid
graph TD
    User[User] -->|Uploads PDF| FE[Frontend (HTML/JS)]
    FE -->|POST /upload| API[FastAPI Backend]
    
    subgraph "Backend Services"
        API -->|1. Read File| PDFProc[PDF Processor (PyMuPDF)]
        PDFProc -->|2. Convert to Images (300 DPI)| IMG[Image Data]
        API -->|3. Send Images + Prompt| LLM[LangChain / Gemini Client]
        LLM -->|4. API Call| Google[Google Gemini API]
        Google -->|5. Return JSON| LLM
        LLM -->|6. Validated Data| API
        API -->|7. Persistence| DB[(SQLite Database)]
    end
    
    style User fill:#f9f,stroke:#333
    style FE fill:#bbf,stroke:#333
    style API fill:#bfb,stroke:#333
    style Google fill:#fbb,stroke:#333
```

## Sequence Diagram (Extraction Flow)

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant API as FastAPI Server
    participant PDF as PyMuPDF
    participant AI as Gemini Vision
    participant DB as SQLite DB

    User->>FE: Upload Catalog PDF
    FE->>API: POST /upload (File)
    activate API
    
    API->>PDF: Open PDF
    loop For Each Page
        PDF->>PDF: Render Page to Image (300 DPI)
        PDF-->>API: Return Image Bytes
        
        API->>AI: Invoke(Image, Prompt)
        activate AI
        AI-->>API: Return text/JSON
        deactivate AI
        
        API->>API: Parse & Validate JSON
    end
    
    API-->>FE: Return Product List (JSON)
    deactivate API
    
    User->>FE: Review & Click "Save"
    FE->>API: POST /save (Products)
    activate API
    API->>DB: Insert Records
    DB-->>API: Success
    API-->>FE: Confirmation
    deactivate API
```
