# The Morning Brief — Free Auto-Updating News Website

Your personal daily news dashboard covering **World, India, Karnataka, Current Affairs (India & Karnataka), Business, Tech & AI, Science, Sports, and Culture**.

## Refresh Schedule (IST)
- **Every 2 hours (6:00 AM – 11:00 PM IST):** **6 AM, 8 AM, 10 AM, 12 PM, 2 PM, 4 PM, 6 PM, 8 PM, 10 PM, and 11 PM IST**
- **Quiet overnight (12:00 AM – 5:59 AM IST):** No refreshes run overnight; all 12 AM–5 AM news is bundled into the expanded **6:00 AM IST Morning + Overnight Edition**.
- Powered completely free by GitHub Pages + GitHub Actions—no paid APIs, no servers, and no coding required.

## 5-Minute Setup on GitHub (Browser Only)

1. **Create a free GitHub account** at [github.com](https://github.com).
2. Click the **+** icon (top right) → **New repository**.
   - Name it `morning-news`
   - Choose **Public**
   - Click **Create repository**
3. **Upload these files**:
   - Click **uploading an existing file** on the new repository page.
   - Drag and drop everything inside this folder (`index.html`, `fetch_news.py`, `README.md`, `data/`, and `.github/`).
   - *(Tip on Mac: press `Command + Shift + .` in Finder if you don't see the `.github` folder.)*
   - Click **Commit changes**.
4. **Turn on your live website**:
   - Go to **Settings → Pages**.
   - Under **Branch**, choose `main` and `/ (root)`, then click **Save**.
   - Wait ~1 minute and refresh—your live link (`https://<your-username>.github.io/morning-news/`) will appear at the top!
5. **Enable automatic 3-hour updates**:
   - Go to **Settings → Actions → General**.
   - Scroll to **Workflow permissions**, choose **Read and write permissions**, and click **Save**.
   - Open the **Actions** tab → **Daily Morning News Refresh** → **Run workflow** to test your first live refresh immediately.
