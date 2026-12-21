# MandiMitra

MandiMitra helps farmers explore daily wholesale crop prices across Indian agricultural markets.

## Stack
- React, Vite, React Router, Axios, CSS Modules, Recharts, Lucide
- Django and Django REST Framework
- PostgreSQL-ready backend
- Government of India OGD / AGMARKNET mandi price dataset

## Live data setup
Create an API key at https://data.gov.in/ and set DATA_GOV_API_KEY in backend/.env. The app uses resource 9ef84268-d588-465a-a308-a864a43d0070 (Current Daily Price of Various Commodities from Various Markets).

No sample or fabricated prices are shown. If the government API is unavailable or credentials are missing, the app displays an error state.

## Local development
Backend: cd backend, create a virtual environment, pip install -r requirements.txt, python manage.py migrate, python manage.py runserver.
Frontend: cd frontend, npm install, npm run dev.

The frontend defaults to http://127.0.0.1:8000/api. Set VITE_API_BASE_URL to override it. Deployment is intentionally deferred until implementation and tests are complete.
