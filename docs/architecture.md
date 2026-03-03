# Architecture Documentation

## Overview
The Shopify Neural Merchandising Co-Pilot is a real-time, event-driven system designed to identify unfulfilled customer intent (search gaps) and automatically generate AI-driven product concepts.

## Data Flow Diagram

```mermaid
graph TD
    subgraph Producers
        P[Search Producer] -->|raw_search_events| K[Kafka]
    end

    subgraph Speed Layer
        C[Kafka Consumer] -->|Increment| R[Redis]
        C -->|Broadcast| WS[WebSocket Manager]
        C -->|Embedding| E[Sentence-BERT]
        E -->|Upsert| W[Weaviate]
    end

    subgraph Batch Layer
        C -->|Insert| CH[ClickHouse]
    end

    subgraph Analytics Layer
        GD[Gap Detection Job] -->|Query| W
        GD -->|DBSCAN| CL[Cluster Metadata]
        CL -->|Persist| PG[PostgreSQL]
        
        BG[Brief Generator] -->|Analyze| PG
        BG -->|Prompt| LLM[Google Gemini API]
        LLM -->|Brief| PG
    end

    subgraph Frontend
        D[Dashboard] -->|Fetch| API[FastAPI]
        API -->|Query| PG
        API -->|Query| CH
        API -->|Query| R
        D -->|Connect| WS
    end
```

## Component Breakdown

### 1. Ingestion Layer
- **Kafka**: Acts as the central event bus for decoupling consumers from producers.
- **Consumer Service**: A FastAPI-based asynchronous consumer that routes data to the speed and batch layers.

### 2. Speed Layer (Real-Time)
- **Redis**: Maintains high-speed counters for failed search counts, used for immediate dashboard visibility.
- **Weaviate**: A vector database storing high-dimensional embeddings of failed search queries for similarity search and clustering.
- **WebSocket Manager**: Broadcasts live updates to the frontend as soon as a failure is detected.

### 3. Batch Layer (Historical Analytics)
- **ClickHouse**: A columnar OLAP database used for long-term historical storage and complex revenue projection queries.

### 4. Intelligence Layer (AI/ML)
- **Embedding Service**: Uses `all-MiniLM-L6-v2` (Sentence-Transformers) to convert raw text into 384-dimensional vectors.
- **Gap Detection Job**: A scheduled process that performs DBSCAN clustering on failed searches to identify significant "gaps" (e.g., clusters with >50 queries).
- **LLM Brief Generator**: Leverages the Gemini 2.0 Flash API to transform a cluster of raw queries into a structured product brief (name, description, features, price).

### 5. API & Dashboard
- **FastAPI**: Serves as the consolidated backend for both real-time counters and historical gap reports.
- **Next.js**: A React-based frontend providing a responsive, glass-morphic dashboard with live charts and deep-dive gap analysis pages.
