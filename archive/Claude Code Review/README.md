# Claude Code Review: investment committee stress test

Start here:
- `swiggy-stress-test.html`: interactive decision dashboard (open in any browser; works offline; Print / PDF button)
- `swiggy-stress-test.md`: full memo, with the final verdict in §12
- `swiggy-validation-plan.md`: the fieldwork to run tonight
- `swiggy-economics.csv`: the editable model

Reproduce:
```bash
cd "Claude Code Review"
bash scripts/pull_instamart.sh <addressId> data/instamart-raw     # read-only Instamart pull (already done 20 Dec 2026)
python3 -I scripts/analyse_packs.py data/instamart-raw data          # identical-SKU pack ladders
python3 -I scripts/analyse_families.py data/instamart-raw data       # brand-family upper bound
python3 -I scripts/economics_model.py                                # writes swiggy-economics.csv + data/economics.json
python3 -I scripts/economics_model.py --from-csv swiggy-economics.csv  # after editing assumptions
python3 -I scripts/build.py                                          # rebuilds the HTML and memo
node scripts/test_dashboard.js                                       # checks the dashboard maths against Python and runs every control
```
`data/` contains Swiggy catalogue snapshots. Per Swiggy's terms and the competition rules, do not publish them or commit them to a public repo.
