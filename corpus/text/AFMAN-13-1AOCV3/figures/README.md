# Figure transcriptions — AFMAN 13-1AOC Vol 3

Most of this manual's figures are images, so `pdftotext` gets only their captions. Each file here
is a hand transcription of one figure, made from the image embedded in the pinned PDF
(SHA-256 in `../MANIFEST.yaml`). The ingester adds each as its own segment:

- anchor `fig-<n>-transcribed`, kind `figure-transcription`, page of the figure;
- the extracted caption stays in `fig-<n>` (kind `figure`), unchanged.

A citation to `…#fig-2.4-transcribed` therefore says plainly that the text is a transcription,
not an extraction.

Rules followed:
- Every printed label, note and legend entry is copied as printed, including apparent errors
  (marked "as printed").
- Structure (boxes under boxes, arrows, lines) is reported as drawn. Nothing is inferred that
  the figure does not show; a colour or line style with no legend is described, not interpreted.
- Positions read off an axis are approximate and say so (Figure 2.4).
- Where the image is too low-resolution to be sure, the file says which parts are uncertain
  (Figures 5.2 and 9.1).

Transcribed 2026-11-29 by Claude (AI) from the figure images; not yet reviewed by a person.
