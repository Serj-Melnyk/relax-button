# Notes for coding agents (Codex, Claude)

ASMR Fidget: Pink Noise (until 2026-11-23 "Digital Fidget: Mental ASMR") — Capacitor app (Android first, iOS also built), package
`com.antistress.relaxbutton`. The owner talks in Ukrainian; keep user-facing notes in Ukrainian.

## Where things are

- `index.html` (repo root) is the whole web app: markup, CSS and JS in one file (~13.7k lines).
  `www/` is the web payload Capacitor ships. **Edit the root files, then copy to `www/`**
  (`cp index.html www/index.html`; assets mirror `assets/` → `www/assets/`), then `npx cap sync`.
  `npm run check` (`scripts/release-check.js`) fails if `www/` or the native copies are stale.
- Android native: `android/app/src/main/java/com/antistress/relaxbutton/`
  - `NoisePlaybackService.java` — continuous noise loops (two ExoPlayers, crossfade timed from
    the outgoing player's position).
  - `NativeHapticPlugin.java` — JS ↔ native bridge (`startNoiseLoop` etc.).
- iOS native: `ios/App/App/NativeHapticPlugin.swift` — loops a PCM buffer with the crossfade baked in.
- Release notes, Play Console logs, store listing texts: `release/` (`CHANGELOG.md` is the
  per-version history, Ukrainian).
- Session logs: `docs/WORKLOG-*.md` — read the latest one first.
- Promotion (since 2026-12-01): Play category is Music & Audio; first phone screenshot = `release/google-play/experiment-2026-12/variant-B-01.png`; Reddit is unreachable for Claude, so another agent finds threads and Claude drafts replies. See `docs/WORKLOG-2026-12-03.md`.
- Premium promo codes (2026-12-22): 50 one-time codes for `premium_lifetime`, valid to 2027-01-31; 500 per quarter. Never commit the codes. See `docs/PROMO-GIVEAWAY-2026-12-22.md`.
- `main` = the current state, the same as Google Play 1.0.29 (vc33) and the live site (cleanup 2026-12-03). Start all new work from `main`,
  in this folder (`~/Desktop/Button`); all old branches and worktrees were deleted. Safety tags: `v1.0.29` (release),
  `stable-2026-12-03` (known-good), `archive/*` (unmerged old experiments). Old uncommitted files: `tmp/archive-2026-12-03/`.
- Rules: tag every Play release (`vX.Y.Z`); a push to `main` auto-deploys `site/` to relaxbutton.melnyklabs.com (Vercel),
  so never push an older `site/` to main. Build Android with `JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"`.
- Monitoring policy: no analytics/crash SDKs (Data Safety says nothing is collected). Use Play Console only:
  Android vitals, reviews, Statistics, pre-launch report, email notifications. See `docs/WORKLOG-2026-10-16.md`.
- Premium paywall entry points: Account panel row `#account-premium` (always visible), bottom-sheet `#sheet-premium`,
  top crown `#click-premium-button` (Classic Button skin only), taps on locked items (not during the 3-day trial).
  Buyers get the same `#paywall` card in `.is-owned` mode ("Premium is active", Done). The owner's phone has a
  license-test purchase, so it always shows the buyer state until that order is refunded in Play Console.
- **Launch must never wait for the store.** Offline, `store.initialize()` never resolves (the plugin retries forever), so app start uses
  `BillingBridge.initializeForLaunch()`, never `initialize()`. Last confirmed Premium is cached in `rb_premium_confirmed`.
  After touching billing or `initApp`, run `node scripts/offline-launch-test.js` (tests `www/`). See `docs/WORKLOG-2026-12-22.md`.
- Skin `ocean` (Ocean / Океан) sits before `people` on Home; Premium after the trial like every non-Click skin (access is
  only `ACCESS_DEFAULTS.freeSkinIds/freeSoundProfileIds`; the `free` flag in SKINS/SOUND_PROFILES does not gate anything).
  Ocean = `ocean-surf`, `ocean-gentle`, `ocean-soothing-waves` + the two pink-skin sea sounds `brown-ideal-ocean-waves`,
  `infrared-ocean-waves` (same ids, listed in both sets, no duplicate files). 2026-10-21 sounds kept: `rain-window-glass`,
  `rain-calming`, `rain-sleep`, `rain-city-roof`, `pink-low-noise`, `infrared-soft-noise`, `infrared-fan`.
  Removed on the owner's request (21.10): Radio Noise, Rainy Day in Town, Light Rain Outside, Tile Roof Rain, Gentle Rain,
  Soothing Deep Noise, Beach Waves, Soft Waves, Night Sea, People Catering. "New" badges: `NewContent.ids`.
- Green Noise skin uses `Loop-GREEN-rain-window.m4a` (real window rain EQ'd to a green shape, checked by
  `scripts/noise-psd.py` `green_shape`); the same file is `rain-green-window` "Green Rain" in the Rain skin. Pixabay files
  labelled "green noise" were not green when measured — always measure before using one.
- Web payload budget is 65 MB (`npm run check`); after the 2026-10-21 sounds it is ~64 MB. New loop files are cut to the part
  that plays (loopStart 0.3, loopEndTrim 0.05) to fit. Any further audio needs space found first.
- Rating prompt (`RatePrompt` in `index.html`): after the 3rd launch Android calls `AppUpdate.requestReview()` (Google Play
  In-App Review, `com.google.android.play:review`, in `AppUpdatePlugin.java`); our own star modal is only the fallback (web, iOS,
  or when the flow fails). The Settings row "Rate App" opens the Play listing on Android (`openFromSettings`): Google asks not to
  start the review card from a button. The real card only appears in builds installed from Play (internal testing or production).
- Store listing text: the current one is `release/google-play/listing-2026-10-29.json` (7 languages, ASO from the 2026-10-29
  Sonar audit: titles must keep "ASMR" (owner) and "Pink Noise" (owner's taste; Sonar 2026-11-02: pink 36/25 beatable vs brown 37/37 not beatable), short descriptions name both noises, short descriptions avoid "no ads"/price words, which Play flags). `metadata.md` is old.
- App name: launcher label "ASMR Fidget" (`strings.xml`, `Info.plist`, `capacitor.config.json`); in-app/site "ASMR Fidget: Pink Noise" (UK "ASMR Fidget: рожевий шум"). Play titles in `listing-2026-10-29.json` were updated to match (not yet uploaded to Play as of 2026-11-23).
- App icon (2026-11-23, owner picked variant C): the wooden Home button in its stone ring on a sand gradient `#DEC8AA → #C4A884`, built by `scripts/make-wood-icons.py` (mipmaps, Play 512, iOS 1024, site favicon); adaptive background is the gradient `drawable/ic_launcher_background.xml`. Older icons: grey disc with purple button (`b7add98`), navy squircle (1.0.26, reverted) with `scripts/make-app-icons.py`. Always show the owner icon previews before uploading/publishing. Building Android needs the Android Studio JDK (`JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"`); system Java 26 breaks Gradle. The Play listing icon is a separate upload (`release/google-play/icon-512.png`).
- Keep standard R8 minification and resource shrinking. Do not enable `android.r8.optimizedResourceShrinking`: it removed Cordova's `res/xml/config.xml` and caused Android to open to a blank WebView (fixed in 1.0.24).

- Home behaviours added 2026-11-23: the round ▶/⏸ on a Home card — ⏸ stops the sound and stays on Home, ▶ (like the rest of
  the card) opens the skin without starting sound (`HomeSkinScene.togglePosterPlayback`). The "Now playing" pill shows the playing
  skin's card art (`--now-playing-art`, absolute URL because the var is used in `home-pause.css`). Sound skins switch tracks with a
  horizontal swipe (`TrackSwipeHandler`, ignores 32px edges for the system back gesture). "Click →" hint beside the Home button
  (`ClickHint`, SVG in `.home-click-hint`): drawn each time Home appears, hidden after the first press until next launch.
- Sleep timer wheels: while scrolling only `paintWheel` repaints (no programmatic scrolling, so momentum stays smooth); the value
  commits 140 ms after scrolling stops. "Clear timer" also resets the selection to 15 min when no timer runs.
- Web preview with every Premium feature: open `http://localhost:<port>/?web-preview=1` (stored in localStorage; `=0` turns it off).
  Only on localhost and never in native builds.

## Conventions that are easy to miss

- **Loudness of new loops.** Match the skin's recommended sound by *effective* loudness = file LUFS + 20*log10(profile
  `gain`) (Rain/Ocean ≈ -20.5, Pink ≈ -18.75, Infrared ≈ -18.0). If peaks would pass -3 dBFS, raise `gain` (max 1.0) first, then a
  fast look-ahead limiter (sparse rain drops: up to 10-12 dB is inaudible; waves: at most 6-9 dB). Encode AAC 32 kHz stereo 80k.
  Existing pre-2026-10-21 loops range from -10 to -28 LUFS and were not touched.
- **Loop points.** Every continuous sound profile in `index.html` has `loopStart`, `loopEndTrim`
  and `loopCrossfade` (seconds). They were chosen by `scripts/loop-points.py`
  (input `scripts/loop-profiles.json`). Re-run it for any new or re-encoded loop file instead of
  guessing numbers. All three players (Android, iOS, web) use the same seam model: the tail
  `[end − crossfade, end]` fades out (cos) over the head `[start, start + crossfade]` fading in (sin).
- **Noise backdrops.** `assets/noise-backdrops/<sound-id>.webp` (portrait 9:16) and
  `<sound-id>-landscape.webp` (16:9). `NoiseBackdropScene.orientArtworkUrl()` picks the landscape
  file when `(orientation: landscape)` matches and re-syncs on rotation. Adding a backdrop means
  adding both files and one line in `NoiseBackdropScene.fallbackArtwork`.
  Provenance and prompts: `docs/noise-backdrop-prompts.json` (AI-generated in Google Flow).
  Flow must be used from the **oktober15sm** Google account (check the avatar first); the 2026-10-21 batch went to
  melnyklabs by mistake and stays there (project "Нові звуки 2026-10-21"). Owner hearts the chosen variant in Flow.
- **Image rights.** Do not add images taken from Pinterest or other sites without a licence that
  allows commercial use. App artwork is AI-generated by the owner; sounds come from Pixabay.
- **Skin switching.** Opening a skin paints it beneath Home for three frames
  (`body.skin-prepaint`) before Home hides, so the photo is rasterized and the gradient under it
  never flashes. Keep that when touching `HomeSkinScene.openPoster`.
- **Home wooden button.** The button is part of the Home photo; `.home-feature` is a transparent hit area over it and
  `.home-feature-disc` is a clipped copy of the same photo that sinks on press (`assets/home-pause.css`). Opening the
  Click skin from it uses `HomeSkinScene.openPoster('click', { dissolve: true })` (promo-style dissolve). If the Home
  photo is replaced, re-measure the disc centre/radius in that CSS.
- **Themes.** 9 themes for the Click skin (`THEMES`); Classic and Night are free. Chocolate draws its button from
  `assets/themes/chocolate-button.webp` (a crop of the night Home photo) and sinks only the disc on press, like Home.
  Wood (Premium, 2026-11-23) does the same with `assets/themes/wood-button.webp` (same crop box from the day photo) on a
  generated light wood-grain background `assets/themes/wood-bg.webp`; its pressed gap/shadow use the light day-Home values
  (dark brown reads as dirt) and it has no smoke halo on press (`createThemeSmoke` skips `wood`).
  `scripts/release-check.js` checks the theme count, so update it when adding a theme.
- Debug builds install as `com.antistress.relaxbutton.debug` beside the Play build
  (`./gradlew assembleDebug`), so device QA keeps the tester's data.
- Signing (`android/keystore.properties`) and `android/local.properties` are local only — never commit.
- Promo video (Reels/TikTok/Shorts) is a separate Remotion project, not in this repo:
  `~/Desktop/Button/tmp/promo-remotion/` (spec in its `DESIGN.md`, render with `render-all.sh`).
  Timing is written in music beats in `src/timeline.ts`; change beats there, never raw frame numbers.
- Production actions in Play Console (sending for review, promoting to production) are done by the owner.
