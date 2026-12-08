# Лабораторна робота 3: Continuous Integration на прикладі GitHub Actions

**Виконав:** Кузьменко Георгій, група ІСТ-23-1

На основі репозиторію [dandrushko/python-lab](https://github.com/dandrushko/python-lab) для власного Python-проєкту налаштовано CI. Після кожного `git push` у гілку `main` GitHub Actions запускає тести, збирає Docker-образ і завантажує його на Docker Hub.

## Проєкт

REST API каталогу товарів на Flask (з лабораторної з мережного програмування):

| Ендпоінт | Методи | Опис |
|---|---|---|
| `/` | GET | статус сервісу, без авторизації |
| `/items` | GET, POST, PUT, DELETE | усі товари каталогу |
| `/items/<id>` | GET, PUT, DELETE | конкретний товар |

- **Авторизація:** HTTP Basic, користувачі зберігаються в SQLite (`admin` / `admin123`, `student` / `qwerty`).
- **Каталог:** зберігається в SQLite.
- **Обмін даними:** JSON.

## Структура репозиторію

```
devops-ci-lab/
├── .github/workflows/sample-ci.yml   # сценарій GitHub Actions
├── app.py                            # застосунок
├── test_app.py                       # тести pytest
├── requirements.txt                  # Python-залежності
├── Dockerfile
├── .dockerignore
└── screenshots/
```

## Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app/

RUN python -m pip install --upgrade pip

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000
CMD ["python", "app.py"]
```

Застосунок слухає `0.0.0.0:5000`, тому доступний ззовні контейнера через `-p 5000:5000`. Файл `.dockerignore` не дає потрапити в образ тестам, скриншотам і службовим файлам.

## requirements.txt

```
Flask==3.1.3
```

## Сценарій GitHub Actions

`.github/workflows/sample-ci.yml` запускається на push у `main` і складається з двох послідовних job:

1. **test**: встановлює Python 3.12 і залежності, запускає `pytest` (17 тестів).
2. **build-and-push** (`needs: test`): виконується лише після успішних тестів. Логіниться в Docker Hub через секрети, збирає образ і публікує його з двома тегами:
   - `georgearox/shop-api:latest`;
   - `georgearox/shop-api:<sha коміту>`, щоб можна було повернутися до будь-якої збірки.

Порівняно з прикладом додано етап тестування перед збіркою: образ із помилками не потрапить на Docker Hub.

## Секрети

- **Docker Hub:** Account settings → Personal access tokens → створено токен з правами Read & Write.
- **GitHub:** Settings → Secrets and variables → Actions → додано секрети:
  - `DOCKERHUB_USERNAME`: логін на Docker Hub;
  - `DOCKERHUB_TOKEN`: згенерований токен.

## Результат CI

Після `git push` workflow завершився успішно, обидва етапи зелені:

![Список запусків](screenshots/01_actions_list.jpg)

![Запуск workflow](screenshots/02_run_success.jpg)

Образ опубліковано на Docker Hub: [georgearox/shop-api](https://hub.docker.com/r/georgearox/shop-api)

![Docker Hub](screenshots/03_dockerhub_tags.jpg)

## Запуск контейнера локально

```bash
docker pull georgearox/shop-api:latest
docker run -d --name shop-api -p 5000:5000 georgearox/shop-api:latest
curl http://127.0.0.1:5000/
curl -u admin:admin123 http://127.0.0.1:5000/items/1
```

Контейнер запущено у віртуальній машині Kali Linux:

![docker run](screenshots/04_docker_run.jpg)

Сторінка `/` у браузері:

![Браузер](screenshots/05_browser_root.jpg)

Для `/items` браузер запитує логін і пароль (HTTP Basic):

![Basic Auth](screenshots/06_browser_basic_auth.jpg)

## Висновок

Налаштовано CI-процес на GitHub Actions: кожен push у `main` автоматично запускає тести, а після їх успішного проходження збирає Docker-образ і публікує його на Docker Hub. Дані для входу в Docker Hub зберігаються в секретах GitHub і не потрапляють у код. Опублікований образ завантажено й запущено командою `docker run -p 5000:5000`, API працює в контейнері.
