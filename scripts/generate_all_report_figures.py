import os
import sys
from pathlib import Path
import matplotlib
os.environ['MPLCONFIGDIR'] = str(Path('reports/docx_figures').resolve())
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
import geopandas as gpd

out_dir = Path("reports/docx_figures")
out_dir.mkdir(parents=True, exist_ok=True)

# Helper function to style diagram boxes
def draw_rounded_box(ax, x, y, w, h, title, subtitle="", bg="#f8fafc", edge="#64748b", text_color="#1e293b", lw=1.5, fontsize=10):
    box = patches.FancyBboxPatch((x, y), w, h,
                                 boxstyle="round,pad=0.02,rounding_size=0.03",
                                 facecolor=bg, edgecolor=edge, linewidth=lw)
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w/2, y + h*0.62, title, ha='center', va='center', fontsize=fontsize, fontweight='bold', color=text_color)
        ax.text(x + w/2, y + h*0.28, subtitle, ha='center', va='center', fontsize=fontsize*0.82, color='#475569')
    else:
        ax.text(x + w/2, y + h/2, title, ha='center', va='center', fontsize=fontsize, fontweight='bold', color=text_color)

def draw_arrow(ax, x1, y1, x2, y2, color="#64748b", lw=1.8):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=14))

# 1. Figure 1: Layered System Architecture
def make_fig1():
    fig, ax = plt.subplots(figsize=(10, 8.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.axis('off')
    
    ax.text(5, 10.5, "JalDrishti-AI Ten-Layer Modular System Architecture", ha='center', va='center', fontsize=14, fontweight='bold', color="#0f172a")
    ax.text(5, 10.15, "Standardized flow of geospatial intelligence from raw Earth observation to decision workbench", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    layers = [
        ("Layer 1: Data Acquisition", "HydroATLAS, CHIRPS, ESA WorldCover, SoilGrids, DEM, CGWB/GSDA Wells, Census Villages", "#e0f2fe", "#0284c7"),
        ("Layer 2: Data Storage & Organization", "Raw/Interim/Processed directories, metadata catalog, cryptographic SHA-256 baseline ledger", "#f1f5f9", "#94a3b8"),
        ("Layer 3: Preprocessing & Cleaning", "CRS harmonization (EPSG:4326/7755), topology checks, range audits, missing data classification", "#f1f5f9", "#94a3b8"),
        ("Layer 4: Catchment Spatial Integration", "Area-weighted polygon overlay aggregating 44,468 villages onto 518 Level 8 catchments via HYBAS_ID", "#e0e7ff", "#4f46e5"),
        ("Layer 5: Exploratory Data Analysis", "Descriptive statistics, distribution skewness checks, bivariate runoff correlation matrix", "#f1f5f9", "#94a3b8"),
        ("Layer 6: Indicator Formulation", "Directionality assignment, min-max scaling, soil texture conservation (Sand+Silt+Clay=1000 g/kg)", "#f1f5f9", "#94a3b8"),
        ("Layer 7: MCDA Prioritization Engine", "Weighted-sum synthesis across 7 policy scenarios (S1-S7), AHP pairwise matrix (CR=0.042), Consensus Tier 1", "#fef3c7", "#d97706"),
        ("Layer 8: Multi-Agency Groundwater Triangulation", "6,026 wells, 10-yr decadal trends (Theil-Sen slope), 48 collocated well-pair cross-validation (rho=0.85)", "#e0f2fe", "#0284c7"),
        ("Layer 9: Decoupled Intervention Screening", "Bifurcated criteria: MAR Category A (12 basins) vs Surface Water Harvesting Category A (75 basins)", "#dcfce7", "#16a34a"),
        ("Layer 10: Decision Workbench & Field Dossiers", "Interactive Streamlit web app (4 synchronized views) & 87 automated preliminary DPR screening dossiers", "#fae8ff", "#9333ea"),
    ]
    
    y = 9.2
    for i, (title, sub, bg, edge) in enumerate(layers):
        draw_rounded_box(ax, 0.5, y, 9.0, 0.65, title, sub, bg=bg, edge=edge, text_color="#0f172a", fontsize=10)
        if i < len(layers) - 1:
            draw_arrow(ax, 5.0, y, 5.0, y - 0.28, color="#64748b")
        y -= 0.95
        
    plt.tight_layout()
    plt.savefig(out_dir / "fig01_layered_system_architecture.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 1 generated.")

# 2. Figure 2: Extension Workflow
def make_fig2():
    fig, ax = plt.subplots(figsize=(11, 4.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5.5, 4.6, "State-by-State Progressive Expansion Protocol", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5.5, 4.25, "Eight-stage standardized pipeline for scaling JalDrishti-AI across all 28 Indian States and 8 UTs", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    steps = [
        ("1. Basin Delineation", "HydroATLAS L8\nHYBAS_ID assignment", 0.5, 2.5),
        ("2. Multi-Source Ingestion", "Rainfall, Soil, DEM,\nWorldCover, Village data", 3.1, 2.5),
        ("3. CRS Harmonization", "Project to EPSG:4326\n& local UTM / State plane", 5.7, 2.5),
        ("4. Area-Weighted Overlay", "Intersect villages onto\nhydrological catchments", 8.3, 2.5),
        ("8. Platform Deployment", "National dashboard &\nDPR screening sheets", 8.3, 0.5),
        ("7. Consensus Scoring", "7 MCDA policy scenarios\n& stability tiering", 5.7, 0.5),
        ("6. Evidence Triangulation", "CGWB/State monitoring\nwells & trend calculation", 3.1, 0.5),
        ("5. Indicator Normalization", "Mass-balance checks\n& min-max directional scaling", 0.5, 0.5)
    ]
    
    for title, sub, x, y in steps:
        draw_rounded_box(ax, x, y, 2.2, 1.15, title, sub, bg="#f8fafc", edge="#0284c7", fontsize=9)
        
    draw_arrow(ax, 2.7, 3.07, 3.1, 3.07)
    draw_arrow(ax, 5.3, 3.07, 5.7, 3.07)
    draw_arrow(ax, 7.9, 3.07, 8.3, 3.07)
    draw_arrow(ax, 9.4, 2.5, 9.4, 1.65)
    draw_arrow(ax, 8.3, 1.07, 7.9, 1.07)
    draw_arrow(ax, 5.7, 1.07, 5.3, 1.07)
    draw_arrow(ax, 3.1, 1.07, 2.7, 1.07)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig02_state_expansion_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 2 generated.")

# 3. Figure 3: Illustrative Landscape Mosaic
def make_fig3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5), dpi=300)
    
    np.random.seed(42)
    img1 = np.zeros((200, 250, 3))
    img1[:, :, 1] = 0.45 + 0.15 * np.random.rand(200, 250)
    img1[:, :, 0] = 0.25 + 0.10 * np.random.rand(200, 250)
    img1[:, :, 2] = 0.20 + 0.05 * np.random.rand(200, 250)
    y, x = np.ogrid[:200, :250]
    res_mask = ((x - 80)**2 / 40**2 + (y - 70)**2 / 20**2 < 1) | \
               ((x - 120)**2 / 30**2 + (y - 85)**2 / 15**2 < 1)
    img1[res_mask] = [0.1, 0.25, 0.55]
    
    img2 = np.zeros((200, 250, 3))
    img2[:, :, 0] = 0.65 + 0.10 * np.random.rand(200, 250)
    img2[:, :, 1] = 0.50 + 0.10 * np.random.rand(200, 250)
    img2[:, :, 2] = 0.35 + 0.08 * np.random.rand(200, 250)
    for i in range(5):
        xs = np.linspace(20, 230, 200).astype(int)
        ys = np.clip((np.sin(xs/25 + i)*20 + 35*i + 20).astype(int), 0, 199)
        img2[ys, xs] = [0.35, 0.45, 0.25]
        
    ax1.imshow(img1)
    ax1.set_title("Western High-Precipitation Zone\n(High runoff yield, surface storage potential)", fontsize=10, fontweight='bold', color="#0f172a")
    ax1.axis('off')
    
    ax2.imshow(img2)
    ax2.set_title("Rain-Shadow Deccan Plateau Arid Zone\n(Low rainfall, intensive extraction, soil moisture deficit)", fontsize=10, fontweight='bold', color="#0f172a")
    ax2.axis('off')
    
    plt.suptitle("Conceptual Landscape Contrast: Agro-Hydrological Heterogeneity in Maharashtra", fontsize=12, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(out_dir / "fig03_landscape_mosaic.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 3 generated.")

# 4. Figure 4: Geospatial Input Layers Stack
def make_fig4():
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')
    
    ax.text(5, 5.6, "Complementary Multi-Source Geospatial Input Layers", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 5.25, "Five distinct geospatial tiers capturing the physical and observational dimensions of each watershed", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    tiers = [
        ("Satellite Imagery", "Sentinel-2 / Landsat / Dynamic World", "Land-cover classification, vegetation density, surface water bodies", "#e0e7ff", "#4338ca"),
        ("Climate Surfaces", "CHIRPS 0.05 deg Gridded Rainfall (2001-2025)", "Baseline precipitation, monsoon variability, drought frequency", "#e0f2fe", "#0369a1"),
        ("Terrain Elevation Models", "SRTM / HydroSHEDS DEM", "Elevation gradients, surface slope, stream network routing", "#f1f5f9", "#475569"),
        ("Soil & Hydrological Descriptors", "ISRIC SoilGrids & HydroATLAS v1.0", "Sand/Clay/Silt content, bulk density, upstream catchment area", "#fef3c7", "#b45309"),
        ("Groundwater Observations", "CGWB & GSDA In-Situ Piezometer Network", "6,026 monitored wells, 10-year decadal depth trends (m/yr)", "#dcfce7", "#15803d")
    ]
    
    y = 4.4
    for tier, src, desc, bg, edge in tiers:
        draw_rounded_box(ax, 0.5, y, 2.5, 0.65, tier, bg=bg, edge=edge, text_color=edge, fontsize=9.5)
        draw_rounded_box(ax, 3.2, y, 2.8, 0.65, src, bg="#ffffff", edge="#94a3b8", fontsize=8.5)
        draw_rounded_box(ax, 6.2, y, 3.3, 0.65, desc, bg="#ffffff", edge="#94a3b8", fontsize=8.2)
        if y > 1.2:
            draw_arrow(ax, 1.75, y, 1.75, y - 0.25, color=edge)
        y -= 0.88
        
    plt.tight_layout()
    plt.savefig(out_dir / "fig04_geospatial_layers_stack.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 4 generated.")

# 5. Figure 5: Preprocessing & QC Workflow
def make_fig5():
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5, 4.6, "Data Preprocessing and Quality-Control Verification Pipeline", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.25, "Rigorous inspection, cleaning, transformation, and gatekeeper audit before analytical ingestion", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 0.5, 2.7, 2.5, 1.1, "1. Structure & CRS Inspection", "Check attribute headers, geometries,\nand spatial reference systems", bg="#f8fafc", edge="#0284c7")
    draw_rounded_box(ax, 3.7, 2.7, 2.5, 1.1, "2. Cleaning & Mass Balance", "Soil mass-balance (Sand+Clay+Silt=1000),\nduplicate & null audits", bg="#f8fafc", edge="#0284c7")
    draw_rounded_box(ax, 6.9, 2.7, 2.5, 1.1, "3. Spatial Transformation", "Harmonize to EPSG:4326/7755\nand repair invalid polygons", bg="#f8fafc", edge="#0284c7")
    
    draw_arrow(ax, 3.0, 3.25, 3.7, 3.25)
    draw_arrow(ax, 6.2, 3.25, 6.9, 3.25)
    
    draw_rounded_box(ax, 6.9, 0.7, 2.5, 1.1, "4. Catchment Overlay Join", "Area-weighted village overlay\nand HYBAS_ID indexing", bg="#f8fafc", edge="#0284c7")
    draw_arrow(ax, 8.15, 2.7, 8.15, 1.8)
    
    draw_rounded_box(ax, 3.7, 0.7, 2.5, 1.1, "5. Automated Quality Gate", "Check: No NaNs in scores,\nSHA-256 hashes immutable", bg="#fef3c7", edge="#d97706")
    draw_arrow(ax, 6.9, 1.25, 6.2, 1.25)
    
    draw_rounded_box(ax, 0.5, 0.7, 2.5, 1.1, "Final Analytical Dataset", "518 Catchments, 44,468 Villages,\nReady for MCDA Engine", bg="#dcfce7", edge="#16a34a", text_color="#16a34a")
    draw_arrow(ax, 3.7, 1.25, 3.0, 1.25)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig05_preprocessing_qc_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 5 generated.")

# 6. Figure 6: Village-Catchment Aggregation
def make_fig6():
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5, 4.6, "Area-Weighted Multi-Scale Village-to-Catchment Aggregation", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.25, "Bridging administrative revenue boundaries (Census) with natural hydrological flow boundaries (HydroATLAS)", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 0.5, 2.5, 2.6, 1.3, "44,468 Revenue Villages", "Socio-environmental records,\ncropland %, 2001-2025 rainfall,\nCensus village polygons", bg="#eff6ff", edge="#2563eb")
    draw_rounded_box(ax, 3.7, 2.5, 2.6, 1.3, "518 Level 8 Catchments", "Natural hydrological basins,\nmean area = 594 km²,\nstable HYBAS_ID primary key", bg="#eff6ff", edge="#2563eb")
    draw_rounded_box(ax, 7.0, 2.5, 2.5, 1.3, "Spatial Intersection", "Compute exact geometric\nintersection polygons\nA_ij = Area(V_i and C_j)", bg="#fef3c7", edge="#d97706")
    
    draw_arrow(ax, 3.1, 3.15, 3.7, 3.15)
    draw_arrow(ax, 6.3, 3.15, 7.0, 3.15)
    
    draw_rounded_box(ax, 2.0, 0.5, 6.0, 1.3, "Area-Weighted Catchment Indicator Formulation", 
                     "X_bar_j = [Sum_i (X_i * A_ij)] / [Sum_i A_ij]\nEnforcing mass-conservative physical continuity across every basin", 
                     bg="#dcfce7", edge="#16a34a", text_color="#16a34a")
    draw_arrow(ax, 8.25, 2.5, 8.25, 1.8)
    draw_arrow(ax, 8.25, 1.8, 8.0, 1.15)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig06_village_catchment_overlay.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 6 generated.")

# 7. Figure 7: Indicator Preparation Flow
def make_fig7():
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5, 4.6, "Indicator Directionality Assignment and Min-Max Normalization", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.25, "Standardizing multi-unit physical dimensions onto uniform, direction-controlled [0, 1] priority scales", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 0.5, 2.5, 2.6, 1.3, "Raw Physical Metrics", "Rainfall (mm/yr), Clay (g/kg),\nSlope (deg), Groundwater drop (m/yr),\nCropland area (%)", bg="#f8fafc", edge="#64748b")
    draw_rounded_box(ax, 3.7, 2.5, 2.6, 1.3, "Directionality Audit", "Positive: higher value = higher need\n(e.g., Drought freq, Agricultural stress)\nReversed: higher value = lower need\n(e.g., High baseline rainfall)", bg="#fef3c7", edge="#d97706")
    draw_rounded_box(ax, 6.9, 2.5, 2.6, 1.3, "Min-Max Transformation", "Standard: (X - X_min) / (X_max - X_min)\nReversed: (X_max - X) / (X_max - X_min)\nRobust winsorization at 1st/99th %tile", bg="#e0f2fe", edge="#0284c7")
    
    draw_arrow(ax, 3.1, 3.15, 3.7, 3.15)
    draw_arrow(ax, 6.3, 3.15, 6.9, 3.15)
    
    draw_rounded_box(ax, 2.0, 0.5, 6.0, 1.3, "Normalized Four-Pillar Indicator Matrix", "Pillar 1: Climate Stress | Pillar 2: Agricultural Vulnerability\nPillar 3: Topographic Runoff | Pillar 4: Infiltration Potential\nUniform scale: [0.00, 1.00]", bg="#dcfce7", edge="#16a34a", text_color="#16a34a")
    draw_arrow(ax, 8.2, 2.5, 8.2, 1.8)
    draw_arrow(ax, 8.2, 1.8, 8.0, 1.15)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig07_indicator_preparation_flow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 7 generated.")

# 8. Figure 8: Catchment-Level Distributions and Precipitation-Runoff
def make_fig8():
    df_val = pd.read_csv("data/interim/jaldrishti_watershed_validation_518_basins.csv")
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), dpi=300)
    
    axes[0, 0].hist(df_val['pre_mm_syr'], bins=25, color="#0284c7", edgecolor="#0369a1", alpha=0.85)
    axes[0, 0].set_title("Catchment Annual Precipitation (mm/yr)", fontsize=10, fontweight='bold')
    axes[0, 0].set_xlabel("Precipitation (mm/yr)", fontsize=9)
    axes[0, 0].set_ylabel("Catchment Count", fontsize=9)
    axes[0, 0].grid(True, linestyle="--", alpha=0.4)
    
    axes[0, 1].hist(df_val['ele_mt_uav'], bins=25, color="#0d9488", edgecolor="#0f766e", alpha=0.85)
    axes[0, 1].set_title("Catchment Elevation Distribution (m)", fontsize=10, fontweight='bold')
    axes[0, 1].set_xlabel("Elevation (m a.m.s.l.)", fontsize=9)
    axes[0, 1].set_ylabel("Catchment Count", fontsize=9)
    axes[0, 1].grid(True, linestyle="--", alpha=0.4)
    
    axes[1, 0].hist(df_val['slp_dg_sav_deg'], bins=25, color="#d97706", edgecolor="#b45309", alpha=0.85)
    axes[1, 0].set_title("Mean Catchment Slope (Degrees)", fontsize=10, fontweight='bold')
    axes[1, 0].set_xlabel("Slope (degrees)", fontsize=9)
    axes[1, 0].set_ylabel("Catchment Count", fontsize=9)
    axes[1, 0].grid(True, linestyle="--", alpha=0.4)
    
    axes[1, 1].scatter(df_val['pre_mm_syr'], df_val['run_mm_syr'], color="#4f46e5", alpha=0.6, s=16, edgecolors='none')
    axes[1, 1].set_title("Precipitation vs Runoff Yield (mm/yr)", fontsize=10, fontweight='bold')
    axes[1, 1].set_xlabel("Annual Precipitation (mm/yr)", fontsize=9)
    axes[1, 1].set_ylabel("Annual Runoff (mm/yr)", fontsize=9)
    axes[1, 1].grid(True, linestyle="--", alpha=0.4)
    
    plt.suptitle("Catchment-Level Exploratory Data Analysis (N = 518 Basins)", fontsize=13, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(out_dir / "fig08_eda_distributions_and_scatter.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 8 generated.")

# 9. Figure 9: Correlation Matrix of Catchment Variables
def make_fig9():
    df_val = pd.read_csv("data/interim/jaldrishti_watershed_validation_518_basins.csv")
    cols = ['pre_mm_syr', 'run_mm_syr', 'ele_mt_uav', 'slp_dg_sav_deg', 'slp_dg_uav_deg', 'SUB_AREA', 'UP_AREA']
    corr = df_val[cols].corr()
    
    fig, ax = plt.subplots(figsize=(8, 6.5), dpi=300)
    cax = ax.matshow(corr, cmap="Greys", vmin=-1, vmax=1)
    
    cbar = fig.colorbar(cax, fraction=0.046, pad=0.04)
    cbar.set_label("Pearson Correlation (r)", fontsize=9)
    
    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="left", fontsize=9)
    ax.set_yticklabels(cols, fontsize=9)
    
    for i in range(len(cols)):
        for j in range(len(cols)):
            val = corr.iloc[i, j]
            text_color = "white" if abs(val) > 0.5 else "black"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=text_color, fontsize=8.5)
            
    plt.title("Correlation Matrix of Selected Catchment-Level Variables", fontsize=11, fontweight='bold', pad=30)
    plt.tight_layout()
    plt.savefig(out_dir / "fig09_correlation_matrix.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 9 generated.")

# 10. Figure 10: MCDA Scenario Evaluation and Consensus Workflow
def make_fig10():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5, 4.6, "Multi-Scenario MCDA Engine and Consensus Stability Tiering", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.25, "Mitigating single-scenario subjectivity through multi-objective sensitivity and consensus filtering", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 0.5, 2.5, 2.4, 1.25, "Seven Policy Scenarios", "S1: Equal Weights | S2: AHP Expert\nS3: Shannon Entropy | S4: MAR Focus\nS5: SWH Focus | S6: Agrarian Stress\nS7: Winsorized AHP", bg="#f8fafc", edge="#0284c7")
    draw_rounded_box(ax, 3.4, 2.5, 3.2, 1.25, "Catchment Scoring & Ranking", "S_i^(k) = Sum_j [w_j^(k) * x_ij]\nCompute rank across all 518 basins\nfor each scenario k in {1..7}", bg="#f1f5f9", edge="#64748b")
    draw_rounded_box(ax, 7.1, 2.5, 2.4, 1.25, "Stability Metric Engine", "Calculate Median Rank\nand Rank Standard Dev\nacross core policy scenarios", bg="#fef3c7", edge="#d97706")
    
    draw_arrow(ax, 2.9, 3.12, 3.4, 3.12)
    draw_arrow(ax, 6.6, 3.12, 7.1, 3.12)
    
    draw_rounded_box(ax, 1.5, 0.5, 7.0, 1.3, "Consensus Tier 1 Multi-Scenario Filter Rule", 
                     "Criteria: [Ranked in Top 20% in >= 4 of 5 Core Scenarios (S1, S2, S4, S5, S7)] AND [Median Rank <= 104]\nResult: Exactly 76 Catchments (14.7%) classified as Robust High Priority", 
                     bg="#dcfce7", edge="#16a34a", text_color="#16a34a")
    draw_arrow(ax, 8.3, 2.5, 8.3, 1.8)
    draw_arrow(ax, 8.3, 1.8, 7.5, 1.15)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig10_mcda_consensus_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 10 generated.")

# 11. Figure 11: Groundwater Analysis Workflow
def make_fig11():
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    ax.text(5, 4.6, "Multi-Agency Groundwater Ingestion & Empirical Triangulation", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.25, "Decadal well-level telemetry ingestion (2015-2024), slope fitting, and spatial cross-agency validation", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 0.5, 2.5, 2.6, 1.3, "6,026 Monitoring Stations", "CGWB National Piezometers (1,936)\nGSDA Maharashtra Network (4,090)\nQuarterly water levels (m b.g.l.)", bg="#eff6ff", edge="#2563eb")
    draw_rounded_box(ax, 3.7, 2.5, 2.6, 1.3, "Theil-Sen Robust Slopes", "Decadal trend beta (m/yr)\nResistant to seasonal outliers\nNegative = Water Table Rising\nPositive = Water Table Depleting", bg="#f1f5f9", edge="#64748b")
    draw_rounded_box(ax, 6.9, 2.5, 2.6, 1.3, "Collocated Well Validation", "48 well pairs (distance <= 100 m)\nConcordance: rho = 0.8469 (p < 1e-190)\nMedian discrepancy = 0.00 m\nConfirms observation fidelity", bg="#fef3c7", edge="#d97706")
    
    draw_arrow(ax, 3.1, 3.15, 3.7, 3.15)
    draw_arrow(ax, 6.3, 3.15, 6.9, 3.15)
    
    draw_rounded_box(ax, 1.5, 0.5, 7.0, 1.3, "Catchment Reality-Check Triangulation", 
                     "Groundwater coverage: 459 / 518 basins (88.61%)\nSpearman rho = -0.0748 (p = 0.1598) with MCDA score\nReveals critical reality: Macro environmental stress != local aquifer drawdown!", 
                     bg="#dcfce7", edge="#16a34a", text_color="#16a34a")
    draw_arrow(ax, 8.2, 2.5, 8.2, 1.8)
    draw_arrow(ax, 8.2, 1.8, 7.5, 1.15)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig11_groundwater_analysis_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 11 generated.")

# 12. Figure 12: Separate MAR and SWH Screening Pathways
def make_fig12():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.5)
    ax.axis('off')
    
    ax.text(5, 5.1, "Decoupled Intervention Screening: MAR vs Surface Water Harvesting", ha='center', va='center', fontsize=13, fontweight='bold', color="#0f172a")
    ax.text(5, 4.75, "Why recharge and surface storage are hydrogeologically mutually exclusive across Deccan Basalts", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    draw_rounded_box(ax, 2.5, 3.6, 5.0, 0.85, "Consensus Tier 1 Catchments (N = 76)", "Confirmed robust high-priority conservation focus areas", bg="#fef3c7", edge="#d97706")
    
    draw_rounded_box(ax, 0.5, 1.8, 4.2, 1.4, "Managed Aquifer Recharge (MAR) Pathway", 
                     "• Criteria: High infiltration (> 1.2 cm/hr),\n  low clay (< 380 g/kg), deep water table (> 8 m)\n• Physical Goal: Replenish depleted aquifers\n• Outcome: 12 Category A Basins (2.3%)", bg="#e0f2fe", edge="#0284c7")
    
    draw_rounded_box(ax, 5.3, 1.8, 4.2, 1.4, "Surface Water Harvesting (SWH) Pathway", 
                     "• Criteria: Retentive clay (> 420 g/kg),\n  high runoff yield (> 300 mm), check dam slope\n• Physical Goal: Impound ephemeral runoff\n• Outcome: 75 Category A Basins (14.5%)", bg="#dcfce7", edge="#16a34a")
    
    draw_arrow(ax, 4.0, 3.6, 2.6, 3.2, color="#0284c7")
    draw_arrow(ax, 6.0, 3.6, 7.4, 3.2, color="#16a34a")
    
    draw_rounded_box(ax, 1.0, 0.3, 8.0, 1.0, "Fundamental Hydrogeological Divergence", 
                     "Only 11 basins qualify for BOTH MAR and SWH!\nConstructing recharge shafts in impermeable vertisol clay causes waterlogging, while\ncheck dams in unconfined sandy loam suffer rapid seepage loss without retention.", 
                     bg="#fae8ff", edge="#9333ea", text_color="#9333ea")
    
    draw_arrow(ax, 2.6, 1.8, 3.5, 1.3, color="#9333ea")
    draw_arrow(ax, 7.4, 1.8, 6.5, 1.3, color="#9333ea")
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig12_decoupled_mar_swh_pathways.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 12 generated.")

# 13. Figure 13: District-Averaged Annual and Monsoon Rainfall 2018-2025
def make_fig13():
    years = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
    annual = [1135, 1601, 1682, 1380, 1614, 1226, 1513, 1526]
    monsoon = [1053, 1417, 1495, 1188, 1416, 1114, 1348, 1270]
    
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=300)
    ax.plot(years, annual, marker='o', color='#0284c7', lw=2.2, label='Annual Mean Rainfall (mm)')
    ax.plot(years, monsoon, marker='s', color='#ea580c', lw=2.2, label='June-September Monsoon Mean (mm)')
    
    for y, a, m in zip(years, annual, monsoon):
        ax.annotate(f"{a}", (y, a), textcoords="offset points", xytext=(0, 7), ha='center', fontsize=8, color='#0284c7', fontweight='bold')
        ax.annotate(f"{m}", (y, m), textcoords="offset points", xytext=(0, -13), ha='center', fontsize=8, color='#ea580c')
        
    ax.set_title("District-Averaged Annual and June-September Monsoon Rainfall (2018-2025)", fontsize=11, fontweight='bold', pad=12)
    ax.set_xlabel("Observation Year", fontsize=9.5)
    ax.set_ylabel("Mean Rainfall (mm)", fontsize=9.5)
    ax.set_ylim(950, 1800)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=9)
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig13_rainfall_series_2018_2025.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 13 generated.")

# 14. Figure 14: Maharashtra Catchment Elevation Map
def make_fig14():
    gdf = gpd.read_file("data/processed/jaldrishti_watersheds_with_village_indicators_v2.gpkg")
    
    fig, ax = plt.subplots(figsize=(8.5, 7), dpi=300)
    gdf.plot(column='ele_mt_uav', cmap='terrain', legend=True,
             edgecolor='#334155', linewidth=0.3, ax=ax,
             legend_kwds={'label': "Mean Elevation (meters above sea level)", 'orientation': "horizontal", 'shrink': 0.7, 'pad': 0.05})
    
    ax.set_title("Maharashtra Pilot: Catchment Boundaries Mapped by Elevation (N = 518)", fontsize=11, fontweight='bold', pad=10)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig(out_dir / "fig14_maharashtra_elevation_map.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 14 generated.")

# 19. Figure 19: End-to-End Project Workflow Summary
def make_fig19():
    fig, ax = plt.subplots(figsize=(10.5, 7.5), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 8.5)
    ax.axis('off')
    
    ax.text(5.25, 8.1, "JalDrishti-AI Complete Fifteen-Step Analytical Lifecycle", ha='center', va='center', fontsize=14, fontweight='bold', color="#0f172a")
    ax.text(5.25, 7.75, "Five interconnected phases bridging earth observation, mathematical modeling, and decision support", ha='center', va='center', fontsize=9.5, color="#64748b")
    
    phases = [
        ("Phase 1: Ingestion & Storage", ["1. Multi-source ingestion (CHIRPS, SoilGrids, etc.)", "2. Data cataloging & SHA-256 hash tracking", "3. Quality inspection & anomaly screening"], 6.5, "#e0f2fe", "#0284c7"),
        ("Phase 2: Spatial Integration", ["4. CRS harmonization to EPSG:4326/7755", "5. Area-weighted polygon overlay (44,468 villages)", "6. Catchment aggregation via HYBAS_ID"], 5.0, "#f1f5f9", "#475569"),
        ("Phase 3: Indicator Engineering", ["7. Exploratory data analysis & distribution checks", "8. Soil texture mass-conservation audit", "9. Min-max directional normalization [0, 1]"], 3.5, "#fef3c7", "#d97706"),
        ("Phase 4: MCDA & Consensus Engine", ["10. Seven policy scenario evaluations (S1-S7)", "11. Sensitivity scatter & stability classification", "12. Consensus Tier 1 determination (76 basins)"], 2.0, "#dcfce7", "#16a34a"),
        ("Phase 5: Evidence & Workbench", ["13. Decadal groundwater trend triangulation", "14. Decoupled MAR (12) vs SWH (75) screening", "15. Streamlit DSS workbench & 87 field dossiers"], 0.5, "#fae8ff", "#9333ea")
    ]
    
    for title, items, y, bg, edge in phases:
        draw_rounded_box(ax, 0.5, y, 3.2, 1.1, title, bg=bg, edge=edge, text_color=edge, fontsize=10)
        draw_rounded_box(ax, 4.0, y, 6.0, 1.1, "\n".join(items), bg="#ffffff", edge="#94a3b8", fontsize=8.8)
        if y > 1.0:
            draw_arrow(ax, 2.1, y, 2.1, y - 0.4, color=edge)
            draw_arrow(ax, 7.0, y, 7.0, y - 0.4, color="#94a3b8")
            
    plt.tight_layout()
    plt.savefig(out_dir / "fig19_end_to_end_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Fig 19 generated.")

if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    make_fig7()
    make_fig8()
    make_fig9()
    make_fig10()
    make_fig11()
    make_fig12()
    make_fig13()
    make_fig14()
    make_fig19()
    print("ALL 15 REPORT DIAGRAMS AND CHARTS SUCCESSFULLY GENERATED!")
