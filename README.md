<div align="center">
# 🌊 DataDocks
 
### Your own private cloud storage — on your own PC.
 
Upload, organize, preview and download your files from a clean, modern dashboard.
No subscription. No storage limit but your own disk. Your files never leave your computer.
 

</div>
---
 
## What is DataDocks?
 
DataDocks turns your computer into **your personal Google Drive**.
Keep all your photos, documents, videos, music and projects in one place, open them from any
device on your Wi-Fi, and stay in full control of your data.
 
---
 
## What's inside
 
### 📊 Dashboard
See everything at a glance: how many files you have, how much space they use, what you worked on
recently, and what kind of files take the most space.
 

### 📁 My Files — folders, just like on your computer
Create folders, organize your files, rename, move or copy them in a click.
 

### 👁️ Preview without downloading
Open photos, videos, music, PDFs and even code files right inside DataDocks.
 

### 🖱️ Right-click menu
Right-click any file to preview, download, favorite, rename, move, copy or delete it.
 

### 🔍 Instant search
Type a name, a file type or a category and results appear immediately.
 

### 🗂️ Grid or List — your choice
Switch between big visual cards and a compact detailed list any time.
 

### ⭐ Favorites
Star the files you use most and find them in one place.
 

### 🗑️ Trash — nothing is lost by accident
Deleted something by mistake? Restore it. Want it gone for good? Delete it permanently or empty the Trash.
 

### 📱 Works great on your phone
Open DataDocks on your phone's browser (same Wi-Fi) and use it just like on the PC.
 

### 💻 Built-in Terminal
Need your IP address or want to check your network? No need to open another window — it's built in.
Type `ip` and you instantly get the link to open DataDocks from your phone or another PC.
 

### ⚙️ Settings
Check server status, uptime and storage, and choose your default view.
 

---
 
## How is DataDocks different?
 
|  | **DataDocks** | Google Drive / Dropbox / OneDrive |
|---|---|---|
| **Cost** | Free | Free tier is small, more space costs money every month |
| **Storage space** | As much as your disk has | Fixed plan limits |
| **Who holds your files?** | **You** — they stay on your PC | A company's servers |
| **Needs internet?** | No — works on your own network | Yes |
| **Max file size** | Up to 10 GB per file | Depends on the plan |
| **Account / sign-up** | None | Required |
| **Ads or tracking** | None | Depends on the service |
| **Setup** | Double-click and go | Account + app install |
 
**Compared with a pen drive or external disk:** DataDocks has folders, search, previews and trash,
and you can open your files from your phone or another computer without plugging anything in.
 
---
 
## Why you'll like it
 
- 🔒 **Privacy** — your files stay on your own computer, not on someone else's server.
- 💸 **No monthly fees** — use all the space you already own.
- ⚡ **Fast on your own network** — copy big files between your devices over Wi-Fi at local speed.
- 📴 **Works offline** — no internet needed to use it at home.
- 🧩 **Any file type** — every kind of file can be stored. Nothing is blocked.
- 🖥️ **Feels like a real app** — opens in its own window, with its own icon.
- 🪶 **Light and simple** — no complicated setup, no account, nothing to configure.
---
 
## How to run DataDocks
 
### Step 1 — Install Python (one time only)
 
1. Go to [python.org/downloads](https://www.python.org/downloads/) and download **Python 3.10 or newer**.
2. Open the installer and **tick "Add Python to PATH"** at the bottom of the first screen. This is important.
3. Click **Install Now** and wait until it finishes.
> Already have Python? Open Command Prompt, type `python --version` and press Enter. If you see 3.10 or higher, you're ready.
 
### Step 2 — Get the DataDocks folder
 
1. Download the project (green **Code** button → **Download ZIP** on GitHub).
2. **Right-click the ZIP → Extract All.**
3. Move the extracted `DataDocks` folder to a place it can stay, for example `C:\DataDocks`.
   Don't run it from inside the ZIP, and don't delete or move the folder later.
### Step 3 — Choose how you want to open it
 
#### ✅ Option A — Desktop icon (easiest, recommended)
 
1. Open the `DataDocks` folder.
2. Double-click **`install_shortcut.bat`**. Wait while it sets things up (first time takes a minute).
3. A **DataDocks** icon appears on your Desktop.
4. Double-click that icon. DataDocks opens in its own window, like any other app. 🎉
From now on, just double-click the Desktop icon whenever you want to use DataDocks.
 
#### 🖥️ Option B — One `DataDocks.exe` file
 
1. Open the `DataDocks` folder and double-click **`build_exe.bat`**.
2. Wait 1–3 minutes. When it says **Done**, you'll find **`DataDocks.exe`** in the same folder.
3. Double-click `DataDocks.exe` to run. You can copy it to your Desktop or any folder.
**Don't want to install Python at all?** Build the `.exe` online for free:
1. Put the project on GitHub.
2. Open your repository → **Actions** → **Build DataDocks.exe** → **Run workflow**.
3. When it turns green, open the run and download **DataDocks-exe** from **Artifacts**. Extract it and run.
#### 🌐 Option C — Open it in your browser (also lets your phone connect)
 
1. Open the `DataDocks` folder and double-click **`start_datadocks.bat`**.
2. Keep the black window open (minimize it, don't close it).
3. Open your browser and go to **http://localhost:8000**.
This option is also the one to use if you want to open DataDocks from your **phone or another computer**.
 
### Step 4 — Open DataDocks on your phone or another PC (optional)
 
1. Start DataDocks with **Option C**.
2. In DataDocks, open **Terminal** and type `ip`. It shows a link like `http://192.168.1.20:8000`.
3. On your phone or other computer (connected to the **same Wi-Fi**), open that link in the browser.
4. If it doesn't open, Windows may be asking to allow Python through the firewall. Click **Allow access** (Private networks).
### Start DataDocks automatically when Windows starts (optional)
 
1. Right-click **`install_startup.ps1`** → **Run with PowerShell**.
2. From now on DataDocks starts quietly in the background every time you log in.
3. To turn it off later: open PowerShell in the folder and run `.\install_startup.ps1 -Uninstall`.
### How to close DataDocks
 
- **Option A / B:** just close the DataDocks window.
- **Option C:** close the black window.
### Where are my files saved?
 
- Option A, C and `start_datadocks.bat`: inside the `DataDocks` folder (`uploads` and `database`).
- Option B (`DataDocks.exe`): in `C:\Users\<your name>\AppData\Local\DataDocks`.
To back up your files, copy the **uploads** folder and the **database** folder together.
 
### Something not working?
 
| Problem | What to do |
|---|---|
| "`python` is not recognized" | Python wasn't added to PATH. Reinstall it and tick **Add Python to PATH**, then try again. |
| The setup stops with an error | Make sure you have internet during the first setup (it downloads what it needs), then run the `.bat` again. |
| Windows says **"Windows protected your PC"** | Click **More info → Run anyway**. |
| `DataDocks.exe` is blocked and there's no "Run anyway" | Your PC has *Smart App Control* on, which blocks apps without a paid signature. Use **Option A** or **Option C** instead — they work without the `.exe`. |
| The app opens in the browser instead of its own window | That's fine, it works the same. For the app window, install **Microsoft Edge WebView2 Runtime** (free from Microsoft). |
| "Port already in use" / page doesn't open | DataDocks may already be running. Close it fully and start again. |
| My phone can't open the link | Same Wi-Fi? Started with **Option C**? Allowed Python in the firewall? Try the link from `ip` again. |
| My files are missing | Make sure you're opening the same `DataDocks` folder you used before. Your files live inside it. |
 
---
 
## How to use DataDocks
 
| I want to… | Do this |
|---|---|
| **Upload files** | Drag files into the window, or click **Upload** and pick them. A progress panel shows speed and time left, and you can cancel any upload. |
| **Create a folder** | Go to **My Files** → **New folder**. |
| **Open a folder** | Click it. Use the path at the top to go back. |
| **Preview a file** | Click it — photos, videos, music, PDFs and text/code open inside the app. |
| **Download a file** | Click the download button in the preview or in the file's menu. |
| **Rename / Move / Copy** | Open the file's or folder's menu and choose the action. |
| **Mark as favorite** | Click the ⭐ on a file. Find them all under **Favorites**. |
| **Find a file** | Use the search bar at the top. |
| **Switch Grid / List** | Use the two buttons at the top right of My Files. |
| **Delete a file** | Open its menu → **Delete**. It moves to **Trash**. |
| **Get a file back** | Open **Trash** → **Restore**. |
| **Free up space** | Open **Trash** → **Empty trash**. |
| **Check your IP / network** | Open **Terminal** and type `ip` (or `help` to see everything). |
 
### Open DataDocks on your phone or another PC
 
1. On the PC that runs DataDocks, open **Terminal** and type `ip`.
2. On your phone or other computer (same Wi-Fi), open the link it shows — for example `http://192.168.1.20:8000`.
### Terminal commands
 
| Command | What it shows |
|---|---|
| `ip` | Your IP address and the link to open DataDocks from other devices |
| `publicip` | Your public (internet) IP |
| `ipconfig` | Full network details |
| `ping google.com` | Check if a website or device is reachable |
| `dns google.com` | Find the IP address of a website |
| `status` | Is DataDocks running, and for how long |
| `storage` | Disk space and how much DataDocks uses |
| `hostname`, `whoami`, `sysinfo`, `date` | Basic info about your computer |
| `clear` / `help` | Clear the screen / show all commands |
 
---
 
## Good to know
 
- DataDocks has **no password**. Use it on networks you trust (your home Wi-Fi), and don't open it to the public internet.
- It is **not a backup** by itself — your files live on one PC. Keep a copy of important files elsewhere too.
- If Windows shows **"Windows protected your PC"**, click **More info → Run anyway**. This appears for any app that isn't from a big publisher.
---
 
## Questions
 
**Does it cost anything?** No.
 
**Do I need internet?** No. You only need it for the `publicip` command.
 
**Where are my files?** On your own computer. Nothing is uploaded anywhere.
 
**Can I store any file type?** Yes. Common types get nice icons and previews; every other type is stored and downloaded normally.
 
**Can other people on my Wi-Fi see my files?** Only if they have the DataDocks link and you started it in sharing mode. The desktop app is for your PC only by default.
 
---
 
<div align="center">
Made by **0xNors**
 
</div>
 
