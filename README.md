        # clinical-trial-parser

        Structured parser for clinical trial descriptions into normalized schema

        ## Why this exists

        Clinical trial descriptions are dense unstructured text. This tool extracts disease, intervention, phase, endpoints, sample size, and inclusion criteria into a clean structured schema — enabling downstream analysis without manual curation.

        ## Features

        - Rule-based extraction of trial phases (I-IV)
- Endpoint identification (primary, secondary)
- Disease and intervention entity extraction
- Sample size and duration parsing
- JSON schema output with validation

        ## Install

        ```bash
        pip install -e ".[dev]"
        ```

        ## Quickstart

        ```bash
        python -m trial_parser --help
        python -m trial_parser.cli parse --input demo_data/trial_1.txt
        ```

        ## Demo data

        Sample data is provided in `demo_data/` for immediate testing without external dependencies.

        ## Limitations

        - Not intended for clinical use
- Uses lightweight heuristics and demo data
- Not a substitute for expert biological interpretation

        ## Roadmap

        - Add more comprehensive test datasets
- Optional LLM integration for enhanced analysis
- Performance benchmarking and optimization

        ## License

        MIT
