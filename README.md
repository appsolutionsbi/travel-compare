# TravelCompare — Frontend prototype

A local Streamlit prototype for comparing US flight, driving, and train options.
All pricing, mileage, travel durations and extras are **synthetic**. The map's
dashed line is illustrative, not an actual route. No transportation APIs,
database or credentials are connected.

## Run locally

Open this folder in your editor and its integrated terminal.

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Validate the prototype

```bash
python -m unittest discover -s tests -v
```

Try Chicago to New York for two travelers, then change traveler count, MPG
and trip type. The form recalculates totals; round-trip doubles the mock
per-leg costs and durations. Dates are validated but do not affect mock fares.
The map uses public OpenStreetMap tiles and requires a network connection
for map imagery.

## Structure

- `app.py`: Streamlit form, result cards, tables, charts, and map.
- `mock_data.py`: Trip input model and synthetic comparison provider.
- `requirements.txt`: Local application dependencies.
- `tests/`: Unit tests for calculations and validation.

Later, replace the mock provider with real data and API integrations. This
prototype does not claim to produce real travel prices or availability.
