
## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### Backend Setup
```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/athlete-ml-system.git
cd athlete-ml-system/backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Train model
python train_model.py

# Start server
uvicorn app.main:app --reload