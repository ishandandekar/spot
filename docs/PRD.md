# 📄 **Product Requirements Document (PRD) — SPOT (v1)**

## 🚀 **Product Summary**

**Product Name:** SPOT (Solar & Power Optimization Thingy)
**Goal:** Given a *target country or region*, identify and rank the *most suitable geographic locations* for renewable energy installations (solar and wind), with reasoning and visualization.

**Industry:** Renewable Energy · Climate Tech · Geospatial Decision Support

---

## 🎯 **Objectives (v1)**

1. Collect core geospatial datasets for solar and wind resources.
2. Derive spatial features relevant for renewable energy suitability.
3. Produce a *ranked list* of candidate sites within a country.
4. Provide explainability for why sites are highly ranked.
5. Deliver supporting visuals (maps + data exports).

---

## 📦 **Datasets & Schemas**

### 1) **Global Solar Atlas — Solar Resource Data**

**Source:** Global Solar Atlas (World Bank & Solargis) ([World Bank Data Catalog][1])

**Type:** Raster GIS data (GeoTIFF / AAIGRID)

**Covered Parameters:**

| Variable                                                                                                    | Description                                                |
| ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| **GHI**                                                                                                     | Global horizontal irradiation (kWh/m²) — long-term average |
| **DNI**                                                                                                     | Direct normal irradiation (kWh/m²)                         |
| **DIF**                                                                                                     | Diffuse horizontal irradiation (kWh/m²)                    |
| **GTI**                                                                                                     | Global irradiation on optimally tilted surface             |
| **PVOUT**                                                                                                   | Photovoltaic power potential (kWh/kWp)                     |
| **OPTA**                                                                                                    | Optimal tilt angle for PV (degrees)                        |
| **TEMP**                                                                                                    | Air temperature at 2 m (°C)                                |
| **ELE**                                                                                                     | Terrain elevation                                          |
| 📍 *Raster resolution:* ~250 m for GHI/DNI/DIF/GTI; 1–4 km for PVOUT & OPTA. ([World Bank Data Catalog][1]) |                                                            |

**Usage:** Core inputs for solar potential scoring.

---

### 2) **Global Wind Atlas — Wind Resource Data**

**Source:** Global Wind Atlas (DTU & ESMAP / World Bank) ([globalwindatlas.info][2])

**Type:** Raster GIS data (downloadable) and web app

**Typical Variables:**

| Variable                                                                                          | Description                                  |
| ------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| **wind-speed**                                                                                    | Mean wind speed (m/s) at multiple heights    |
| **power-density**                                                                                 | Wind power density (W/m²)                    |
| **air-density**                                                                                   | Air density for modeling                     |
| **capacity-factor**                                                                               | Estimated energy yield for standard turbines |
| **terrain-index (RIX)**                                                                           | Ruggedness / terrain complexity              |
| 📍 Data at multiple hub heights (e.g., 10, 50, 100, 150, 200 m). ([gee-community-catalog.org][3]) |                                              |

**Usage:** Core inputs for wind potential scoring.

**Note for v1:** Wind data requires manual download via Global Wind Atlas website. Automated scraping deferred to v2. Place files in `data/raw/wind/`.

---

### 3) **Population Density & Urban Areas (v1 Addition)**

**Source:** World Bank Open Data / GPWv4 (NASA SEDAC)

**Data Type:** Raster (population density)

**Key Attributes:**
- Population density (people/km²)
- Urban/rural classification

**Usage:** Exclusion zones (avoid high-density urban areas for installations). Lightweight alternative to WDPA for v1.

---

### 4) **Infrastructure Data**

**Source:** World Bank Open Data (population density, electrification metrics) ([World Bank Open Data][5])
Additional infrastructure (transmission/grid) from vector sources such as OpenStreetMap.

**Data Types:**

* Population density: raster or tabular.
* Grid lines & substations: vector polylines & points.

**Usage:** Feature derivation (e.g., *distance to grid*).

---

## 🛠️ **Technical Pipeline (v1)**

Below is the **ordered pipeline** from data ingestion through output.

### 📌 **Phase 1 — Data Ingestion**

**1.1 Solar Raster Downloads**

* Download GHI, DNI, DIF, GTI, PVOUT, OPTA, TEMP, ELE rasters from Global Solar Atlas. ([World Bank Data Catalog][1])

**1.2 Wind Raster Downloads**

* **MANUAL:** Download wind speed, power density, capacity factor rasters at 100m hub height from Global Wind Atlas website. [Download Instructions](data/wind_download_guide.md)
* Place downloaded files in `data/raw/wind/`

**1.3 Population & Infrastructure**

* Import country population density grids (e.g., from World Bank / GPW) and vector grid infrastructure data (OpenStreetMap).

---

### 📌 **Phase 2 — Preprocessing & Harmonization**

**2.1 Coordinate Standardization**

* Reproject all layers to a common CRS (e.g., EPSG:4326).

**2.2 Spatial Clipping**

* Clip to the target region (Morocco: -13° to -1°W, 28° to 36°N).

**2.3 Raster Alignment**

* Align rasters to a consistent grid resolution (0.05° / ~5km for v1).

**2.4 Feature Extraction**

* From rasters: sample values at grid cells.
* From vectors: calculate *distance to closest grid line* per cell.
* Compute *urban exclusion flag* (1 if high population density > 1000 people/km², 0 otherwise).

---

### 📌 **Phase 3 — Feature Engineering**

Build a *feature table* where each row is a geographic grid cell with columns such as:

| Column                 | Source                              |
| ---------------------- | ----------------------------------- |
| lat, lon               | Grid position                       |
| GHI, DNI, DIF, GTI     | Solar rasters                       |
| PVOUT, OPTA, TEMP, ELE | Solar rasters                       |
| wind-speed@100m        | Wind rasters (manual download)      |
| power-density@100m     | Wind rasters (manual download)      |
| pop-density            | Population data                     |
| dist-to-grid           | Derived from infrastructure vectors |
| urban-flag             | Derived from population density     |

---

### 📌 **Phase 4 — Scoring & Ranking**

**Solar Score:** Weighted combination of solar variables, penalizing exclusion zones and distance to grid.

**Wind Score:** Weighted combination of wind metrics, with similar penalties.

**Combined Score:** Final suitability ranking with explainability (feature contributions).

---

### 📌 **Phase 5 — Outputs**

**5.1 Ranked List**

* CSV / Parquet of top *N* cells with scores.

**5.2 Geospatial Output**

* GeoJSON / shapefiles for high-scoring clusters (candidate zones).

**5.3 Visual Maps**

* Heatmaps via GIS tools or dashboards (e.g., QGIS, Kepler.gl).

---

## 📊 **Success Criteria (v1)**

* All core GIS datasets ingested successfully.
* Feature table matches designed schema.
* Suitability ranking is reproducible and interpretable.
* Maps & CSVs generated for sample input countries.
* Public documentation of sources & methods.

---

## 📅 **Deliverables (v1)**

| Deliverable                      | Description                                         |
| -------------------------------- | --------------------------------------------------- |
| **Data ingestion scripts**       | Python/CLI scripts to download & preprocess rasters |
| **Feature engineering pipeline** | Extract & align variables for modeling              |
| **Scoring engine**               | Heuristic scoring function with weights             |
| **Ranking & outputs**            | Exports + maps                                      |
| **Documentation**                | README + schema docs                                |

---

## 🔄 **Changes from Original PRD**

### What's Different in v1:

1. **Geographic Scope:** Limited to Morocco region (-13° to -1°W, 28° to 36°N) for faster iteration
2. **Resolution:** Harmonized to 0.05° (~5km) instead of native high resolution
3. **Wind Data:** Manual download instead of automated (automated deferred to v2)
4. **Protected Areas:** Removed WDPA dependency
5. **Urban Exclusion:** Added population density filter as lightweight alternative (excludes areas > 1000 people/km²)

---

## 📈 **Planned Enhancements (Version 2)**

### ✨ **v2 Features**

1. **Learning-to-Rank Model**

   * Use historical deployments to train ML models instead of heuristic weights.

2. **Dynamic Constraints**

   * Allow user inputs (e.g., protected area tolerance, cost budgets, grid expansion scenarios).

3. **Temporal Resource Modeling**

   * Add seasonal variation analysis (e.g., monthly PV output).

4. **Economic Layer**

   * Include cost estimates (land, transmission, infrastructure).

5. **Interactive UI / Dashboard**

   * Web interface for non-technical users.

6. **Hybrid Solutions**

   * Joint solar + wind optimization, storage forecasts.

7. **Automated Wind Downloads**

   * Implement Global Wind Atlas scraping or API integration.

8. **Protected Areas (WDPA)**

   * Re-add WDPA integration with proper API token management.

---

## 📌 **Assumptions & Risks**

| Assumption                                                        | Risk                                       |
| ----------------------------------------------------------------- | ------------------------------------------ |
| All GIS layers are accessible via download                        | Some may require registration or API keys  |
| Raster alignment at high resolution is feasible on local machines | Compute / storage constraints              |
| Heuristic scoring suffices for initial suitability                | May lack precision without supervised data |

---

If you want, I can also provide a **GitHub-ready README + folder structure**, or **Python templates** for data ingestion & feature extraction to get you started with code.

[1]: https://datacatalog.worldbank.org/search/dataset/0038645/world-global-horizontal-irradiation-ghi-gis-data-global-solar-atlas?utm_source=chatgpt.com "Global Horizontal Irradiation (GHI) GIS Data ..."
[2]: https://globalwindatlas.info/?utm_source=chatgpt.com "Global Wind Atlas"
[3]: https://gee-community-catalog.org/projects/gwa/?utm_source=chatgpt.com "Global Wind Atlas Datasets"
[4]: https://en.wikipedia.org/wiki/World_Database_on_Protected_Areas?utm_source=chatgpt.com "World Database on Protected Areas"
[5]: https://data.worldbank.org/?utm_source=chatgpt.com "World Bank Open Data | Data"
[6]: https://globalwindatlas.info/download/gis-files?utm_source=chatgpt.com "GIS files & API access"
