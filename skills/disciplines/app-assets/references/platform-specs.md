# Platform asset specs

Contents: app.json keys · icon rules · splash · store graphics

## app.json keys

```json
{
  "expo": {
    "icon": "./assets/icon.png",
    "ios": { "icon": "./assets/icon.png" },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "monochromeImage": "./assets/adaptive-monochrome.png",
        "backgroundColor": "#0B6BFF"
      }
    },
    "web": { "favicon": "./assets/favicon.png" },
    "plugins": [
      ["expo-splash-screen", {
        "image": "./assets/splash-mark.png",
        "imageWidth": 200,
        "backgroundColor": "#FFFFFF",
        "dark": { "image": "./assets/splash-mark-dark.png", "backgroundColor": "#000000" }
      }],
      ["expo-notifications", { "icon": "./assets/notification-icon.png", "color": "#0B6BFF" }]
    ]
  }
}
```

Only use the keys the project's SDK documents (agent CLI `docs:search splash`).

## Icon rules

| Asset | Size | Format | Rules |
|-------|------|--------|-------|
| iOS / default icon | 1024 x 1024 | PNG | No alpha, no pre-rounded corners, no text that is unreadable at 48 px |
| Android adaptive foreground | 1024 x 1024 | PNG, transparent | Artwork inside the central ~66% (the safe zone) |
| Android adaptive background | color or 1024 x 1024 | hex or PNG | Prefer a flat color |
| Android monochrome | 1024 x 1024 | PNG, transparent | Single-color shape; used by themed icons on Android 13+ |
| Notification icon | 96 x 96 suggested | PNG, transparent | White glyph only; set `color` for the tint |
| Favicon | 48 x 48 or larger | PNG | Web only |

## Splash

- A small centered mark (about 200 px wide) on a flat background color reads better than a full-screen image across screen sizes.
- Provide a dark variant if the app supports dark mode.
- Hold the splash until the app is ready with `expo-splash-screen`'s prevent/hide calls (see `app-performance`).

## Store graphics (verify current sizes in each console)

- **Google Play:** 512 x 512 icon (PNG, 32-bit), 1024 x 500 feature graphic, 2 to 8 phone screenshots.
- **App Store:** screenshots for the largest required iPhone size (and iPad if the app supports it); the console scales
  down for smaller devices. Sizes change with new hardware.
- Screenshot plan: 5 or 6 images, one benefit each, real UI, a short caption in the app's language. Never show
  UI that the shipped build does not have.
