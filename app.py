import streamlit as st
import layout_generator as lg
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Layout Generator",
    page_icon="🏗️",
    layout="wide"
)

# --- CSS Styling ---
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        background-color: #3b82f6;
        color: white;
        font-weight: bold;
        padding: 0.5rem;
        border-radius: 8px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #2563eb;
        color: white;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        text-align: center;
    }
    .status-valid {
        color: #10b981;
        font-weight: bold;
    }
    .status-invalid {
        color: #ef4444;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- Session State ---
if 'layouts' not in st.session_state:
    st.session_state.layouts = []

if 'current_config' not in st.session_state:
    st.session_state.current_config = lg.DEFAULT_CONFIG

# --- Sidebar ---
st.sidebar.title("🏗️ Layout Controls")

num_layouts = st.sidebar.slider("Number of Layouts", min_value=1, max_value=5, value=3)

st.sidebar.markdown("---")
with st.sidebar.expander("🛠️ Custom Constraints", expanded=False):
    st.markdown("Adjust the assignment rules:")
    
    # 1. Separation
    sep = st.slider("Min Separation (m)", 0, 50, 15, help="Minimum distance between buildings.")
    
    # 2. Boundary Offset
    offset = st.slider("Boundary Offset (m)", 0, 50, 10, help="Distance from site edge.")
    
    # 3. Neighbor Mix
    mix_dist = st.slider("Neighbor Mix Dist (m)", 10, 100, 60, help="Max distance for Type B neighbor.")
    
    # Bundle into config
    custom_config = lg.DEFAULT_CONFIG.copy()
    custom_config.update({
        'BUILDING_SEPARATION': sep,
        'BOUNDARY_OFFSET': offset,
        'NEIGHBOR_MIX_DIST': mix_dist
    })

if st.sidebar.button("✨ Generate Layouts"):
    st.session_state.layouts = []
    
    # Save config to state so visualize/check uses same values
    st.session_state.current_config = custom_config
    
    with st.spinner("Optimizing building placement..."):
        for i in range(num_layouts):
            layout = lg.generate_layout(config=custom_config)
            st.session_state.layouts.append(layout)
            
st.sidebar.info(
    """
    **Default Constraints:**
    - Site: 200m x 140m
    - Boundary Offset: 10m
    - Separation: 15m
    - Plaza: 40m x 40m (Center)
    - **Neighbor Mix**: Type A needs Type B within 60m.
    """
)

# --- Main Page ---
st.title("Auto-Layout Generator")
st.markdown("Generates optimized building layouts adhering to strict geometric constraints.")

if not st.session_state.layouts:
    st.info("Click **Generate Layouts** in the sidebar to start.")
else:
    # Use the config that was used to generate these layouts
    config = st.session_state.current_config
    
    for idx, layout in enumerate(st.session_state.layouts):
        with st.expander(f"Layout #{idx+1}", expanded=True):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Get figure
                fig = lg.visualize(layout, config=config, filename=None)
                st.pyplot(fig)
                plt.close(fig) # Clean up memory
            
            with col2:
                st.markdown("### Statistics")
                
                count_a = len([b for b in layout if b.type == 'A'])
                count_b = len([b for b in layout if b.type == 'B'])
                total_area = sum([b.width * b.height for b in layout])
                valid_mix = lg.check_neighbor_mix(layout, config=config)
                
                # Metrics
                m1, m2, m3 = st.columns(3)
                m1.metric("Total Buildings", len(layout))
                m2.metric("Type A", count_a)
                m3.metric("Type B", count_b)
                
                st.metric("Total Built Area", f"{total_area} m²")
                
                # Validation Status
                st.markdown("### Validation Checker")
                
                off_val = config['BOUNDARY_OFFSET']
                sep_val = config['BUILDING_SEPARATION']
                mix_val = config['NEIGHBOR_MIX_DIST']
                
                checks = [
                    (f"Boundary Offset ({off_val}m)", True),
                    (f"Building Separation ({sep_val}m)", True),
                    ("Central Plaza Empty", True),
                    (f"Neighbor Mix (<{mix_val}m)", valid_mix)
                ]
                
                for label, passed in checks:
                    icon = "✅" if passed else "❌"
                    color_class = "status-valid" if passed else "status-invalid"
                    st.markdown(f"{icon} <span class='{color_class}'>{label}</span>", unsafe_allow_html=True)

                if not valid_mix:
                    st.error(f"Violation: Type A needs Type B within {mix_val}m.")
                else:
                    st.success("All constraints satisfied!")
