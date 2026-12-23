# Nik Masoo — website redesign package

This package contains a bilingual, responsive redesign for the public-facing Nik Masoo website.

## Files

- `index.html` — English home page.
- `fa/index.html` — separate Persian (RTL) home page.
- `index_2.html` — redirects the former Persian entry point to `/fa/`.
- `style.css` — shared visual system and responsive layout.
- `albums.js` — 16 Nik Masoo Bandcamp releases, their official cover-art CDN URLs, release links, Bandcamp album IDs, and bilingual descriptions.
- `site.js` — release grid, filters, Bandcamp embed toggles, navigation.
- `app.js` — full-length Eight Short Stories playback (no 30-second cutoff).
- `story.html` — separate reader page for each story, with bilingual interface.

## Existing files to keep in the repository

Keep these existing files and folders unchanged when applying this package:

- `logo.jpg`
- `stories.js`
- `audio/story-01.mp3` through `audio/story-08.mp3`
- the original Python engine and its support files

The revised website references the existing logo, story data, and complete story MP3s by their root paths.

## Apply to the repository

Copy the package contents into the repository root, allowing `index.html`, `style.css`, `app.js`, and `index_2.html` to be replaced; add `albums.js`, `site.js`, and `story.html`; add the `fa/` folder. Do not delete the Python engine or story audio assets.

## Music services

- Spotify artist page: `https://open.spotify.com/artist/6lg3j3cDzhho8pwHScwI3D`
- TIDAL artist page: `https://tidal.com/artist/47734200/u`
- Apple Music artist page: `https://music.apple.com/us/artist/nik-masoo/1745931080`
- Bandcamp: `https://nikmasoo.bandcamp.com/`
- Instagram: `https://www.instagram.com/nikmasoo/`
- Contact: `mailto:Masoonik@gmail.com`

The site includes the Spotify artist embed and Apple Music artist embed, plus Bandcamp album-player embeds on every release card. TIDAL is linked using the verified artist profile URL. TIDAL's official embed documentation specifies content-level embeds for tracks, albums, videos, and playlists; the artist profile URL alone is not an album embed identifier. To add TIDAL players per album, add the corresponding TIDAL album URLs/IDs to the album data after verification.

## 30-second album previews

The Spotify embedded sampler is configured to pause each selected track at 30 seconds through Spotify's official IFrame API. The per-album Bandcamp embeds remain native Bandcamp players, whose preview behavior and lengths are controlled by Bandcamp; they are not represented as fixed 30-second clips. Exact 30-second previews inside each of the 16 album cards require individual Spotify/TIDAL album or track identifiers, or actual 30-second preview audio files. The current repository provides full-length MP3s for the eight stories, not album preview files. The story player remains full-length and is not subject to any 30-second cap.

## Album artwork

The release grid displays cover images from the official Bandcamp CDN URLs already used in the Ehsan Saboohi website source. They appear directly on the site; this package references the original hosted art rather than copying the binary images into the repository. For a fully local mirror, download the artwork files into `covers/` and update `albums.js` image paths.

## TIDAL / Spotify embed identifiers

The provided Spotify and TIDAL artist profile links are included exactly as official artist destinations. Spotify's artist embed and Apple Music's artist embed are included. Album-specific Spotify/TIDAL embeds are not fabricated where exact album IDs were not confirmed.
