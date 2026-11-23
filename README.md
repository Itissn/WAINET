# WAINET

Turn community coastal observations into structured, traceable records that an operator can review for monitoring follow-up.

## Why observation needs a review workflow

A coastal photo and a short comment can flag a concern, but they may lack a trustworthy date or location, repeat another image, or leave the evidence open to interpretation. A photograph alone cannot establish water safety. Collecting more posts does not by itself create a dependable monitoring dataset.

WAINET's objective is to **help an operator collect, check and review community observations before selecting records for follow-up or export**. Supporting monitoring prioritisation is the intended use; reductions in monitoring cost or environmental harm have not been measured.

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

![Actual WAINET synthetic demonstration](assets/coastal-demo.png)

In the 23 November 2026 review, **129 offline tests passed**. These checks exercise the software with controlled inputs; they do not measure real-model classification accuracy.

Evidence: [public demonstration](https://itissn.github.io/WAINET/), [dataset explorer](https://itissn.github.io/WAINET/demo.html), [tests](tests/), [database design](documentation/DATABASE.md) and [engineering decisions](documentation/ENGINEERING.md).

## What the demonstration does not establish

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
python build_presentation.py --out docs
```

## Repository guide

| Location | Responsibility |
|---|---|
| Root Python modules | Backend, domain logic and command entry points |
| `web/` | Working application HTML, JavaScript and CSS |
| `tests/` | Offline regression tests |
| `documentation/` | Setup, architecture, operations and learning guides |
| `docs/` | Generated GitHub Pages presentation and synthetic assets |
| `data/` | Local runtime databases and uploads; ignored by Git |

The backend modules remain together to preserve their existing import structure. `docs/` is a deployment output, so technical guides live in `documentation/`.
