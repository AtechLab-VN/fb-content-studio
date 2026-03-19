python create_backend.py
cd backend
source venv/Scripts/activate # git bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
http://127.0.0.1:8000/docs
pytest