# Optional music file

Drop an audio file (e.g. `piano.mp3`) in this folder and set `"file": "piano.mp3"`
in `manifest.json` to replace the built-in original Web Audio piano with your own track:

```json
{
  "file": "piano.mp3"
}
```

When `"file"` is `null`, the procedurally generated original piano piece plays
immediately with zero network 404 requests on static hosts (GitHub Pages & Vercel).
