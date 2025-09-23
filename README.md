<h1>Determination of Honours Classification</h1>

<p>
  Small Python utility that reads a <strong>one-page PDF</strong> of your Birkbeck module list and predicts your
  <strong>final degree percentage &amp; class</strong>.
</p>

<ul>
  <li>Works from the “Print → Save as PDF” view of <em>My Studies</em>.</li>
  <li>Uses tolerant regex parsing (no OCR) and simple rules for re-assessment rows.</li>
  <li>Calculates the final result using Birkbeck’s Common Award Scheme (CAS): for every completed Level-5/Level-6 module it applies <em>Module Weight = Credit Weighting × Level Weighting</em> (15→0.5, 30→1.0, 60→2.0; L5→0.5, L6→1.0) and returns <strong>Σ(weight × mark) / Σ(weight)</strong>.</li>
</ul>

<blockquote>
  Calculation reference: 
  <a href="https://www.bbk.ac.uk/documents/common-award-scheme-regulations-24-25.pdf" target="_blank" rel="noopener noreferrer">
    Birkbeck, University of London, Common Awards Scheme, 2024/25, pages 40-42
  </a>
</blockquote>

<hr />

<h2>How it works</h2>
<ol>
  <li>
    <strong>Input</strong>: a single-page PDF exported from <em>My Studies</em> (Portrait; if needed, set custom scale ~52% so it fits on one page).
  </li>
  <li>
    <strong>Parsing</strong>:
    <ul>
      <li>Finds module codes like <code>BUCI…</code>, <code>COIY…</code>, <code>SSCS…</code> and their credits/marks.</li>
      <li>Keeps only <strong>Level 5</strong> and <strong>Level 6</strong> rows (infers level from the code).</li>
      <li>Cleans common table noise (“AAA”, glued prefixes like <code>Aaa</code>, etc.).</li>
      <li>Hides trailing part numerals in names (I/II/III, <code>l</code>, <code>li</code>, <code>1</code>, <code>11</code>, <code>111</code>) for display only.</li>
    </ul>
  </li>
  <li>
    <strong>Missing/failed marks rule</strong>: If a numeric 40–100 mark isn’t found, or the row shows <code>F</code>, <code>Fr</code>, or <code>0</code>, the script 
    <strong>caps the module at 40</strong> (pass mark) and uses its credits.
  </li>
  <li>
  <strong>Classification</strong>: Implements Birkbeck’s Common Award Scheme. For each completed L5/L6 module:
  <em>Module Weight = Credit Weighting (15→0.5, 30→1.0, 60→2.0) × Level Weighting (L5→0.5, L6→1.0)</em>;
  <em>Weighted Module Mark = Module Weight × Mark</em>.<br/>
  Final % = <code>Σ(Weighted Module Marks) / Σ(Module Weights)</code>.<br/>
  Bands: First ≥ 70, Upper Second (2:1) ≥ 60, Lower Second (2:2) ≥ 50, Third ≥ 40.
  </li>
</ol>

<hr />

<h2>Requirements</h2>
<ul>
  <li>Python 3.10+</li>
  <li>Packages: <code>PyPDF2</code>, <code>pandas</code></li>
</ul>

<pre><code>pip install PyPDF2 pandas
</code></pre>

<p><em>No OCR required. The script reads embedded PDF text.</em></p>

<hr />

<h2>Usage</h2>

<p>Put the script and your PDF in the same folder (e.g., Desktop).</p>

<p><strong>Windows PowerShell tips</strong> (if your Desktop is under OneDrive):</p>

<pre><code>cd "$Env:USERPROFILE\OneDrive\Desktop"
# or
cd "$Env:USERPROFILE\Desktop"
</code></pre>

<p><strong>Run:</strong></p>

<pre><code>python regex_grades_analyzer.py YOUR_FILE_NAME.pdf
</code></pre>

<p><strong>Example output:</strong></p>

<pre><code>Extracted modules
                     module  level  credits  mark
        Computer Networking      5       15    75
... (more rows)

Final result
Final percentage: 60.05 %
Degree classification: Upper Second (2:1)
</code></pre>

<hr />

<h2>Preparing the PDF</h2>
<ol>
  <li>Log in → <strong>My Records</strong> → <strong>My Studies</strong>.</li>
  <li>Expand the module list.</li>
  <li><strong>Print</strong> → <strong>Save as PDF</strong>.</li>
  <li>Make sure it’s <strong>Portrait</strong>, and if the list spills to page 2, use a <strong>custom scale (~52%)</strong> so everything fits on one page.</li>
</ol>

<hr />

<h2>Troubleshooting</h2>
<ul>
  <li><strong>“file not found”</strong>: Ensure you’re in the same directory as the PDF and script.</li>
  <li><strong>No rows extracted</strong>: Re-export the PDF as a single page; avoid screenshots.</li>
  <li><strong>One module missing</strong>: Ensure all rows are expanded before printing.</li>
</ul>

<hr />

<h2>Disclaimer</h2>
<p>
  This is an unofficial helper based on Birkbeck’s published rules. Always confirm results with your department or official transcript.
</p>

<h2>License</h2>
<p><strong>License:</strong> PolyForm Noncommercial 1.0.0 (no commercial use). 
For commercial licensing, contact <a href="mailto:a_hodotovics@proton.m">a_hodotovics@proton.me</a>.</p>
