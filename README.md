# Song Trick

A magic trick: a spectator names their favorite song, and the phone is already playing it.

The page listens for the song, finds it on YouTube Music and plays it from 1:00. The magician presses Start once, then only raises the volume.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

Open http://localhost:8790 in Chrome. Phones need an https address for the microphone:

```powershell
cloudflared tunnel --url http://localhost:8790
```

## Put it online

Import this repository at https://vercel.com/new and click Deploy. No settings are needed. Every push to `main` updates the site.

## Perform it

1. Turn the volume all the way down.
2. Press Start and allow the microphone. The screen goes black.
3. Say "say it out loud". The next thing it hears is the song. A title with its artist also works without the cue.
4. Wait about 5 seconds, then raise the volume.

The dot in the bottom left corner is blue after the cue, yellow while finding the song, and red if something failed. Refresh the page to reset.

## Status

Works in Chrome on a PC. iPhone support is not done yet.