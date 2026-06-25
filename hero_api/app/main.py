from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager

from .db import create_db_and_tables
from .routers import auth, heroes, missions


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="Secure Hero Missions API",
    description="REST API για διαχείριση υπερηρώων και αποστολών",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(heroes.router)
app.include_router(missions.router)


@app.get("/", response_class=HTMLResponse)
def ui():
    return """
<!DOCTYPE html>
<html lang="el">
<head>
    <meta charset="UTF-8">
    <title>Hero Missions API</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; background: #f5f5f5; }
        h1 { color: #8b0000; }
        h2 { color: #333; border-bottom: 2px solid #8b0000; padding-bottom: 5px; }
        .card { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        input { width: 100%; padding: 8px; margin: 5px 0 10px 0; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
        button { background: #8b0000; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #600000; }
        .response { background: #1e1e1e; color: #00ff00; padding: 15px; border-radius: 4px; margin-top: 10px; font-family: monospace; white-space: pre-wrap; display: none; }
        .token-display { background: #e8f5e9; padding: 10px; border-radius: 4px; margin: 10px 0; word-break: break-all; display: none; }
    </style>
</head>
<body>
    <h1>Secure Hero Missions API</h1>

    <div class="card">
        <h2>Register</h2>
        <input id="reg-username" placeholder="Username" />
        <input id="reg-password" placeholder="Password" type="password" />
        <button onclick="register()">Register</button>
        <div class="response" id="reg-response"></div>
    </div>

    <div class="card">
        <h2>Login</h2>
        <input id="login-username" placeholder="Username" />
        <input id="login-password" placeholder="Password" type="password" />
        <button onclick="login()">Login</button>
        <div class="token-display" id="token-display"></div>
        <div class="response" id="login-response"></div>
    </div>

    <div class="card">
        <h2>Create Hero</h2>
        <input id="hero-name" placeholder="Name (min 3 chars)" />
        <input id="hero-power" placeholder="Power (min 3 chars)" />
        <input id="hero-level" placeholder="Level (1-100)" type="number" />
        <button onclick="createHero()">Create Hero</button>
        <div class="response" id="hero-response"></div>
    </div>

    <div class="card">
        <h2>List Heroes</h2>
        <button onclick="getHeroes()">Get Heroes</button>
        <div class="response" id="heroes-response"></div>
    </div>

    <div class="card">
        <h2>Create Mission</h2>
        <input id="mission-title" placeholder="Title (min 5 chars)" />
        <input id="mission-difficulty" placeholder="Difficulty (1-10)" type="number" />
        <input id="mission-hero-id" placeholder="Hero ID" type="number" />
        <button onclick="createMission()">Create Mission</button>
        <div class="response" id="mission-response"></div>
    </div>

    <div class="card">
        <h2>List Missions</h2>
        <button onclick="getMissions()">Get Missions</button>
        <div class="response" id="missions-response"></div>
    </div>

    <script>
        const API = 'http://127.0.0.1:8000';
        let token = '';

        function show(id, data) {
            const el = document.getElementById(id);
            el.style.display = 'block';
            el.textContent = JSON.stringify(data, null, 2);
        }

        async function register() {
            const form = new FormData();
            form.append('username', document.getElementById('reg-username').value);
            form.append('password', document.getElementById('reg-password').value);
            const res = await fetch(`${API}/auth/register`, { method: 'POST', body: form });
            show('reg-response', await res.json());
        }

        async function login() {
            const form = new FormData();
            form.append('username', document.getElementById('login-username').value);
            form.append('password', document.getElementById('login-password').value);
            const res = await fetch(`${API}/auth/login`, { method: 'POST', body: form });
            const data = await res.json();
            if (data.access_token) {
                token = data.access_token;
                const td = document.getElementById('token-display');
                td.style.display = 'block';
                td.textContent = 'Token saved successfully!';
            }
            show('login-response', data);
        }

        async function createHero() {
            const res = await fetch(`${API}/heroes`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: document.getElementById('hero-name').value,
                    power: document.getElementById('hero-power').value,
                    level: parseInt(document.getElementById('hero-level').value)
                })
            });
            show('hero-response', await res.json());
        }

        async function getHeroes() {
            const res = await fetch(`${API}/heroes`);
            show('heroes-response', await res.json());
        }

        async function createMission() {
            const res = await fetch(`${API}/missions`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: document.getElementById('mission-title').value,
                    difficulty: parseInt(document.getElementById('mission-difficulty').value),
                    hero_id: parseInt(document.getElementById('mission-hero-id').value)
                })
            });
            show('mission-response', await res.json());
        }

        async function getMissions() {
            const res = await fetch(`${API}/missions`);
            show('missions-response', await res.json());
        }
    </script>
</body>
</html>
"""
