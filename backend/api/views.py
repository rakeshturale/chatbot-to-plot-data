from rest_framework.decorators import api_view
from rest_framework.response import Response
import pandas as pd
import os
from django.conf import settings

@api_view(['POST'])
def analyze_area(request):
    try:
        # Excel file path
        excel_path = os.path.join(settings.BASE_DIR, "data", "realestate.xlsx")

        # Read file
        df = pd.read_excel(excel_path, engine="openpyxl")

        # ---- CLEAN COLUMN NAMES ----
        df.columns = df.columns.str.strip().str.lower()

        # Fix column names with extra spaces
        df.columns = df.columns.str.replace("  ", " ")
        df.columns = df.columns.str.replace("\t", "")
        df.columns = df.columns.str.replace("\n", "")

        # Detect location column
        possible_location_cols = ["final location", "final_location"]

        location_col = None
        for col in possible_location_cols:
            if col in df.columns:
                location_col = col
                break

        if location_col is None:
            return Response({"error": "final location column not found"}, status=500)

        # Normalize column values
        df[location_col] = df[location_col].astype(str).str.strip().str.lower()

        # User input
        location = request.data.get("location", "").strip().lower()

        # Filter
        filtered = df[df[location_col].str.contains(location, case=False, na=False)]

        # NO DATA FOUND
        if filtered.empty:
            return Response({
                "summary": f"No data found for {location}.",
                "chart": [],
                "table": []
            })

        # -------------------------------
        # ⭐ MAKE CHART DATA ⭐
        # -------------------------------
        # find correct rate column
        rate_col = None
        for col in df.columns:
            if "flat - weighted average rate" in col:
                rate_col = col
                break

        if rate_col is None:
            return Response({"error": "Rate column not found"}, status=500)

        chart = filtered[['year', rate_col]].copy()
        chart.rename(columns={'year': 'Year', rate_col: 'Price'}, inplace=True)
        chart = chart.to_dict(orient="records")

        # -------------------------------
        # ⭐ TABLE DATA ⭐
        # -------------------------------
        table = filtered.to_dict(orient='records')

        # SUMMARY
        return Response({
            "summary": f"Found {len(filtered)} records for {location}.",
            "chart": chart,
            "table": table
        })

    except Exception as e:
        return Response({"error": str(e)}, status=500)

