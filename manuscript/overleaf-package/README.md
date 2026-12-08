# HomeNet-AiSS — Pre-Overleaf Transfer Package

**Governance:** `PAPER-WORKFLOW-AMENDMENT-20260820-001`  
**Status:** `MANUSCRIPT_CONTENT_SCIENTIFICALLY_REVIEWED_READY_FOR_OVERLEAF_INTEGRATION`  
**Repository HEAD:** `26d964ad9dd15730e813b816a6c75f86f7a815bf`

---

## Package Contents

1. `sn-article.tex`: Complete self-contained LaTeX document assembling Sections 1 through 9, Abstract, and Bibliography wrapper.
2. `sn-bibliography.bib`: Canonical BibTeX database containing all 35 verified records (33 active DOIs, 2 verified persistent repository proceedings).
3. `fig1_system_architecture.tex`: LaTeX-native TikZ architecture diagram depicting system decomposition and the evaluated boundary.

---

## Transfer Instructions for Supervisor's Overleaf Project

The supervisor's Overleaf project remains the canonical manuscript document. When synchronizing:

1. **Document Class & Author Metadata:**
   - Preserve the existing Overleaf project's `\documentclass`, author names, affiliations, and target journal metadata.
2. **Abstract & Keywords:**
   - Replace the Overleaf `\abstract{...}` and `\keywords{...}` with the text from `sn-article.tex`.
3. **Manuscript Body Sections (Sections 1–9):**
   - Replace or merge Sections 1 through 9:
     - Section 1: Introduction (`\label{sec:introduction}`)
     - Section 2: Related Work (`\label{sec:related_work}`)
     - Section 3: Dataset and Experimental Setup (`\label{sec:dataset_setup}`)
     - Section 4: HomeNet-AiSS System Architecture and Design (`\label{sec:system_design}`)
     - Section 5: Experimental Methodology (`\label{sec:methodology}`)
     - Section 6: Experimental Results (`\label{sec:results}`)
     - Section 7: Discussion (`\label{sec:discussion}`)
     - Section 8: Limitations, Threats to Validity & Scope Boundaries (`\label{sec:limitations}`)
     - Section 9: Conclusion and Future Directions (`\label{sec:conclusion}`)
4. **Figure 1 (TikZ):**
   - Ensure `\usepackage{tikz}` and `\usetikzlibrary{positioning}` are active in the preamble, and upload `fig1_system_architecture.tex`.
5. **Bibliography:**
   - Replace `sn-bibliography.bib` in the Overleaf root directory with the updated `sn-bibliography.bib` from this package.
