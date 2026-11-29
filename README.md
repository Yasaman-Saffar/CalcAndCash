# CalcAndCash standalone demo

CalcAndCash is a team competition about mathematics, strategy, and managing
virtual assets. The demo includes question solving and trading, a marketplace,
scheduled contest events, and live rankings and notifications.

## Set up a fresh demo

Use Docker with the Docker Compose plugin. The environment setup command also
uses OpenSSL. Open the extracted demo source directory or a checkout of
`demo/no-otp` and run the commands from its root. The demo starts from an empty
database and comes with its own Compose project, PostgreSQL volume, and Redis
service.

### 1. Create the local environment

If `.env.demo` already exists, keep it. For a new installation:

```sh
(
  set -eC
  umask 077
  demo_key=$(openssl rand -hex 32)
  demo_db_password=$(openssl rand -hex 32)
  sed \
    -e "s/replace-with-a-new-random-demo-secret-key/$demo_key/" \
    -e "s/replace-with-a-new-demo-database-password/$demo_db_password/" \
    .env.demo.example > .env.demo
)
```

`.env.demo.example` contains every required setting. Git and the Docker build
context exclude `.env.demo`. Keep the generated file with the installation and
share the example with recipients. A source-only distribution should exclude
Git metadata, local environment files, uploaded media, and database exports.
Each recipient generates their own credentials and starts with a fresh volume.

| Variables | Purpose |
|---|---|
| `DEMO_SECRET_KEY`, `DEMO_DB_PASSWORD` | Separate random Django signing key and PostgreSQL password. Keep the same values when restarting the existing installation. |
| `DEBUG`, `ALLOWED_HOSTS` | Local development mode and permitted HTTP hosts. The defaults cover localhost. |
| `DB_NAME`, `DB_USER`, `DB_HOST`, `DB_PORT` | The demo database, role, and internal PostgreSQL address. Keep the example values for Compose. |
| `REDIS_HOST`, `REDIS_OTP_URL`, `CHANNEL_REDIS_URL`, `CACHE_REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` | Internal Redis addresses for rankings, trade codes, WebSockets, cache, and Celery. Keep the example values for Compose. |
| `STATIC_PROXY_HOST`, `STATIC_PROXY_PORT` | Optional Nginx overlay bind address and port. |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Optional demo Gmail SMTP settings for email verification and password reset links. Signup and login work with these unset. |

### 2. Build and start

```sh
docker compose --env-file .env.demo up -d --build
docker compose --env-file .env.demo ps -a
```

Once PostgreSQL is healthy, the one-shot `migrate` service applies the schema.
Celery Beat starts after that job exits with code 0. Open
`http://127.0.0.1:8001` once the web service is running.

### 3. Register and sign in

- Player signup is at `/accounts/signup/`. Staff signup is at
  `/accounts/staff-signup/` and grants demo staff access.
- Choose a synthetic phone-formatted identifier such as `00000000001` and a
  unique demo password. Use separate identifiers for player and staff accounts.
  Complete the profile with synthetic information.
- Use that identifier and password at `/accounts/login/` and the dashboard's
  **Logout** action to sign out. The identifier stays fixed in the demo.
- Account signup and login need no phone verification or SMS provider. The
  question trade OTP still arrives in the buyer's in-app notifications.

### 4. Create a superuser and set up a contest

```sh
docker compose --env-file .env.demo exec web python manage.py createsuperuser
```

Enter a separate synthetic phone-formatted identifier and a password when
prompted, then sign in at `/admin/`. For a playable contest in a new database,
create a bank account with **Is bank** selected and no group, a difficulty level,
at least one question, and a time control with a contest duration. Add items and
scheduled economic events as needed. Start the contest from the superuser's staff
dashboard. Players can create groups and enter the marketplace when the contest
is running.

## Run on a private deployment

The default Compose setup uses Daphne's development server. The optional Nginx
overlay runs Daphne with `DEBUG=False`, collects static assets into a dedicated
volume, serves them through Nginx, and proxies HTTP and WebSockets.

```sh
docker compose --env-file .env.demo -f compose.yaml -f compose.static.yaml up -d --build
docker compose --env-file .env.demo -f compose.yaml -f compose.static.yaml ps -a
```

The overlay listens at `http://127.0.0.1:8081` by default. Use loopback or a
trusted private network. The staff signup page is reachable by anyone who can
reach the demo. For remote access, put the demo behind a private authenticated
gateway or VPN and configure TLS, Django proxy settings, and `ALLOWED_HOSTS` for
that deployment. Configure uploaded media separately if the deployment uses it.

Run the automated suite and check migrations from either configuration:

```sh
docker compose --env-file .env.demo exec -T web python manage.py test
docker compose --env-file .env.demo exec -T web python manage.py migrate --check
```

Include the same `-f` options when managing the overlay. To stop the services
while retaining the PostgreSQL volume:

```sh
docker compose --env-file .env.demo stop
```
