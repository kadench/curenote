Great—here’s a beginner-friendly, click-by-click plan with direct download links and plain-English explanations. The goal is a desktop notes app in 13 days using:

* **Tauri + React + Mantine (frontend/UI)**
* **Python + FastAPI (helper “sidecar” for encryption/exports)**
* **Supabase (login + online database + optional storage)**

I’ll break it into:

1. Setup (one-time downloads)
2. Day 1 (you get a window + Python helper talking to it)
3. Days 2–5 (core features)
4. Days 6–9 (PGP, export/import, storage)
5. Days 10–13 (polish, package, test)

---

# 1) One-time setup (install these)

## Essential tools

* **Node.js (LTS)** – runs the frontend tools
  Download: [https://nodejs.org/en/download](https://nodejs.org/en/download)
* **Rust (rustup)** – Tauri uses this under the hood
  Download: [https://rustup.rs/](https://rustup.rs/)
* **Python 3.11+** – for your backend helper
  Download: [https://www.python.org/downloads/](https://www.python.org/downloads/)
* **Git** – version control
  Download: [https://git-scm.com/downloads](https://git-scm.com/downloads)
* **Visual Studio Code (VS Code)** – editor
  Download: [https://code.visualstudio.com/](https://code.visualstudio.com/)

## Tauri prerequisites (drivers/build tools)

* Official checklist: [https://tauri.app/start/prerequisites/](https://tauri.app/start/prerequisites/)

(Windows needs the “Desktop development with C++” workload; macOS needs Xcode command-line tools; Linux needs a few libs—the Tauri page tells you exactly which and how to install.)

## Accounts you’ll need

* **Supabase account** (free tier): [https://supabase.com/](https://supabase.com/)
  You’ll create a project; keep the **Project URL** and **Anon key** handy.

Reference docs (skim later if you want deeper info):

* Tauri: [https://tauri.app/](https://tauri.app/)
* React: [https://react.dev/](https://react.dev/)
* Mantine (UI components): [https://mantine.dev/](https://mantine.dev/)
* FastAPI (Python web framework): [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)
* Uvicorn (runs FastAPI): [https://www.uvicorn.org/](https://www.uvicorn.org/)
* PGPy (Python PGP lib): [https://pgpy.readthedocs.io/](https://pgpy.readthedocs.io/)

---

# 2) Day 1 — from zero to “talking parts”

## A. Make a project folder

Open a terminal:

```bash
mkdir notes-desktop
cd notes-desktop
git init
```

## B. Create the desktop app “shell” (Tauri + React + TypeScript)

This scaffolds a desktop window that loads a React app inside it.

```bash
npm create tauri-app@latest app -- --template react-ts
cd app
npm install
npm run tauri dev
```

A window should open. If it does, you’ve got your desktop shell.

### Add Mantine UI (nice prebuilt widgets)

```bash
npm i @mantine/core @mantine/hooks @mantine/notifications @emotion/react @emotion/styled
```

Edit `src/main.tsx` to wrap the app with Mantine’s provider:

```tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { MantineProvider } from "@mantine/core";
import App from "./App.tsx";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <MantineProvider withGlobalStyles withNormalizeCSS>
      <App />
    </MantineProvider>
  </React.StrictMode>
);
```

Replace `App.tsx` contents temporarily:

```tsx
export default function App() {
  return <h1 style={{ padding: 16 }}>Hello Notes App</h1>;
}
```

Run again:

```bash
npm run tauri dev
```

You should see “Hello Notes App”.

## C. Create the Python helper (your “sidecar”)

Open a new terminal (keep the frontend running in the other one):

```bash
cd ../
mkdir backend
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install fastapi uvicorn pgpy
```

Create `main.py`:

```python
from fastapi import FastAPI
from pgpy import PGPKey, PGPMessage

app = FastAPI()

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/pgp/encrypt")
def encrypt(content: str, public_key_ascii: str):
    key, _ = PGPKey.from_blob(public_key_ascii)
    msg = PGPMessage.new(content)
    enc = key.encrypt(msg)
    return {"armored": str(enc)}
```

Run it:

```bash
uvicorn main:app --reload --port 5555
```

Visit [http://127.0.0.1:5555/health](http://127.0.0.1:5555/health) — you should see `{"ok": true}`.

## D. Connect the app to Python (simple test)

Back to the `app` folder:

```bash
cd ../app
```

Create `src/backend.ts`:

```ts
export async function encryptPGP(content: string, publicKey: string) {
  const r = await fetch("http://127.0.0.1:5555/pgp/encrypt", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ content, public_key_ascii: publicKey }),
  });
  if (!r.ok) throw new Error("Encrypt failed");
  return r.json() as Promise<{ armored: string }>;
}
```

Update `App.tsx` to test the call:

```tsx
import { Button, Textarea } from "@mantine/core";
import { useState } from "react";
import { encryptPGP } from "./backend";

export default function App() {
  const [text, setText] = useState("hello world");
  const [pubKey, setPubKey] = useState("PASTE_A_TEST_PUBLIC_KEY_HERE");
  const [out, setOut] = useState("");

  async function run() {
    try {
      const { armored } = await encryptPGP(text, pubKey);
      setOut(armored);
    } catch (e: any) {
      setOut("Error: " + e.message);
    }
  }

  return (
    <div style={{ padding: 16, display: "grid", gap: 12 }}>
      <Textarea label="Note text" value={text} onChange={e => setText(e.currentTarget.value)} />
      <Textarea label="PGP public key" value={pubKey} onChange={e => setPubKey(e.currentTarget.value)} minRows={6} />
      <Button onClick={run}>Encrypt (test)</Button>
      <Textarea label="Output" value={out} minRows={6} readOnly />
    </div>
  );
}
```

Run:

```bash
npm run tauri dev
```

If clicking the button fills the Output box (garbled armored text), the frontend ↔ Python pipeline works.

## E. Prepare Supabase for later

* Sign in and **create a project**: [https://supabase.com/](https://supabase.com/)
* In the project settings, copy:

  * **Project URL**
  * **Anon key**
* In `app/.env`, put:

```
VITE_SUPABASE_URL=YOUR_URL_HERE
VITE_SUPABASE_ANON_KEY=YOUR_ANON_KEY_HERE
```

Install the client:

```bash
npm i @supabase/supabase-js
```

Make `src/supabase.ts`:

```ts
import { createClient } from "@supabase/supabase-js";
export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL!,
  import.meta.env.VITE_SUPABASE_ANON_KEY!
);
```

**End of Day 1 success criteria:**

* Desktop window appears.
* Python `/health` works.
* “Encrypt (test)” returns armored text.
* Supabase keys are saved in `.env` (we’ll use them Day 2).

---

# 3) Days 2–5 — login, notes CRUD, tags, search

## Day 2 — Auth screen + DB tables

1. In Supabase SQL editor, run:

```sql
create extension if not exists pgcrypto;

create table if not exists notes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null default '',
  body_md text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

create table if not exists note_tags (
  note_id uuid not null references notes(id) on delete cascade,
  tag text not null,
  primary key (note_id, tag)
);

alter table notes enable row level security;
alter table note_tags enable row level security;

create policy "notes owned by user" on notes
for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy "tags follow note ownership" on note_tags
for all using (exists (select 1 from notes n where n.id = note_tags.note_id and n.user_id = auth.uid()))
with check (exists (select 1 from notes n where n.id = note_tags.note_id and n.user_id = auth.uid()));
```

2. In the app, add a basic **Sign In / Sign Up** page:

   * Use Mantine `TextInput`, `PasswordInput`, `Button`.
   * Call `supabase.auth.signInWithPassword({ email, password })` or `signUp`.

3. After login, route to the Notes screen.

**Goal:** You can create an account and land on an empty Notes screen.

## Day 3 — List notes + create/edit

* Notes screen layout (Mantine):

  * Left: list of notes (titles, updated time)
  * Right: editor (Title input, Textarea for body)
  * Topbar: Search box, New Note button, Export menu
* Implement:

  * **List:** `from('notes').select('*').order('updated_at', { ascending: false })`
  * **Create:** insert a blank note, then select it
  * **Update:** on keystroke debounce (~500ms), send `update` (also bump `updated_at` locally for snappy UI)

**Goal:** You can create and edit a note and see it persist after reload.

## Day 4 — Tags + filtering + basic search

* Add a Tag input:

  * Simple approach: a comma-separated text field; on blur, upsert rows in `note_tags`.
* To filter by tag:

  * Query notes by `in` a subselect of `note_tags` for that tag.
* Simple search:

  * Client-side filter over loaded notes for now (optimize later).

**Goal:** You can add tags to a note and filter by tag; text search narrows the list.

## Day 5 — UX polish for the basics

* Keyboard shortcuts: New Note (Ctrl/Cmd+N), Save (Ctrl/Cmd+S).
* Loading states and error toasts (Mantine Notifications).
* Empty-state placeholders (“No notes yet”).

---

# 4) Days 6–9 — PGP export/import + cloud storage

## Day 6 — Local export (unencrypted)

* Add “Export → JSON” button:

  * Build an object `{ id, title, body_md, tags, updated_at }`
  * Use Tauri filesystem API to save a `.json` file

Docs: Tauri APIs overview [https://tauri.app/](https://tauri.app/) and FS plugin [https://tauri.app/v1/guides/features/filesystem/](https://tauri.app/v1/guides/features/filesystem/)

## Day 7 — PGP export (encrypted)

* Button “Export (PGP)”:

  * If user has pasted/loaded a **public key**, call your Python `/pgp/encrypt` with the note JSON string → get `armored` text → save as `.gpg` file.
* Add a tiny key manager page:

  * Paste public key and save it to local app storage (Tauri Store plugin).

## Day 8 — Import (plain + PGP)

* “Import” button:

  * If file ends with `.json`: read, insert to Supabase (or update if same `id`)
  * If file ends with `.gpg`: ask for **private key** and **passphrase**, call Python `/pgp/decrypt` → parse JSON → insert.
* Don’t store private keys online. Keep them only in local secure storage (or just paste-when-needed MVP).

## Day 9 — Optional: store exports online (private)

* In Supabase, create a **private bucket** named `exports`.
* Add “Upload last export” option:

  * For `.json` or `.gpg`, upload to `exports/userid/filename`.
  * Keep a simple `user_exports` table to list past uploads.

Supabase Storage: [https://supabase.com/docs/guides/storage](https://supabase.com/docs/guides/storage)

---

# 5) Days 10–13 — harden, package, test

## Day 10 — Harden auth & RLS (quick checks)

* Create a second Supabase user and confirm they **cannot** see the first user’s notes.
* Confirm uploads go to a private bucket and require login to list/download.

## Day 11 — Make Python a “sidecar” (no manual startup)

* Bundle Python code into a single binary with **PyInstaller**: [https://pyinstaller.org/](https://pyinstaller.org/)
* Configure **Tauri sidecar** so the app launches the Python binary automatically and talks to it on `127.0.0.1` (or via Tauri command/IPC if you later choose that route).
  Tauri sidecar guide: [https://tauri.app/v1/guides/features/sidecar/](https://tauri.app/v1/guides/features/sidecar/)

## Day 12 — Package the app

* Tauri bundler produces `.exe` (Windows) / `.dmg` or `.app` (macOS) / `.deb` (Linux).
  Packaging guide: [https://tauri.app/v1/guides/building/](https://tauri.app/v1/guides/building/)

## Day 13 — QA checklist

* Fresh install on a second machine/VM.
* Create account, create notes, edit, tag, search.
* Export JSON, import JSON.
* Export PGP with your public key; decrypt with your private key.
* Upload an export; verify you can list/download after login.
* Check logs for no secret data.

---

## A few plain-language guardrails

* **Frontend** = the window you see (React + Mantine). You’ll mostly assemble prebuilt components and wire button clicks to functions.
* **Backend helper** = your Python program doing PGP and export work. Keep all encryption/decryption **local**. Never send private keys or plaintext to Supabase.
* **Supabase** = online database + login. With “Row Level Security” (RLS), each user sees only their own notes.
* **Sidecar** = Tauri automatically launches your Python helper with your app so users don’t install Python.
* **PGP** = lock with recipient’s **public key**, unlock with their **private key**. For yourself, always include **your own public key** when encrypting so you can open your exports later.

---

## What you should have after Day 1 (sanity snapshot)

* Window opens (Tauri).
* A simple UI renders (React + Mantine).
* Python server responds on `/health`.
* Button that calls Python `/pgp/encrypt` returns armored text.
* Supabase keys added to `.env` (ready for auth tomorrow).

If you want, I can give you ready-to-paste React components for:

* Auth screen (email/password)
* Notes list + editor layout
* Export/Import dialog

Say the word and I’ll drop in the minimal code you can paste into `src/` to hit the ground running tomorrow.
