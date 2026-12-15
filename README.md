# Poké Stock v3: auto-fill, market prices and a shared inventory

This version adds three things:

- **Auto-fill:** scan a new barcode and the product name, type and a photo fill in by themselves.
- **TCGplayer matching:** tap the matching TCGplayer product once and its market price goes in as the value.
- **Daily price updates:** every linked item's value refreshes each day, and the list shows how much it moved.

New in v3: **share one live inventory with your wife** (or anyone you give the household code). Changes on either phone show up on the other within seconds (Part D).

Upgrading keeps everything you've already entered.

## How it fits together

| Piece | Where it runs | What it does | Cost |
|---|---|---|---|
| The app (`index.html` etc.) | GitHub Pages → your iPhone | Scanning, your inventory, matching | Free |
| `scripts/build_catalog.py` + `.github/workflows/prices.yml` | GitHub Actions, once a day | Downloads every sealed Pokémon product and its TCGplayer market price from TCGCSV into `data/sealed.json` on your site | Free (public repo) |
| `worker/worker.js` | Cloudflare Workers | Relays barcode lookups to UPCitemdb (it blocks direct requests from apps), and stores the shared inventory in a Cloudflare D1 database | Free plan |

---

## Part A: Update your GitHub repo (about 10 minutes, on a computer)

1. **Upload the updated app files.** In your repo, click **Add file → Upload files**. Drag in `index.html`, `sw.js` and `README.md` (these replace the old ones), then click **Commit changes**.
2. **Add the price script.** Click **Add file → Create new file**. In the name box type `scripts/build_catalog.py` (typing the `/` creates the folder). Paste in the contents of `scripts/build_catalog.py` from this zip, then click **Commit changes**.
3. **Add the daily job** the same way. Name the new file `.github/workflows/prices.yml` (with the leading dot) and paste in the contents of `prices.yml`. Commit.
   *(Creating these two files in the browser is easier than uploading them, because Mac and Windows hide folders that start with a dot.)*
4. **Switch how Pages publishes.** Go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**. The daily job now publishes the site together with the price file.
5. **Build the first price file.** Open the **Actions** tab and enable workflows if GitHub asks. Click **Update prices and publish app → Run workflow → Run workflow**. It takes about 3–5 minutes. When it finishes with a green check, `data/sealed.json` appears in your repo.

From then on it runs on its own every day at about 4:40 pm Eastern, shortly after TCGplayer's daily prices are collected.

---

## Part B: Create the barcode-lookup Worker (about 5 minutes)

1. Create a free account at https://dash.cloudflare.com (no card needed).
2. Go to **Workers & Pages → Create → Create Worker** (start from "Hello World"). Name it `poke-stock` and click **Deploy**.
3. Click **Edit code**. Delete what's there, paste in all of `worker/worker.js` from this zip, then click **Deploy**.
4. Go to the Worker's **Settings → Variables and Secrets → Add**:
   - Type: **Text**
   - Name: `ALLOWED_ORIGIN`
   - Value: `https://YOUR-USERNAME.github.io` (just that: no trailing slash, no repo name)

   Then click **Deploy**. This makes the relay answer only your app, so nobody else can use up your free lookups.
5. Copy the Worker's address, something like `https://poke-stock.yourname.workers.dev`.

---

## Part C: On the iPhone

1. **Get the new version.** Open the app from the Home Screen icon. If it still looks like the old version, swipe it away completely and open it again.
2. **Connect the relay.** Tap **Settings**, paste the Worker address, tap **Test connection** (it should say *Connected ✓*), then **Save**.
3. **Link what you already own.** In Settings, tap **Find matches for unlinked items**. For each item, pick the matching TCGplayer product. The list filter **No price link** shows what's left.

---

## Part D: Share the inventory with your wife (about 10 minutes)

### In Cloudflare (on a computer)

1. **Create the database.** Go to **Storage & Databases → D1 SQL Database → Create**, name it `poke-stock-db`, and click **Create**. You don't need to create any tables; the Worker does that itself.
2. **Connect it to the Worker.** Open your `poke-stock` Worker → **Settings → Bindings → Add → D1 database**. Set the variable name to **`DB`** (exactly that), choose `poke-stock-db`, and click **Deploy** (or **Save**).
3. **Choose a household code.** In the Worker's **Settings → Variables and Secrets → Add**:
   - Type: **Secret**
   - Name: `HOUSEHOLD_CODE`
   - Value: a code you'll both type, at least 6 characters. A few random words work well, such as `blue-otter-pancake-91`.

   Click **Deploy**. Anyone with this code and the Worker address can see and change the inventory, so don't post it publicly.
4. **Update the Worker's code.** Click **Edit code**, replace everything with the new `worker/worker.js` from this zip, and click **Deploy**.

### Update the app on GitHub

Upload the new `index.html` and `sw.js` (**Add file → Upload files → Commit**). The Action republishes the site in a minute or two. Phones pick it up the next time they open the app; if not, swipe the app away completely and reopen it.

### On your phone (do this first)

1. Open the app → **Settings**. **Test connection** should now say *Connected ✓ · sharing available*.
2. Enter the household code → **Connect this phone**. Your current items are uploaded to the shared inventory.

### On your wife's phone

1. In **Safari**, open your app address (`https://YOUR-USERNAME.github.io/poke-stock/`), then tap **Share → Add to Home Screen**.
2. Open it from the new icon → **Settings**. Paste in the **Worker address** and the same **household code**, then tap **Connect this phone**. The whole inventory downloads.

*(Tip: AirDrop or text her the Worker address and code so she can paste them.)*

### How sharing behaves

- **Syncing:** each phone syncs when it opens, every 20 seconds while it's open, and right after any change.
- **Offline:** each phone keeps its own full copy. Scanning works with no signal, and the header shows *(N to send)* until it reconnects.
- **Counts add up:** scans and the +/− buttons are sent as "+1 / −1", so two people scanning at the same time still give the right total.
- **Edits:** for edits to an item's details (name, price paid, notes, photo), the most recent save wins.
- **Joining with items already on the phone:** you choose **Combine them** or **Use the shared list only**.
- **Stopping:** **Stop sharing on this phone** keeps that phone's items but stops syncing. The shared copy isn't touched.
- **Market values:** each phone refreshes them from the same daily price file, so they match without extra syncing.

## Day to day

- **New barcode:** the form opens, looks the barcode up, and lists the most likely TCGplayer products. Tap the right one; check variants carefully, like a Pokémon Center ETB vs. a regular ETB, or a single box vs. a case. Add what you paid, then **Save**.
- **If the barcode isn't found** (or you've hit the daily limit), just type in the search box, e.g. *surging sparks booster box*.
- **Values refresh automatically.** The first time you open the app each day after new prices are out, linked values update. The list shows each item's change since about 30 days ago, and **Sort → Biggest price moves** ranks them.
- **To set a value yourself**, untick *Update value daily from TCGplayer* on that item.
- **Use my own photo** stores a picture on the phone if you'd rather see your actual box.

## Good to know

- **Barcode coverage:** UPCitemdb's free plan allows about 100 lookups a day and doesn't know every Pokémon product. Each barcode is only looked up once (the answer is remembered on your phone). If a lookup fails, searching by name works the same.
- **Shared daily limit:** the free limit may be counted per network address, and Cloudflare shares addresses between many Workers. On some days you could see *lookups used up* even if you've done few. Matching by name still works.
- **What "market value" means:** it's TCGplayer's *Market Price*, based on recent sales of sealed product, refreshed once a day. A few products have no market price; then the lowest current listing is used.
- **One barcode, several products:** some products share a UPC across variants, such as tins with different Pokémon. Link whichever variant you have.
- **Keeping the daily job alive:** GitHub pauses scheduled jobs in repos with no activity for 60 days. The job saves a commit whenever prices change, which normally keeps it running. If it ever stops, open **Actions** and re-enable it.
- **Backups:** **Back up / export CSV** now also includes the TCGplayer link and image columns, so a restore keeps your matches. Keep exporting now and then even with sharing on: it's your copy if anything goes wrong in Cloudflare.
- **Privacy:** with sharing on, the inventory (including any photos you took) is stored in **your** Cloudflare account's database, not on anyone else's service.

## Credits

Prices: TCGplayer market data via [TCGCSV](https://tcgcsv.com). Barcode data: [UPCitemdb](https://www.upcitemdb.com). Barcode reading: ZXing (Apache 2.0, see `ZXING-LICENSE.txt`).
