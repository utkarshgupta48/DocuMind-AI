# DocuMind AI

DocuMind AI is a document assistant built with Streamlit, FastAPI, Groq, and AWS. It supports AI chat, image analysis, PDF upload, and document-grounded Q&A with citations.

## Features

- Chat with an AI assistant
- Image/vision analysis
- Upload PDFs and ask document-specific questions
- Retrieval-Augmented Generation (RAG) with BM25 retrieval and page citations
- Persistent chat and document metadata using SQLite

## AWS Deployment

DocuMind AI is deployed on AWS. The architecture uses the following services:

| AWS Service | Role |
|---|---|
| **Amazon EC2** | Runs the Streamlit frontend and FastAPI backend |
| **Amazon S3** | Private storage for uploaded PDF documents |
| **AWS IAM** | EC2 instance role with scoped S3 permissions; avoids hard-coded AWS credentials |
| **Amazon VPC** | Network isolation, routing, and security group controls |
| **Amazon EBS** | Persistent block storage for the SQLite database and application data |
| **Application Load Balancer (ALB)** | Routes incoming application traffic to registered targets |
| **Auto Scaling** | Adjusts EC2 capacity according to the configured scaling policies |

### Application flow

1. Users connect to the deployed application.
2. Streamlit sends requests to the FastAPI backend.
3. The backend handles chat, image analysis, and PDF processing.
4. PDF files are stored in the private S3 bucket using the EC2 IAM role.
5. Extracted text is chunked and searched with BM25 retrieval; the Groq model generates answers grounded in retrieved excerpts and citations.
6. SQLite data is stored on the attached EBS volume.
7. The VPC and security groups control network access; ALB and Auto Scaling provide traffic routing and capacity management.

> **Scaling note:** The current application stores SQLite data on EBS and is designed for a single application node. Auto Scaling infrastructure may be configured, but running multiple active instances requires moving shared database/state to a shared or managed database and reviewing session/state handling first.

### Screenshots

Add your own screenshots to a `screenshots/` folder in the repository and update the filenames below if needed.

**Live application**
![DocuMind AI application](screenshots/live-app.png)

**Document Q&A**
![DocuMind AI document Q&A](screenshots/document-chat.png)

**AWS deployment**
![DocuMind AI AWS deployment](screenshots/aws-setup.png)

## Tech Stack

- **Frontend:** Streamlit
- **Backend/API:** FastAPI, Uvicorn, Pydantic
- **LLM:** Groq API
- **Document processing:** PyMuPDF, custom BM25 retrieval
- **Database:** SQLite
- **Cloud:** EC2, S3, IAM, VPC, EBS, ALB, Auto Scaling

## Environment Configuration

Copy `.env.example` to `.env` and fill in your own API key and deployment settings. Never commit your real `.env` file or secrets.

## Local Setup

```bash
git clone https://github.com/utkarshgupta48/DocuMind-AI.git
cd DocuMind-AI

python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

Configure your local `.env`, then run the backend and frontend in separate terminals:

```bash
uvicorn backend:app --reload
```

```bash
streamlit run app.py
```

Open the Streamlit URL shown in the terminal (usually http://localhost:8501).

## API

FastAPI health endpoint: `/health`  
Interactive API documentation: `/docs` (on the backend host/port)

## Repository

https://github.com/utkarshgupta48/DocuMind-AI
