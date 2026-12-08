# Goodreads

**Keeps a copy of your Goodreads library in sync, folds in your Audible listening, and keeps exactly five books in progress.**

## Why I use it

I read in print and listen on Audible, and only one of those reaches Goodreads by itself. This skill keeps one complete record of what I've read, so "have I read this?" or "what did I finish last month?" has a real answer. I keep five slots going at once, each a different kind of book, and it suggests what fills a slot when one opens.

Goodreads has no public API, so the skill reads your profile page directly and uses your signed-in browser for shelf details. It only changes your shelves after you confirm the exact list.

## Ask it

- "Refresh my library"
- "Have I read *Atomic Habits*?"
- "What should I read next?" / "What's in my five slots?"
- "Sync my Audible library"
- "Add this book to my want-to-read"

## What you get

- A cached library in your YouSpot: every book, shelf, rating and date read
- Audible titles matched to Goodreads books
- Slot recommendations drawn from your to-read pile and your reading plan
- One `Book:` note per book read or in progress, which the monthly review uses
- A reading shelf dashboard

## What it needs

- YouSpot
- An agent that can drive your web browser, signed in to Goodreads and Audible (for shelf details and changes)
- Web fetch, for your public Goodreads profile

## Make it yours

Your `profile` record holds your Goodreads profile URL and user ID, what each of the five slots is for, and any reading plan. Ask your agent to "set up goodreads for me", then "refresh my library". The first refresh is a full one and takes longest.
