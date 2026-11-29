# Official B.Tech Project Report Template
### Department of Information Technology, IIEST Shibpur — v2.1

**All students must use this template.** Read `FORMAT-GUIDE.pdf` first. It explains the format, the rules and a checklist to go through before submission.

## Quick start
1. **Overleaf:** open the department's template link → *Copy Project*,
   or *New Project → Upload Project* → upload this zip.
   **Local:** `latexmk -pdf main.tex`
2. Fill in the details at the top of `main.tex`. Add one `\student{Name}{Roll No.}` line per group member.
3. Replace the placeholder text in `frontmatter/` and `chapters/`.
4. Delete `\usepackage{lipsum}` once all dummy text is gone.

## Folder layout
```
FORMAT-GUIDE.pdf      ← rules for students (source in guide/)
main.tex              ← your details + document order
iiest-it-btech.cls       ← the format (DO NOT EDIT)
frontmatter/          ← acknowledgement, certificate, abstract, abbreviations
chapters/             ← one file per chapter + appendix
figures/              ← images (iiest-logo.png included)
references.bib        ← BibTeX references
```

## Group projects
- **Cover:** each student's name with their roll number beside it, without a heading row. A single student is shown as Name / Roll lines instead.
- **Acknowledgement:** a signature block for each student, on the left. In the text, `\IWe`, `\iwe`, `\myour`, `\Myour` and `\meus` switch between singular and plural automatically.
- **Certificate:** every student is listed with their roll number, and "has" / "have" is chosen automatically.
- **Old commands:** `\authorname` and `\rollno` (from the M.Tech template) give a clear error telling you to use `\student`.

## How the format is enforced
The class records the official layout and checks it every time the document is compiled. Any of these changes is detected:
- paper size
- margins, including `\geometry` and `\newgeometry`
- body font or default font family
- font size
- line spacing

When a change is detected, every page affected gets a red **NON-STANDARD FORMAT** stamp, and the `.log` file lists exactly what was changed. Class options such as `11pt` or `letterpaper` are ignored. The PDF metadata records the template version (`iiest-it-btech.cls v2.1`), so reviewers can check it under *File → Properties*.

## For the template maintainer
- **Distribute:** upload this zip to Overleaf. Then use *Share → Turn on link sharing* and give students the **view-only** link. Each student clicks *Copy Project* to get their own copy. Alternatively, put the folder in a department GitHub repository.
- **Update:** bump the version in `iiest-it-btech.cls` (`\ProvidesClass` and `\iiestformatversion`). Update the guide in `guide/format-guide.tex` and recompile it to `FORMAT-GUIDE.pdf`.
