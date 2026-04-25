# 🚀 Deployment Guide

How to get your dashboard live on the internet in 5 minutes.

---

## Option 1: GitHub Pages (recommended — free forever)

### Step 1 — Create a GitHub account
If you don't have one: https://github.com/signup

### Step 2 — Create a new repository
1. Click the **+** icon top right → **New repository**
2. Name it: `ipl-dashboard` (or anything you like)
3. Make it **Public** (required for free GitHub Pages)
4. Click **Create repository**

### Step 3 — Upload these files
Two ways:

**A) Drag-and-drop (easier)**
1. On your new empty repo page, click **uploading an existing file**
2. Drag the entire `IPL-Dashboard` folder contents into the browser
3. Click **Commit changes**

**B) Git command line (if you know it)**
```bash
cd IPL-Dashboard
git init
git add .
git commit -m "IPL Analytics Dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ipl-dashboard.git
git push -u origin main
```

### Step 4 — Enable GitHub Pages
1. In your repo, click **Settings** (top right)
2. Click **Pages** in the left sidebar
3. Under **Source**: select **Deploy from a branch**
4. Branch: **main** · Folder: **/ (root)**
5. Click **Save**

### Step 5 — Wait 1-2 minutes
GitHub will show a banner: *"Your site is live at https://YOUR-USERNAME.github.io/ipl-dashboard/"*

**That's your portfolio link.** Paste it on LinkedIn, your resume, anywhere.

---

## Option 2: Netlify (also free, even faster)

1. Go to https://app.netlify.com/drop
2. Drag the `IPL-Dashboard` folder onto the page
3. Done — you get a `random-name.netlify.app` URL instantly
4. (Optional) Sign up for an account to get a custom URL

---

## Option 3: Open locally (no internet needed)

Just double-click `index.html` and it opens in your browser. Works offline.

---

## What to do AFTER it's live

### 1. Add it to your LinkedIn
- **Featured section** → Add link → paste your dashboard URL
- Use a screenshot of the hero card as the cover image

### 2. Add it to your LinkedIn experience
Add a new "Project" entry:
- **Title:** IPL.DECODED — Interactive BI Dashboard
- **Description:** [paste from README]
- **Skills:** Python, SQL, JavaScript, Power BI alternatives, Data Visualization

### 3. Make a LinkedIn post about it
Use the LinkedIn launch post template (in this repo) — but post the GitHub Pages URL in the **first comment**, not the post itself (LinkedIn algorithm de-ranks external links).

### 4. Add it to your resume
Under "Projects":

> **IPL.DECODED — Interactive BI Dashboard** | [link]
> End-to-end data analytics project: cleaned 283K ball-by-ball records,
> built single-page application with hash routing, season filters, and
> drill-downs. Stack: Python · pandas · SQL · JavaScript · Chart.js

---

## Need to update the dashboard later?

Just re-upload `index.html` to your GitHub repo. Changes go live in 1-2 minutes automatically.

---

## Common issues

**"My GitHub Pages link shows a 404"**
→ Wait 2 full minutes after enabling Pages. First deployment takes longer.

**"Images not loading on GitHub Pages"**
→ Check the `images/` folder is uploaded. Filenames are case-sensitive on Linux servers (GitHub Pages runs Linux).

**"Charts not rendering"**
→ You need an internet connection — Chart.js loads from a CDN.

**"How do I get a custom domain like ipl-dashboard.com?"**
→ Buy a domain from Namecheap/Google Domains, then in GitHub Pages settings add it under "Custom domain". GitHub gives you free HTTPS.
