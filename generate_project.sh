#!/bin/bash

# RAG-as-a-Service Complete Project Generator
# This script generates all remaining files for the project

set -e

PROJECT_ROOT="/home/claude/rag-saas-complete"
cd "$PROJECT_ROOT"

echo "Generating complete RAG-as-a-Service project..."

# Create remaining backend service files
cat > backend/app/services/document_parsers.py << 'PARSER_EOF'
import os
from pypdf import PdfReader
from docx import Document as DocxDocument

def parse_document(file_path: str, file_type: str) -> str:
    """Parse document and extract text"""
    if file_type == ".pdf":
        return parse_pdf(file_path)
    elif file_type == ".docx":
        return parse_docx(file_path)
    elif file_type in [".txt", ".md"]:
        return parse_text(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

def parse_pdf(file_path: str) -> str:
    """Extract text from PDF"""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def parse_docx(file_path: str) -> str:
    """Extract text from DOCX"""
    doc = DocxDocument(file_path)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def parse_text(file_path: str) -> str:
    """Read plain text file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()
PARSER_EOF

cat > backend/app/services/text_chunker.py << 'CHUNKER_EOF'
from typing import List
import tiktoken

def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Split text into chunks with overlap"""
    # Use tiktoken for token-aware chunking
    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)
    
    chunks = []
    start = 0
    
    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)
        start = end - chunk_overlap
    
    return chunks
CHUNKER_EOF

# Create __init__.py files
touch backend/app/__init__.py
touch backend/app/core/__init__.py
touch backend/app/models/__init__.py
touch backend/app/api/__init__.py
touch backend/app/api/v1/__init__.py
touch backend/app/services/__init__.py
touch backend/app/tasks/__init__.py

# Create frontend structure
mkdir -p frontend/{app,components,lib,hooks,styles}
mkdir -p frontend/app/{auth,dashboard}
mkdir -p frontend/app/auth/{login,register}
mkdir -p frontend/app/dashboard/{overview,documents,api-keys,billing,settings}
mkdir -p frontend/components/{landing,dashboard,ui}

# Create frontend package.json
cat > frontend/package.json << 'PKG_EOF'
{
  "name": "rag-saas-frontend",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "next": "14.1.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.312.0",
    "@tanstack/react-query": "^5.17.19",
    "axios": "^1.6.5",
    "recharts": "^2.10.3",
    "react-dropzone": "^14.2.3"
  },
  "devDependencies": {
    "@types/node": "^20",
    "@types/react": "^18",
    "typescript": "^5",
    "autoprefixer": "^10",
    "postcss": "^8",
    "tailwindcss": "^3.4.0"
  }
}
PKG_EOF

# Create frontend tsconfig.json
cat > frontend/tsconfig.json << 'TS_EOF'
{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": {
      "@/*": ["./*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
TS_EOF

# Create Tailwind config
cat > frontend/tailwind.config.ts << 'TW_EOF'
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#2563eb',
          dark: '#1e40af',
        },
        accent: '#fbbf24',
      },
    },
  },
  plugins: [],
}
export default config
TW_EOF

cat > frontend/postcss.config.js << 'POST_EOF'
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
POST_EOF

# Create frontend .env.example
cat > frontend/.env.example << 'FRONTEND_ENV_EOF'
NEXT_PUBLIC_API_URL=http://localhost:8000
FRONTEND_ENV_EOF

# Create Dockerfile for frontend
cat > frontend/Dockerfile << 'FRONTEND_DOCKER_EOF'
FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
FRONTEND_DOCKER_EOF

echo "✅ Project structure generated successfully!"
echo ""
echo "Next steps:"
echo "1. cd backend && cp .env.example .env"
echo "2. Update backend/.env with your API keys"
echo "3. cd ../frontend && cp .env.example .env.local"
echo "4. docker-compose up -d"
echo "5. Visit http://localhost:3000"
