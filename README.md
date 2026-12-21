# MandiMitra

MandiMitra is a farmer-focused mandi price explorer for India. It reads reported daily wholesale crop prices from the Government of India's Open Government Data (OGD) platform / AGMARKNET dataset.

## Current features
- Search mandi prices by state, district, market, commodity, variety and grade.
- Show minimum, maximum and modal price per quintal with the reported arrival date.
- Paginate government records and show source provenance.
- Responsive editorial-style interface with a Telangana-first default filter.
- Explicit error states when the API key is missing or the upstream service is unavailable. No fabricated/demo prices.

## Stack
- Frontend: React, Vite, React Router, Axios, CSS Modules, Lucide React
- Backend: Django, Django REST Framework
- Database: SQLite for local development; PostgreSQL-ready through DATABASE_URL
- Source: data.gov.in resource `9ef84268-d588-465a-a308-a864a43d0070`

## Run locally

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create a free API key at [data.gov.in](https://data.gov.in/) and put it in `backend/.env`:
```env
DATA_GOV_API_KEY=your-real-key
DJANGO_DEBUG=True
```

Then run:
```bash
python manage.py check
python manage.py test
python manage.py runserver
```

API endpoints:
- `GET /api/health/`
- `GET /api/prices/?state=Telangana&commodity=Paddy&limit=30&offset=0`

### 2. Frontend
In another terminal:
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The default API base is `http://127.0.0.1:8000/api`. Set `VITE_API_BASE_URL` to override it.

## Data integrity
The source dataset reports mandi-level minimum, maximum and modal wholesale prices on a daily basis. Values are not guaranteed to be real-time quotes. Always check the arrival date and confirm the current rate with the market before selling. MandiMitra does not substitute sample data when the government API fails.

## Validation and deployment
GitHub Actions runs a frontend production build and backend checks/tests on pushes and pull requests. Deployment is intentionally deferred until the application is tested with a valid data.gov.in API key and the user approves deployment.
