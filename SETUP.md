# One-time setup: connect Stuff Picker to Instagram

Stuff Picker reads other accounts' posts through Instagram's official API (see `docs/adr/0001-official-instagram-api.md`). That requires **your own** Instagram Business or Creator account and a free Meta developer app. Plan for 30–60 minutes. You only do this once.

At the end you'll have two values for `settings.ini`: **`ig_user_id`** and **`access_token`**.

> Meta renames menus often. If a button below has moved, search the Meta developer docs for the bolded term.

## 1. Make your Instagram account a Professional account

Instagram app → Settings → **Account type and tools** → **Switch to professional account** → choose **Business** (or Creator).

## 2. Link it to a Facebook Page

The API reaches Instagram through a Facebook Page.

1. Create a Facebook Page if you don't have one (it can be a minimal page for your shop).
2. Page → Settings → **Linked accounts** → Instagram → connect the account from step 1.

## 3. Create a Meta developer app

1. Go to <https://developers.facebook.com/apps> and log in with the Facebook account that manages the Page.
2. **Create app** → use case **Other** → app type **Business**.
3. In the app dashboard, add the **Instagram** product, choosing the **API setup with Facebook login** option.

The app can stay in Development mode. You're its admin, which is enough for your own use.

## 4. Get a token and your account ID

1. Open the **Graph API Explorer**: <https://developers.facebook.com/tools/explorer/>
2. Pick your app at the top right, then **Add a permission** and tick:
   `instagram_basic`, `pages_show_list`, `pages_read_engagement`, `business_management`
3. Click **Generate Access Token** and approve the pop-up (select your Page and Instagram account).
4. In the query box, run:
   ```
   me/accounts?fields=name,instagram_business_account{id,username}
   ```
   Find your Page in the result. The `id` inside `instagram_business_account` is your **`ig_user_id`**.

## 5. Make the token last

The token from the Explorer expires in about an hour. Exchange it for a **60-day token**:

```
https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=APP_ID&client_secret=APP_SECRET&fb_exchange_token=SHORT_TOKEN
```

`APP_ID` and `APP_SECRET` are under the app's **App settings → Basic**. Open the URL in a browser; the `access_token` in the response is your **`access_token`**.

When it expires, the report lists every account as 「Instagram 連線已失效」. Repeat steps 4–5.

*Optional, never-expiring:* in **Meta Business Suite → Business settings → System users**, create a system user, assign it your app and Page, and generate a token with the same permissions. Use that token instead.

## 6. Fill in settings.ini and test

```bash
cp settings.example.ini settings.ini
```

Put `ig_user_id` and `access_token` into `[instagram]`, then run:

```bash
python3 pick.py
```

The example Watchlist contains `instagram` (Instagram's own Business account), so a working setup shows its posts. If it says 「找不到帳號」 for an account you know exists, that account is a personal account. The API can only see Business and Creator accounts.
