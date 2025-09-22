alembic revision --autogenerate -m "Initial user"



alembic upgrade head

alembic revision --autogenerate -m "Initial"

alembic upgrade head
alembic revision --autogenerate -m "add session table"

alembic revision --autogenerate -m "add Menu unit"
alembic revision --autogenerate -m "add Menu Dropdown"
alembic revision --autogenerate -m "add Menu Navbar"

alembic revision --autogenerate -m "add Customer"
alembic revision --autogenerate -m "add cluster model"
alembic revision --autogenerate -m "add alert model"

alembic revision --autogenerate -m "Add timezone to cluster"

python -m app.scripts.seed_admin


cd frontend
  npm install
  npm run dev