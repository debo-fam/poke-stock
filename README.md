# Pokémon inventory: standalone iPhone app

A barcode inventory tracker that runs entirely on your iPhone. Your data is kept in Safari's on-device storage. It is never uploaded, and no account is needed to use it.

## What's in this folder

| File | What it does |
|---|---|
| `index.html` | The app |
| `zxing.min.js` | Barcode reader, bundled so scanning works offline |
| `sw.js` | Saves the app on the phone so it opens with no signal |
| `manifest.webmanifest`, `*.png` | Home Screen name and icon |
| `ZXING-LICENSE.txt` | License for the barcode reader (Apache 2.0) |

## One-time setup: host it free on GitHub Pages (about 10 minutes, on a computer)

The page needs an `https://` address so Safari will allow the live camera. GitHub only hosts the app's files. Your inventory never goes there.

1. Sign in at https://github.com (or create a free account).
2. Click **+** (top right) → **New repository**. Name it something like `poke-stock`, set it to **Public** (free Pages needs public), and click **Create repository**.
3. On the new repo page, click **uploading an existing file**. Drag in **all the files in this folder** (not the folder itself), then click **Commit changes**.
4. Go to **Settings → Pages**. Under *Build and deployment*, set Source to **Deploy from a branch**, Branch to **main**, folder **/ (root)**, then click **Save**.
5. Wait a minute or two, then refresh the page. It shows your address: `https://YOUR-USERNAME.github.io/poke-stock/`

The code is public, but that's just the app. Your inventory lives only on your phone.

## Install on the iPhone

1. Open that address in **Safari** (not Chrome, and not in Private Browsing).
2. Tap **Share** → **Add to Home Screen** → **Add**.
3. Open it from the new **Poké Stock** icon. When you first tap *Start scanning*, allow camera access.

Always open it from the Home Screen icon. The Home Screen copy and the Safari tab keep **separate** data, and iOS keeps Home Screen app data more reliably.

## Using it

- **Start scanning.** Point the camera at barcodes, one after another. Each known UPC adds 1, with a beep. A new UPC opens the form, and the scanner comes back after you save.
- **Scan removes −1.** Use this for sales or opened product. You can also flip modes inside the scanner with **Switch mode**.
- **Take photo** and the UPC box are backups for hard-to-read barcodes. The box also works with a Bluetooth barcode scanner.
- Tap any item to edit its set, type, price paid and current value. Totals update at the top.

## Back up regularly

Tap **Back up / export CSV** and save the file to Files / iCloud Drive or email it to yourself. The app reminds you after two weeks without a backup. If you delete the Home Screen icon or erase Safari's website data, the inventory is gone unless you have a CSV. To restore, or to move data from the Claude-hosted version, use **Import CSV**.

## Updating the app later

If you change `index.html`, also change the `VERSION` line at the top of `sw.js` (for example `v1` → `v2`) and upload both. The phone picks up the new version the next time it opens the app with a connection. Your data is not affected.
