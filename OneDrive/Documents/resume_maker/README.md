# Resume Studio

A local-first Vite application for building concise, tailored, ATS-conscious resumes and exporting clean LaTeX source. The workflow follows the project notes and prior resume discussions: preserve user-provided facts, avoid invented metrics, keep an eye on length, and tailor the wording to each role.

## Run locally

Requires Node.js 20+.

```bash
npm install
npm run dev
```

Open the local URL printed by Vite. Use `npm run build` to create the production app in `dist/`.

## Workflow

1. Enter contact information, a target title, a concise summary, and skills.
2. Add experience, projects, and education. Write experience bullets as clear actions and outcomes; include numbers only when you can verify them.
3. Paste a job description under **Job match** to see terms already present and terms you may want to address accurately.
4. Review the live content checks and export a `.tex` file for compilation with a LaTeX engine.

Resume content is saved in this browser's local storage. **Export JSON** creates a portable data backup. The ATS readiness number is a transparent heuristic checklist, not a prediction from an applicant tracking system and not a promise of a 90+ score or an interview. The job-match percentage measures keyword overlap only.

## Notes

- No account, API key, or server is needed for the current editor.
- The generated LaTeX uses a simple single-column structure and escapes user text.
- The existing Python parser, storage, and rendering modules remain in the repository; the new Vite app is a standalone frontend and does not call those modules yet.
- No project Markdown beyond this README was present when the Vite interface was started. Relevant earlier resume discussions informed the factual accuracy and tailoring guidance.
