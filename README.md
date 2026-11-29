# stuff-picker

Find new, interesting products to sell by checking Instagram accounts that sell products and showing their best-performing recent posts.

Each run checks every account on your Watchlist, keeps the posts that pass your Filter (likes, comments, engagement rate, post age), and opens a report in your browser with 🆕 New posts first. Every run is recorded in `stuff-picker.db`, so a post you've already been shown isn't marked New again.

## Use it

1. Do the one-time Instagram setup in [SETUP.md](SETUP.md).
2. `cp settings.example.ini settings.ini`, then fill in your Watchlist and Filter.
3. Run:
   ```bash
   python3 pick.py
   ```
   Reports are saved in `reports/`. Use `--no-open` to skip opening the browser.

Needs Python 3.10 or newer. There are no packages to install.

## Develop

```bash
python3 -m unittest
```

Vocabulary is in [GLOSSARY.md](GLOSSARY.md). Decisions are in [docs/adr/](docs/adr/). The shelved full team product is in [docs/shelved/](docs/shelved/full-product-design.md).
