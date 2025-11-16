# Curenote--The (Hopefully) Best Solution to My Journaling Troubles

Curenote is my way of curing my non-private and annoying way to keep all my journal entries in one place. I've tried standard note, but the premise of losing my account if I lose my password daunting and their method of exporting requires extra steps of decryption and verification. I dislike that. I want something I can call my own that'll allow me to keep my journal entries securely in one place, and accessible only to me. I don't know how well this'll work out, but I want to make an app using Flask/python/supabase as the backend and use something like React as the front end.

## I want to create the following:
- a simple text editor with common tab elements and text editing (I really only need simple text input for journaling right now).
- a template loader
- a template exporter
- a file exporter for the following file types: `.txt`, `.md`, and `.json` for now, but hopefully `.docx` later. I believe I can get the first three up and running, especially if I tag and organize the template or writing well.

## What Needs to Wait
- A library with organizing capabilities for the files
- bulk exportation (maybe regular exporting too. We'll see)
- pgp protections
- account creation and data held through supabase
- backend entirely because I can't seem to host anything that's not GitHub without pain.

## What's done right now:
- I made a supabase account/first project.
- I made the simplest Flask framework. I'm still working through how to get it working.
- I got supabase connected to the app (or so I believe)