# Medical AI Chatbot

# How to run?
### STEPS:

Clone the repository

```bash
git clone https://github.com/Shubhamm5515/Medical-AI-Chatbot-.git
```

### STEP 01- Install uv (if not already installed)

**Windows:**
```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### STEP 02- Create a virtual environment with uv

```bash
uv venv --python 3.10
```

### STEP 03- Activate the virtual environment

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### STEP 04- Install the requirements
```bash
uv pip install -r requirements.txt
```


### STEP 05- Create a `.env` file in the root directory and add your Pinecone & OpenRouter credentials as follows:

```ini
PINECONE_API_KEY="xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
OPENROUTER_API_KEY="sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**Note:** This project uses OpenRouter API which provides access to multiple LLM providers including OpenAI, Anthropic, and more. Get your API key from [https://openrouter.ai/](https://openrouter.ai/)


### STEP 06- Store embeddings to Pinecone
```bash
python store_index.py
```

### STEP 07- Run the application

**Option 1: Using Startup Script (Recommended)**
```bash
# Activate virtual environment
.venv\Scripts\activate

# Run startup script (shows clear instructions)
python start.py
```

**Option 2: Direct Run**
```bash
# Activate virtual environment
.venv\Scripts\activate

# Run application
python app.py
```

**Option 3: Production Mode**
```bash
uvicorn app:app --host 0.0.0.0 --port 8080 --workers 4
```

### **Access the Application**

Once started, open your browser and navigate to:

| Service | URL |
|---------|-----|
| **Chat UI** | http://localhost:8080 |
| **API Documentation** | http://localhost:8080/docs |
| **ReDoc** | http://localhost:8080/redoc |
| **Health Check** | http://localhost:8080/api/v1/health |
| **Test Endpoint** | http://localhost:8080/test |

**⚠️ CRITICAL:** 
- ✅ Use `localhost` or `127.0.0.1` in your browser
- ❌ DO NOT use `0.0.0.0` (that's the server binding address, not browsing address)


### Techstack Used:

- **Python 3.10** - Programming Language
- **FastAPI** - Modern async web framework (migrated from Flask)
- **LangChain** - RAG Framework
- **OpenRouter API** - LLM Gateway (GPT-4o)
- **Pinecone** - Vector Database
- **HuggingFace Sentence Transformers** - Embeddings (all-MiniLM-L6-v2)
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **UV** - Fast Python Package Manager

### Key Features:

✨ **Async/Await Support** - 3x faster performance
✨ **Auto-Generated API Docs** - Swagger UI & ReDoc
✨ **Streaming Responses** - Real-time token streaming
✨ **Type Safety** - Pydantic validation
✨ **Structured Logging** - JSON formatted logs
✨ **Health Checks** - Kubernetes-ready monitoring
✨ **Production-Grade Error Handling** - Comprehensive exception handling



# AWS-CICD-Deployment-with-Github-Actions

## 1. Login to AWS console.

## 2. Create IAM user for deployment

	#with specific access

	1. EC2 access : It is virtual machine

	2. ECR: Elastic Container registry to save your docker image in aws


	#Description: About the deployment

	1. Build docker image of the source code

	2. Push your docker image to ECR

	3. Launch Your EC2 

	4. Pull Your image from ECR in EC2

	5. Lauch your docker image in EC2

	#Policy:

	1. AmazonEC2ContainerRegistryFullAccess

	2. AmazonEC2FullAccess

	
## 3. Create ECR repo to store/save docker image
    - Save the URI: <your-aws-account-id>.dkr.ecr.<region>.amazonaws.com/medicalbot

	
## 4. Create EC2 machine (Ubuntu) 

## 5. Open EC2 and Install docker in EC2 Machine:
	
	
	#optinal

	sudo apt-get update -y

	sudo apt-get upgrade
	
	#required

	curl -fsSL https://get.docker.com -o get-docker.sh

	sudo sh get-docker.sh

	sudo usermod -aG docker ubuntu

	newgrp docker
	
# 6. Configure EC2 as self-hosted runner:
    setting>actions>runner>new self hosted runner> choose os> then run command one by one


# 7. Setup github secrets:

   - AWS_ACCESS_KEY_ID
   - AWS_SECRET_ACCESS_KEY
   - AWS_DEFAULT_REGION
   - ECR_REPO
   - PINECONE_API_KEY
   - OPENROUTER_API_KEY
