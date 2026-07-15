# Hosting the Browser Dashboard with GitHub Pages

The browser dashboard under `docs/` is intentionally static. GitHub Pages can
serve the HTML, CSS, JavaScript modules, SVG, PNG, and GIF files directly from
the repository without a Python backend.

## 1. Push the repository to GitHub

Ensure the repository contains:

```text
docs/
├── index.html
├── styles.css
├── app.mjs
├── physics.mjs
└── assets/
```

## 2. Enable GitHub Pages

Open the repository on GitHub and go to:

```text
Settings
→ Pages
→ Build and deployment
→ Source: Deploy from a branch
→ Branch: main
→ Folder: /docs
→ Save
```

## 3. Wait for deployment

GitHub will publish the site at a URL similar to:

```text
https://<YOUR_GITHUB_USERNAME>.github.io/wave-hydrodynamics-simulator/
```

The exact URL is shown in the repository's Pages settings after deployment.

## 4. Test the live dashboard

Verify that:

1. the page loads without a Python installation;
2. the historical `d = 12 m`, `H = 3 m`, `T = 6 s` case calculates;
3. the animation starts only after `Calculate and Simulate` is selected;
4. shallow, intermediate, and deep-water cases show the correct regime;
5. deep-water particle rows stop at the conventional `L/2` wave base;
6. result values agree with the desktop Python application.

## Local browser test before publishing

From the repository root:

```powershell
uv run python -m http.server 8000 --directory docs
```

Open:

```text
http://localhost:8000
```

## Browser physics parity test

When Node.js is available:

```powershell
node --test tests/web_physics.test.mjs
```

The browser implementation is intentionally limited to the V1.0 Airy-wave
scope. Future multi-theory solvers should avoid uncontrolled duplication by
introducing a shared numerical specification and stronger cross-interface
parity tests.
