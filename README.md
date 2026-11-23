# WAINET

Turn community coastal observations into structured, traceable records that an operator can review for monitoring follow-up.

[Explore the public demo](https://itissn.github.io/WAINET/demo.html) | [Review capacity study](analysis/README.md) | [Run the local app](documentation/START_HERE.md)

## Objective

Give coastal monitoring teams a way to check a contributor's photo, date and location, inspect a model's suggested categories and record a decision before exporting an observation. A photo alone cannot establish water safety.

## From an observation to reviewable evidence

- **Capture context:** record the community, photo and optional date/location information in SQLite rather than retaining only an unstructured post.
- **Expose quality issues:** validate and normalise the image, identify exact repeated photos, and retain date/location quality flags so weak evidence is visible.
- **Use AI as an analysis step:** optional multimodal analysis suggests structured categories and uncertainty. Pending and failed analysis remain explicit states.
- **Keep approval with a reviewer:** an operator checks the evidence. Review entries are retained, and export eligibility is separate from model completion.

```text
Photo + context → validation / quality flags → stored observation
               → optional AI suggestions → human review → eligible export
```

## Demonstrated results

The local prototype implements uploads, persistence, analysis states, accounts and operator review. A separate public presentation contains **240 fictional observations** spanning duplicates, missing dates, failed analysis and review decisions. It makes the workflow inspectable without publishing private community records.

### How much review work can accumulate?

A separate 30-day simulation draws arrival cases from the fictional dataset and applies the same workload to two review capacities. In the default scenario, 112 of 133 arrivals inherit a completed analysis status and join the queue. At two reviews per day the queue ends with 53 records. At four reviews per day it ends with six. These counts depend on the chosen arrival schedule and capacity assumptions.

![Simulated review backlog for two and four reviews per day](analysis/results/review-capacity.png)

[Simulation, inputs and source CSVs](analysis/README.md) | [Database design](documentation/DATABASE.md) | [Engineering decisions](documentation/ENGINEERING.md)

The [test suite](tests/) includes 132 passing offline checks. The two browser checks also exercise the upload-to-export workflow and the read-only public presentation.

## Field validation

The public site is read-only and uses precomputed synthetic AI examples. The local backend can make real model calls when configured, but no live model calls were made in this review. Real-world utility would need field observations, expert review of classification and quality decisions, and measurement of the operator's review process. No water-safety, adoption, cost-saving or environmental-impact result is claimed.

Official observations retain their source and date; see [sources and attribution](documentation/SOURCES.md).

**Implementation:** Python · SQLite · JavaScript · Leaflet · Multimodal AI · Automated testing

## Run the local application

Python 3.10+:

```bash
python -m pip install -r requirements.txt
python server.py
```

Open `http://localhost:8000`. For optional AI analysis, follow the configuration instructions in the [setup guide](documentation/START_HERE.md); keep credentials in your local `.env`.

Run the offline checks or rebuild the public presentation:

```bash
python -m unittest discover -s tests -v
python -m demo.seed_demo
python -m demo.build_presentation --out presentation
```

## Repository guide

| Location | Responsibility |
|---|---|
| [wainet/](wainet/) | HTTP service, SQLite persistence, AI integration and human review |
| [web/](web/) | Browser UI for contributors and operators |
| [demo/](demo/) | Synthetic observation generator, read-only viewer and Pages packager |
| [analysis/](analysis/) | Reproducible synthetic review-capacity study |
| [tools/](tools/) | Account administration, backup and opt-in model checks |
| [tests/](tests/) | Offline regression and browser acceptance checks |
| [documentation/](documentation/) | Setup, engineering decisions and source attribution |
| [docs/](docs/) | Generated public site and downloadable synthetic fixtures |

Start the application with `python server.py`. Use `python -m demo.seed_demo` to generate demo data, `python -m wainet.manage --help` for operator review and export, and `python -m tools.admin_manage --help` for administrator setup. Runtime databases, uploads and credentials belong in ignored local paths.
