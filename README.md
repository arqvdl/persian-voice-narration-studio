# Persian Voice Narration Studio

A fully local, open-source Persian text-to-speech narration pipeline — an ElevenLabs alternative that runs on CPU with **VoiceStudio** (OmniVoice model) and needs no cloud API and no subscription.

## What it produced
A complete narration of Saadi's ghazal «به جهان خرم از آنم» — couplet-by-couplet generation, stitched and mixed with a synthesized santur-style music bed (D Shur scale, generated note-by-note in `music.py` — no samples, no loops).

## How it works
1. `gen_rest.py` — splits the poem into couplets and calls the local VoiceStudio REST API (`/v1/audio/speech`, OmniVoice, cross-lingual voice) one couplet at a time, with resume-on-existing-file logic for the slow CPU generation (~35–70x real time)
2. Parts are concatenated with silence handling into a single narration track
3. `music.py` — synthesizes a light plucked-string bed (NumPy): slow arpeggios in D Shur + soft pad + feedback-delay reverb, 150 s stereo WAV
4. Narration and bed are mixed into the final MP3

## Why it matters
Persian is underserved by commercial TTS. This stack proves a zero-cost, offline, 646-language narration studio is practical today — the narration engine behind my Persian educational content.

## Tech
Python · VoiceStudio (OmniVoice, k2-fsa) · REST API · NumPy audio synthesis
