# Parking Vision

## Run the live dashboard

From this directory, start the detector in one terminal:

```bash
python3 detect_spaces.py
```

Then start the API and frontend in another:

```bash
uvicorn api:app --reload
```

Open http://127.0.0.1:8000. The dashboard polls `/status` every two seconds and animates each parking space when its status changes.

The API documentation remains available at http://127.0.0.1:8000/docs.
