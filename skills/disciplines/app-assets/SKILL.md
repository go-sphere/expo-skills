---
name: app-assets
description: >
  Produces and checks an Expo app's visual assets as one consistent set: app icon, Android
  adaptive and monochrome icons, splash screen, notification icon, in-app images and store
  screenshots, with a style brief, deterministic normalization and a checker for sizes and
  transparency. Use for "make an app icon", "splash screen", "adaptive icon is cut off", "icon
  rejected for alpha", "generate screenshots". Not for in-app icon libraries or SF Symbols
  (use expo-native-ui) or design tokens (use expo-design-system).
---

# App assets

Make the app's images a consistent set that meets each platform's technical rules, then prove it
with a checker and a look at the result on a device. Art direction first, generation second,
normalization third. A one-off generated icon that fails the store's rules costs a rebuild.

## When to use

- Creating or fixing the icon, adaptive icon, splash, notification icon, in-app illustrations or
  screenshots, or a batch of images that must look related.

**When not to use:** icon *components* and SF Symbols (`expo-native-ui` `references/icons.md`);
colors, spacing and fonts (`expo-design-system`).

## Workflow

1. **Inspect.** Read `app.json` or `app.config.*` (`icon`, `ios`, `android.adaptiveIcon`, the
   `expo-splash-screen` plugin entry, `web.favicon`), the `assets/` folder and the app's colors.
   Dynamic configs cannot be read by the checker; read them by hand.
2. **Write the style brief** (Pattern 1) and get the user's approval before generating a family.
   One silhouette idea, 2 to 3 colors, background rule, a "never" list. Approve a *target* icon first.
3. **Generate or collect** at a larger size than needed (2048 px source), one prompt template per
   family so the set stays related. Record each file's source and license in `assets/PROVENANCE.md`.
4. **Normalize deterministically** with a script, not by hand (Pattern 2): square canvas, exact
   pixel sizes, flattened background for the iOS icon, transparent safe-zone padding for adaptive layers.
5. **Wire into config**: `references/platform-specs.md` has the exact keys and sizes.
6. **Check:** run the checker (path relative to this skill folder):
   ```bash
   python3 scripts/check_app_assets.py .
   ```
   Exit 0: no errors. Fix each `ERROR` (the store will reject it) and each real `WARNING`.
7. **Look at it in context.** Splash and icon changes need a new native build; Expo Go does not show
   your icon or splash. Ask the user to install a development or preview build, check the home
   screen on light and dark backgrounds, the Android round and squircle masks, and the splash on
   a small and a large screen, and report.
8. **Handoff:** changed files, checker output, what needs a rebuild, and licensing notes.

## Patterns

### 1. Style brief

```text
SUBJECT:     what the mark depicts, one noun
SILHOUETTE:  readable at 48 px; no text, no thin lines
PALETTE:     2-3 hex values (reuse the app's brand tokens)
BACKGROUND:  flat color (iOS icon) | transparent (adaptive foreground, notification)
NEVER:       gradients that band, text, photos, trademarks
FAMILY:      icon, adaptive foreground, splash mark, notification glyph all derive from one master
```

### 2. Normalize with a script (macOS built-in `sips`, or ImageMagick)

```bash
# iOS/App Store icon: exactly 1024x1024 PNG, no alpha (flatten onto the brand color)
magick master.png -resize 1024x1024 -background "#0B6BFF" -alpha remove -alpha off assets/icon.png
# Adaptive foreground: 1024x1024 transparent, artwork inside the central safe zone
magick master.png -resize 680x680 -background none -gravity center -extent 1024x1024 assets/adaptive-icon.png
```

## Gotchas

- **App Store rejects a transparent icon.** The checker errors on any alpha channel in `icon`; flatten onto a solid color.
- **Do not round the corners yourself.** Both OSes mask the icon; pre-rounded corners show black or white slivers.
- **Adaptive icon cut off or tiny.** Android crops the foreground to a circle or squircle and the OS
  may zoom the layers. Keep the artwork inside the central ~66% of the canvas.
- **Splash or icon change not visible.** They are native; rebuild (development or preview build). Expo
  Go keeps its own.
- **Notification icon is a white square.** Android notification icons must be white-on-transparent
  glyphs. A colored, opaque PNG renders as a solid square.
- **Dark mode icons look wrong.** Test the splash with the `dark` variant set, and the icon on dark wallpapers.
- **Huge images in the bundle.** In-app images should be sized to use, WebP or compressed PNG; see
  `app-performance` for image loading.
- **Unlicensed generated art.** Record the tool and terms in `PROVENANCE.md`; check the store's rules for generated content.

## Resources

- Read `references/platform-specs.md` for config keys, sizes and store screenshot requirements.
- Run `python3 scripts/check_app_assets.py --help` for options.

## Related skills

- `expo-native-ui` (official): in-app images (`expo-image`), SF Symbols, media.
- `expo-design-system` (official): brand colors that the assets reuse.
- `app-store-launch`: screenshots and listing graphics for the stores.
- `app-release-prep`: confirms icon and splash are set before a production build.

## Version notes

Last verified 2026-11-29.

- Splash configuration moved from the top-level `splash` key to the `expo-splash-screen` config plugin
  in newer SDKs; use whichever the project's SDK documents. The checker reads both.
- Newer SDKs can take an iOS icon authored in Apple's Icon Composer. Check the project's SDK docs before
  switching; the checker skips non-PNG iOS icons.
- Store screenshot sizes change with new devices: verify in App Store Connect and Play Console.
