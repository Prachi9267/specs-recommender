# Frame finder

Recommends spectacle frame styles from face shape (selfie or live camera), skin undertone
(wrist veins + two questions) and a short quiz, with a live video try-on, links to matching
frames on Lenskart, Titan Eye+, Fastrack, John Jacobs and Ray-Ban, and a feedback step.
Face and hand tracking run in the browser with MediaPipe; no photo is uploaded anywhere.

- `web/`: the website (plain HTML + MediaPipe files). Deploys to Vercel.
- `backend/`: optional Python + FastAPI frame search API. Deploys to Render. The website
  does not call it yet.

## 1. Put it on GitHub (no command line needed)

1. Unzip `frame-finder.zip`.
2. On github.com click **+** (top right) > **New repository**. Name it `frame-finder`,
   choose Public or Private, leave "Add a README" unticked, click **Create repository**.
3. On the empty repo page click **uploading an existing file**.
4. Open the unzipped `frame-finder` folder and drag everything inside it (`web`, `backend`,
   `README.md`, `render.yaml`, `.gitignore`) into the browser. Keep the folders.
   `.gitignore` is hidden on some computers: it's fine to skip it.
5. Click **Commit changes**.

## 2. Deploy the website on Vercel

1. Go to vercel.com and sign in with GitHub.
2. **Add New** > **Project** > **Import** next to `frame-finder`.
3. Set **Root Directory** to `web` (click Edit next to it). Framework preset: **Other**.
   Leave the build and output settings empty.
4. Click **Deploy**. You get a link like `https://frame-finder-xyz.vercel.app`.
5. Open it and allow camera access. The live camera works there because the site is on https.

Every later commit to GitHub redeploys the site automatically.

## 3. (Optional, later) Deploy the API on Render

1. On render.com sign in with GitHub, then **New** > **Blueprint**, and pick the repo.
   Render reads `render.yaml` and creates a free web service from `backend/`.
2. Check it at `https://<your-service>.onrender.com/health`.
   Free services sleep when idle, so the first request after a while takes ~30 seconds.
3. Free Render disks are wiped on each deploy, so import frames during the build or move
   to a hosted database before relying on stored data. See `backend/README.md`.

## Run locally

    cd web && python3 -m http.server 8000     # then open http://localhost:8000
    # the camera works on localhost too
