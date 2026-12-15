# CareerForge

Organize job applications without losing track of interviews and follow-up notes.

## Overview and existing setup

Local job application tracker with pipeline stages, notes, search and export.

## Run locally
Serve the repository with a static HTTP server, or open index.html for basic functionality. 

## Deploy on Vercel
Import this repository, select Other as the framework preset, leave build and install commands empty, and serve the repository root. No dependencies or environment variables are required.

## Scope
Browser-only prototype. No server, account system, shared database or cloud synchronization. Browser end-to-end tests and live deployment have not been performed.

## Technology stack

HTML, CSS, JavaScript and localStorage.

## System architecture

```mermaid
flowchart TD
    N0["Application form"] --> N1
    N1["Pipeline stage state"] --> N2
    N2["Saved / Applied / Interview / Offer / Rejected"] --> N3
    N3["Browser storage"] --> N4
    N4["Search and JSON export"]
```

## Application workflow

```mermaid
flowchart LR
    N0["Record a job opportunity"] --> N1
    N1["Move to Applied when submitted"] --> N2
    N2["Update Interview or final decision"] --> N3
    N3["Store notes"] --> N4
    N4["Search or export pipeline"]
```

## How to use

1. Record a job opportunity.
2. Move to Applied when submitted.
3. Update Interview or final decision.
4. Store notes.
5. Search or export pipeline.

## Project structure

```text
careerforge/
├── README.md
└── index.html
```

## Suggested verification checklist

- [ ] Create a sample application.
- [ ] Test switching through stages.
- [ ] Refresh and check persistence.
- [ ] Export records.

This is a reproducible checklist for local verification; the documentation update does not claim that these tests were executed.

## Repository and portfolio

[Source code](https://github.com/Harsh496-rajput/careerforge) · [Harsh Raj portfolio](https://www.harshrajportfolio.in/)
