# Prompt for the next Claude Code session

Copy everything below the line into a new session on the `frontline-ares-rift` repository.

---

Publish the FRONTLINE: Ares Rift Fandom wiki. Do the whole job without asking me anything; when you are finished, reply with the wiki link and a short summary of what you published.

Context:
- The wiki already exists: https://frontline-ares-rift.fandom.com (main page "Frontline: Ares Rift Wiki"). I am its founder.
- All the tooling is in this repo on branch `claude/happy-franklin-drrt3i`, in the `wiki/` folder. Check out that branch first (`git fetch origin claude/happy-franklin-drrt3i && git checkout claude/happy-franklin-drrt3i`). Read `wiki/README.md`.
- `wiki/build.py` generates every page from the official website's data (https://frontline-ares-rift.vercel.app). `wiki/upload.py` publishes it with the MediaWiki API.
- My Fandom bot credentials are already in this environment as the variables `FANDOM_BOT_USER` and `FANDOM_BOT_PASSWORD`. Never print, log or commit the password, and never ask me to paste it.

Steps:
1. Check that both variables are set (print only whether they are set, not their values). If they are missing, stop and tell me to add them in the environment settings, then start a new session.
2. `pip install requests` if needed, then `python3 wiki/build.py`.
3. `python3 wiki/upload.py --dry-run` to confirm the login works.
4. `python3 wiki/upload.py`. It uploads about 580 images, then about 70 pages, and it is safe to re-run. If it stops partway (rate limits, network), run it again until it finishes. If individual items fail, read `wiki/out/upload-log.json`, fix the cause in `build.py` or `upload.py`, rebuild and re-run.
5. If `MediaWiki:Wiki-navigation` was skipped because the bot lacks the interface-editing right, don't treat that as a failure; mention in your summary that I can enable the grant "Edit the MediaWiki namespace and sitewide/user JSON" on Special:BotPasswords and re-run `python3 wiki/upload.py --only "MediaWiki:Wiki-navigation"`.
6. Check the result through the API, not by guessing: fetch the parsed HTML of the main page, "Vanta" and "Operators" (`action=parse`), and confirm there are no red links to missing templates and no broken file links (look for `class="new"` links and for "Template:" or "File:" red links). Fix anything broken and re-upload just those pages with `--only`.
7. If you changed any scripts, commit and push to `claude/happy-franklin-drrt3i`. Don't open a pull request.
8. Reply with: the main page link https://frontline-ares-rift.fandom.com/wiki/Frontline:_Ares_Rift_Wiki, links to 3 example pages (Vanta, Operators, Ares Rift (map)), the counts of pages and images published, and anything I still need to do by hand (for example the theme, logo, or the navigation grant).
