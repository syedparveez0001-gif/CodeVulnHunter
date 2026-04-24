# CodeVulnHunter Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    CodeVulnHunter System                        │
│                  Python Vulnerability Scanner                   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────┐    HTTP/REST API    ┌─────────────────────┐
│   Frontend (React)  │ ◄─────────────────► │   Backend (FastAPI) │
│                     │                     │                     │
│ • User Interface    │                     │ • REST Endpoints    │
│ • Code Input Form   │                     │ • Validation        │
│ • Results Display   │                     │ • Analysis Engine   │
└─────────────────────┘                     └─────────────────────┘
                                                          │
                                                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Analysis Engine                              │
│                     (analysis.py)                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │  Regex Pattern  │    │   AST Parser    │    │ Deduplicator │ │
│  │    Matcher      │    │                 │    │              │ │
│  │                 │    │ • Parse AST     │    │ • Remove     │ │
│  │ • Pattern DB    │    │ • Walk Nodes    │    │   Duplicates │ │
│  │ • String Match  │    │ • Detect Calls  │    │ • Merge      │ │
│  └─────────────────┘    └─────────────────┘    │   Severity   │ │
│                                                     └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Pattern Database                             │
│                   (SQLite - patterns.db)                        │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                patterns Table                                │ │
│  │  ┌─────────┬─────────────┬─────────────┬─────────────────┐ │ │
│  │  │   id    │  pattern    │    tag      │    severity     │ │ │
│  │  ├─────────┼─────────────┼─────────────┼─────────────────┤ │ │
│  │  │   1     │ \beval\(    │ insecure-eval│      9.0        │ │ │
│  │  │   2     │ os\.system\(│ cmd-injection│      9.5        │ │ │
│  │  │   3     │ input\(    │ taint-source │      6.0        │ │ │
│  │  │   4     │ SELECT.*FROM│ sql-injection│      8.0        │ │ │
│  │  └─────────┴─────────────┴─────────────┴─────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### Frontend Layer (React + Vite)
```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend                                 │
│                     (src/App.jsx)                               │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │   UI Components │    │  State Manager  │    │ API Client   │ │
│  │                 │    │                 │    │              │ │
│  │ • Text Area     │    │ • useState()    │    │ • fetch()    │ │
│  │ • Button        │    │ • code state    │    │ • POST /analyze│ │
│  │ • Results Display│   │ • results state │    │ • Error handling│ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Backend Layer (FastAPI)
```
┌─────────────────────────────────────────────────────────────────┐
│                         Backend                                 │
│                     (main.py)                                   │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │   API Routes    │    │   Middleware    │    │ Validation   │ │
│  │                 │    │                 │    │              │ │
│  │ • POST /analyze │    │ • CORS          │    │ • Size limit  │ │
│  │ • GET /health   │    │ • Error Handler │    │ • Type check  │ │
│  │ • Pydantic      │    │ • Logging       │    │ • Exception  │ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Analysis Engine
```
┌─────────────────────────────────────────────────────────────────┐
│                    Analysis Engine                               │
│                   (analysis.py)                                  │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                analyze_python()                              │ │
│  ├─────────────────────────────────────────────────────────────┤ │
│  │  1. Load patterns from DB                                   │ │
│  │  2. Regex Pattern Matching                                   │ │
│  │  3. AST Parsing & Analysis                                  │ │
│  │  4. Result Deduplication                                    │ │
│  │  5. Return formatted results                                │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │  Regex Engine   │    │   AST Engine    │                    │
│  │                 │    │                 │                    │
│  │ • re.search()   │    │ • ast.parse()   │                    │
│  │ • IGNORECASE    │    │ • ast.walk()    │                    │
│  │ • DOTALL        │    │ • Node inspection│                   │
│  └─────────────────┘    └─────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
1. User Input
   └── Python code pasted in textarea

2. Frontend Processing
   └── POST request to /analyze endpoint
       └── JSON payload: {"code": "python code here"}

3. Backend Validation
   ├── Check code size (≤100KB)
   └── Validate request format

4. Analysis Pipeline
   ├── Load vulnerability patterns from SQLite DB
   ├── Regex pattern matching
   │   ├── eval/exec detection
   │   ├── os.system/subprocess detection
   │   ├── input function detection
   │   └── SQL-like query detection
   ├── AST-based analysis
   │   ├── Parse Python AST
   │   ├── Walk AST nodes
   │   ├── Detect function calls (eval, exec)
   │   └── Detect attribute access (os.system, subprocess.*)
   └── Deduplicate and merge results

5. Response Generation
   ├── Format results with severity scores
   ├── Include source (regex/ast)
   └── Return JSON response

6. Frontend Display
   └── Render results in formatted JSON
```

## Vulnerability Detection Patterns

### Regex Patterns (Database)
```
┌─────────────────────────────────────────────────────────────────┐
│                    Pattern Categories                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │
│  │  Insecure Eval  │ │ Command Injection│ │  Taint Sources  │   │
│  │                 │ │                 │ │                 │   │
│  │ • \beval\(      │ │ • os\.system\(  │ │ • input\(       │   │
│  │ • \bexec\(      │ │ • subprocess\.   │ │ • raw_input\(   │   │
│  │ • Severity: 9.0 │ │ • Severity: 9.5 │ │ • sys\.argv     │   │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘   │
│                                                                 │
│  ┌─────────────────┐                                           │
│  │ SQL Injection   │                                           │
│  │                 │                                           │
│  │ • SELECT.*FROM  │                                           │
│  │ • Severity: 8.0│                                           │
│  └─────────────────┘                                           │
└─────────────────────────────────────────────────────────────────┘
```

### AST Detection Rules
```
┌─────────────────────────────────────────────────────────────────┐
│                    AST Node Analysis                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                Node Detection Rules                         │ │
│  ├─────────────────────────────────────────────────────────────┤ │
│  │  Call Node Detection:                                      │ │
│  │  ├── isinstance(node, ast.Call)                            │ │
│  │  ├── isinstance(node.func, ast.Name)                       │ │
│  │  └── node.func.id in ("eval", "exec")                      │ │
│  │                                                             │ │
│  │  Attribute Node Detection:                                 │ │
│  │  ├── isinstance(node, ast.Attribute)                        │ │
│  │  ├── isinstance(node.value, ast.Name)                      │ │
│  │  ├── node.value.id == 'subprocess'                         │ │
│  │  └── (node.value.id == 'os' and node.attr == 'system')     │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                    Technology Stack                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │
│  │   Frontend      │ │    Backend      │ │   Database      │   │
│  │                 │ │                 │ │                 │   │
│  │ • React 18.2.0  │ │ • FastAPI       │ │ • SQLite        │   │
│  │ • Vite 5.0.0    │ │ • Python 3.x    │ │ • patterns.db   │   │
│  │ • JavaScript    │ │ • Uvicorn       │ │                 │   │
│  │ • JSX           │ │ • Pydantic      │ │                 │   │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘   │
│                                                                 │
│  ┌─────────────────┐ ┌─────────────────┐                       │
│  │   Analysis      │ │   Development    │                       │
│  │                 │ │                 │                       │
│  │ • Python AST    │ │ • CORS          │                       │
│  │ • Regex Engine  │ │ • REST API      │                       │
│  │ • Logging       │ │ • JSON          │                       │
│  └─────────────────┘ └─────────────────┘                       │
└─────────────────────────────────────────────────────────────────┘
```

## Security Considerations

```
┌─────────────────────────────────────────────────────────────────┐
│                    Security Features                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │
│  │ Input Validation│ │ Error Handling  │ │  CORS Policy    │   │
│  │                 │ │                 │ │                 │   │
│  │ • Size limit    │ │ • Try-catch     │ │ • Development   │   │
│  │ • Type checking │ │ • HTTPExceptions│ │ • Wildcard (*)  │   │
│  │ • Format check  │ │ • Logging       │ │ • Configurable  │   │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘   │
│                                                                 │
│  ┌─────────────────┐                                           │
│  │ Database Safety │                                           │
│  │                 │                                           │
│  │ • Parameterized │                                           │
│  │ • SQLite local  │                                           │
│  │ • File permissions│                                         │
│  └─────────────────┘                                           │
└─────────────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Deployment Model                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │   Development   │    │   Production    │                    │
│  │                 │    │                 │                    │
│  │ • Backend:      │    │ • Backend:      │                    │
│  │   uvicorn --reload│   │   uvicorn --host│                    │
│  │ • Frontend:     │    │ • Frontend:     │                    │
│  │   npm run dev   │    │   npm run build │                    │
│  │ • Port 8000/5173│   │ • Reverse proxy │                    │
│  └─────────────────┘    └─────────────────┘                    │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                Environment Variables                         │ │
│  │  • VITE_API_URL (frontend)                                  │ │
│  │  • CORS_ORIGINS (backend)                                   │ │
│  │  • LOG_LEVEL (backend)                                      │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

This architecture diagram shows the complete flow of the CodeVulnHunter system, from user input through vulnerability analysis to result display, with all components and their interactions clearly defined.
