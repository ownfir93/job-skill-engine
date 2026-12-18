# Job Signal Engine

A small, inspectable data pipeline adapting JHunter's ATS adapter pattern to GTM signal discovery. Job boards can expose clues about what a business is investing in; normalize those observations and rank by a transparent rubric without claiming that hiring intent guarantees buying intent.

```mermaid
flowchart LR
    A[Greenhouse] --> N[Normalize]
    B[Lever] --> N
    C[Ashby] --> N
    N --> D[Deduplicate stable IDs]
    D --> E[Score and explain]
    E --> F[Ranked JSON with evidence and source URL]
```

## Run

Python 3.10+, standard library only.

```sh
python -m unittest -v
python demo.py
```

The default run uses fictional job listings, not a private target-company list. Optional read-only fetching of a specific public board is available:

```sh
python demo.py --provider greenhouse --slug YOUR_BOARD_SLUG --company YOUR_COMPANY_LABEL
```

The example uses a deterministic keyword rubric, not JHunter's private AI scoring and resume personalization. The tests use synthetic responses for all three providers; actual provider access and schema compatibility have not been live-tested here. Stable source IDs deduplicate repeated listings from the same source; cross-provider entity resolution is out of scope. Treat a listing as evidence of a posting, not evidence of a purchase decision.


Built as part of [Josh Buchanan's GTM engineering portfolio](https://gtmjosh.com). See the [CRM AI Context Layer](https://github.com/ownfir93/northwind-sdr-workflow) for a larger end-to-end example.
