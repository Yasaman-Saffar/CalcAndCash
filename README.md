# CalcAndCash

**CalcAndCash** is a mathematics and economics competition platform designed to challenge users' analytical thinking, mathematical reasoning, and economic decision-making skills.

The project originated from an earlier mathematics competition platform and it provides a competitive environment where participants can join contests, manage virtual assets, interact with other users, and receive real-time updates throughout the competition.

# Features

- OTP authentication via SMS
- Real-time competition management
- Real-time notifications using WebSockets
- Live leaderboard updates
- Mathematical and economic challenges
- Virtual banking and asset management system
- User profiles and ranking system
- Group creation and management
- Scheduled contests and automated tasks
- OTP authentication
- Staff management panel
- Contest control dashboard
- Inflation announcements and event broadcasting
- Background task processing with Celery
- Redis-powered messaging and caching

# Screenshots

*Click on any screenshot to view it in full size.*

## Player Interface

### Team Dashboard

[![Team Dashboard](docs/screenshots/GroupDashboard.png)](docs/screenshots/GroupDashboard.png)

<table>
  <tr>
    <td align="center" width="50%">
      <b>Item Marketplace</b><br>
      <a href="docs/screenshots/BuyI2.png">
        <img src="docs/screenshots/BuyI2.png" width="100%">
      </a>
    </td>
    <td align="center" width="50%">
      <b>Question Store</b><br>
      <a href="docs/screenshots/BuyQ.png">
        <img src="docs/screenshots/BuyQ.png" width="100%">
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <b>Asset Collection</b><br>
      <a href="docs/screenshots/GroupI.png">
        <img src="docs/screenshots/GroupI.png" width="100%">
      </a>
    </td>
    <td align="center" width="50%">
      <b>Group Questions</b><br>
      <a href="docs/screenshots/GroupQ.png">
        <img src="docs/screenshots/GroupQ.png" width="100%">
      </a>
    </td>
  </tr>
</table>

## Staff Interface

### Contest Management Dashboard

[![Staff Dashboard](docs/screenshots/StaffDashboard.png)](docs/screenshots/StaffDashboard.png)

<table>
  <tr>
    <td align="center" width="50%">
      <b>Questions Management</b><br>
      <a href="docs/screenshots/QListStaff.png">
        <img src="docs/screenshots/QListStaff.png" width="100%">
      </a>
    </td>
    <td align="center" width="50%">
      <b>Create New Question</b><br>
      <a href="docs/screenshots/CreateQuestion.png">
        <img src="docs/screenshots/CreateQuestion.png" width="100%">
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <b>Groups Management</b><br>
      <a href="docs/screenshots/GroupListStaff.png">
        <img src="docs/screenshots/GroupListStaff.png" width="100%">
      </a>
    </td>
    <td align="center" width="50%">
      <b>Group Details</b><br>
      <a href="docs/screenshots/EachGroupStaff.png">
        <img src="docs/screenshots/EachGroupStaff.png" width="100%">
      </a>
    </td>
  </tr>
</table>

### Items Management

[![Items Management](docs/screenshots/ItemListStaff.png)](docs/screenshots/ItemListStaff.png)

# Technology Stack

**Backend**

- Python
- Django
- Django Channels
- Celery
- PostgreSQL
- Redis

**Frontend**

- HTML
- CSS
- JavaScript
- Bootstrap

**Infrastructure**

- Docker
- Docker Compose

**External Services**

- SMS Gateway for OTP verification

# Architecture

The project follows a real-time architecture built on Django Channels and Redis.

- Django handles HTTP requests and business logic.
- Channels provides WebSocket support.
- Redis acts as the channel layer and task broker.
- Celery and Celery Beat execute background and scheduled tasks.
- PostgreSQL stores application data.
  This architecture enables real-time updates for notifications, contests, and leaderboard changes without requiring page refreshes.

The application is containerized with Docker, while Docker Compose manages the application services and their dependencies.

# Running with Docker

## Prerequisites

Install:

- Docker
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Yasaman-Saffar/CalcAndCash.git
cd CalcAndCash
```

### 2. Configure environment variables

Create your local `.env` file from the provided example:

```bash
cp .env.example .env
```

Update the values in `.env` with your local credentials and configuration.

OTP authentication requires an SMS gateway/provider. Configure your own SMS service credentials in .env:

```bash
SMS_API_URL=your_sms_api_url
SMS_FROM_NUMBER=your_sms_sender_number
```

You must have an active SMS service account and use the API URL and sender number provided by your SMS provider.

### 3. Build and start the containers

```bash
docker compose up -d --build
```

Compose waits for PostgreSQL to accept TCP connections, then runs the one-shot
`migrate` service. Celery Beat starts after migrations succeed.

### 4. Open the application

The application is available at:

```text
http://localhost:8000
```

## Serving collected static files

The default development setup serves static files through Daphne's Django
runserver. To run with `DEBUG=False` and serve collected files through Nginx, use
the optional Compose overlay:

```bash
docker compose -f compose.yaml -f compose.static.yaml up -d --build
```

The `collectstatic` service writes to `/app/staticfiles`. Nginx reads that volume
at `/static/` and forwards application HTTP and WebSocket requests to Daphne.
The proxy listens at `127.0.0.1:8080` by default. Set `STATIC_PROXY_HOST` or
`STATIC_PROXY_PORT` to change the bind address or port, and include the public
hostname in `ALLOWED_HOSTS`. Configure TLS for public
deployments and serve user uploads separately according to your deployment.
