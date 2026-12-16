# Hershey font data

`futural.jhf` (Simplex Roman), `scripts.jhf` (Script Simplex) and `rowmant.jhf` (Roman Triplex)
come from https://github.com/kamalmostafa/hershey-fonts (downloaded 16 December 2026).
Only the glyph data is used, never that project's GPL library code.

The licence is in [LICENSE-hershey.txt](LICENSE-hershey.txt), the file that accompanied the
original Usenet distribution. Its use restriction allows any use, commercial or otherwise, provided:

1. These acknowledgements are distributed with the font data:
   - The Hershey Fonts were originally created by Dr. A. V. Hershey while working at the
     U. S. National Bureau of Standards.
   - The format of the Font data in this distribution was originally created by James Hurt,
     Cognition, Inc., 900 Technology Park Drive, Billerica, MA 01821.
2. The data is not converted into the format distributed by the U.S. NTIS.

How this project complies: the acknowledgements travel inside the shipped JavaScript as the
`HERSHEY_ACKNOWLEDGEMENT` string (generated into `src/text/hershey-data.ts` and referenced by the
boot code, so minification keeps it), and appear in README.md. The data is stored as the original
.jhf glyph strings, not in the NTIS format.
