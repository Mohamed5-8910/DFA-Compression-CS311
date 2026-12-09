# CS311 — Fast Practical DFA Compression

Educational Python implementation of Bille, Gørtz and Pedersen (2025), *Fast Practical Compression of Deterministic Finite Automata*, SOFSEM, LNCS 15538, pp. 136–150. DOI: https://doi.org/10.1007/978-3-031-82670-2_11. Author manuscript: https://www2.compute.dtu.dk/~phbi/files/publications/2025fpcodfaC.pdf.

## Run (Python 3.10+)
No external dependencies.

```powershell
python dfa.py
python -m unittest -v
python benchmark.py
```

## Method
`DFA` stores a total transition table. `candidate_edges` constructs the complete SRG (Section 4) or the SSRG (Section 5): initial star, repeated random alphabet samples without replacement, buckets, one randomly selected other state per bucket member. `similarity` counts shared destinations for identical symbols. `maximum_tree` uses maximum-weight Kruskal; `orient_center` roots at a tree center by leaf peeling. `compress` retains only transitions different from the parent's original row, plus default links. A default link does not consume a symbol. `verify` checks every state/symbol pair, initial state and accepting states; this establishes equality for all words by induction. The original state count is unchanged.

## Scope and differences
This is a study implementation prepared with AI assistance; review, understand, modify and independently validate it before submission. No code was copied from the authors' repository (https://github.com/MaxRishoj/fcomp-dfa). Only the general dense and sparse algorithms (Sections 4–5) are implemented; bounded longest/matching-delay variants (Sections 6–7) are explained in the presentation, not implemented. Python tuple keys replace the authors' fixed hash scheme; equality checks avoid hash-collision merging. Seed 42, k=2, r=16 and an 8-symbol alphabet replace the paper's k=8, r=512 and 256-symbol alphabet. Synthetic clustered tables (50–800 states), not IDS regex datasets, are used. Median of three compression runs; transition counts include default links, not actual allocated bytes. Timings vary by machine. No claim to replicate paper timings or throughput. Full spanning trees can increase storage on very dissimilar rows; this is faithful to the general tree construction. Matching may traverse multiple default links.

## Files
- `dfa.py`: model, compression, matching, demonstration.
- `test_dfa.py`: eight tests, including exhaustive short words and complete transition equivalence.
- `benchmark.py`: reproducible synthetic experiments.
- `sample_output.txt`, `test_results.txt`, `benchmark_results.csv`, `benchmark_log.txt`: actual generated evidence.

## GitHub submission (student action)
Create an empty individual repository on GitHub. From this directory:

```powershell
git init
git add dfa.py README.md .gitignore requirements.txt
git commit -m "Implement dense and sparse DFA compression"
git add test_dfa.py benchmark.py sample_output.txt test_results.txt benchmark_results.csv benchmark_log.txt
git commit -m "Add equivalence tests and benchmark evidence"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
git tag -a v1.0 -m "CS311 project release"
git push origin v1.0
```
Use your actual repository URL. These commands are instructions, not evidence of a completed upload. Create a GitHub Release from the tag if desired. Disclose AI assistance and ensure your final work follows the instructor's individual-work policy.
