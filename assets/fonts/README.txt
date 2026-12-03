Fonts of this site
==================

The pages are set in New Computer Modern, the OpenType successor of Knuth's Computer Modern, by Antonis Tsolomitis
(https://ctan.org/pkg/newcomputermodern), version 7.0.2, taken from the woff2 conversion in the npm package
web-computer-modern 1.1.0 (https://www.npmjs.com/package/web-computer-modern).

New Computer Modern is released under the GUST Font License (GUST-FONT-LICENSE.txt in this folder), which is the
LaTeX Project Public License 1.3c or later (https://www.latex-project.org/lppl.txt) with one request: that derived
fonts be renamed. The files here are modified, so they carry the new name "CM Web Subset"; the copyright notices
of the originals are kept in each file.

  cmweb-book.woff2          NewComputerModern10 Book         regular text
  cmweb-bookitalic.woff2    NewComputerModern10 Book Italic  italic text
  cmweb-bold.woff2          NewComputerModern10 Bold         headings
  cmweb-bolditalic.woff2    NewComputerModern10 Bold Italic
  cmweb-supp.woff2          characters the text fonts lack

Changes from the originals:

  * Subset to Latin, Greek, general punctuation, letterlike symbols, arrows and mathematical operators.
  * The combining dot above gets anchors on Greek letters (the originals give them only to the diaeresis), so that
    a dotted capital Psi is set correctly.
  * cmweb-supp.woff2 is new. It holds superscript and subscript figures, signs and letters (scaled from
    NewComputerModern08 Book to sit where the superior figures of the text font sit), and the prime, script I,
    north-east arrow, summation sign, "proportional to" and "almost equal" from NewCMMath Book. It also holds the
    lowercase Greek letters of the math italic alphabet of NewCMMath Book, so that a Greek letter in running text
    looks like the same letter in the equations, as in LaTeX (phi in the stroked form of TeX's \phi). style.css
    merges it into each text face with unicode-range.

build_fonts.py rebuilds all five files from the web-computer-modern package.
