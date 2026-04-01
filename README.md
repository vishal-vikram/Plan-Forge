# Layout Generator

An automated tool to generate and visualize building layouts that adhere to strict geometric constraints and optimization rules.

![Main UI](assets/main_ui.png)

## Overview
This tool places two types of buildings (Type A and Type B) on a 200m x 140m site. It uses a **randomized optimization algorithm** to maximize the number of buildings while satisfying the following rules:

1.  **Site Boundary**: All buildings must be at least **10m** (configurable) from the edge.
2.  **Separation**: All buildings must be at least **15m** (configurable) apart.
3.  **Central Plaza**: A **40m x 40m** area in the center must remain strictly empty.
4.  **Neighbor Mix**: Every **Type A** building must have at least one **Type B** building within **60m** (configurable).

## Features
*   **Auto-Generation**: Generates multiple layout candidates and selects the best valid ones.
*   **Interactive Web UI**: Built with Streamlit for easy usage.
*   **Custom Constraints**: Adjust separation, offset, and neighbor rules on the fly.
*   **Real-time Validation**: Instant feedback on rule compliance (Green/Red indicators).
*   **Detailed Statistics**: View building counts and total built area.

## Installation

1.  **Prerequisites**: Python 3.8+
2.  **Install Dependencies**:
    ```bash
    pip install matplotlib streamlit
    ```

## Usage

### Web Interface (Recommended)
Run the Streamlit app to access the interactive dashboard:

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

#### Customizing Rules
Open the **"🛠️ Custom Constraints"** expander in the sidebar to adjust the rules dynamically:

![Custom Controls](assets/custom_controls.png)

### CLI Mode
For a quick generation without the web UI, you can run the generator script directly. It will save `layout_result_[N].png` images to the current directory.

```bash
python layout_generator.py
```

![CLI Result](assets/cli_result.png)

## File Structure
*   `app.py`: Main Streamlit application entry point.
*   `layout_generator.py`: Core logic for layout generation, constraints, and visualization.
*   `assets/`: Images used in this README.

## Algorithm Details
The generator uses a **Monte Carlo-style random search**:
1.  It attempts to place buildings at random valid coordinates.
2.  It strictly enforces "hard" constraints (Boundaries, Plaza, Separation) during placement.
3.  It runs multiple iterations (default 5000 attempts) to fill the site.
4.  It validates the "Neighbor Mix" rule as a post-processing check.
5.  It generates multiple complete layouts and presents them for review.
